#!/usr/bin/env python3
"""迁移 + 合规种子 + 首轮健康检查。

用法（服务器 backend 目录下）: ./venv/bin/python seed_sources.py --purge-legacy
--purge-legacy 会删除库中所有不在合规种子清单内的旧源（2026-12-16 用户批准旧 20 条下线）。
"""
import argparse, asyncio, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from sqlalchemy import text
from app.database import SessionLocal, engine
from app.models.source import Source, SourceType, SourceStatus
from app.services.monitor_service import check_source
from app.models.monitor_log import CheckType

LIC = "iptv-org 开源合集（Unlicense / public domain）；频道为各广播机构公开直播，权利归原机构"
HOME = "https://github.com/iptv-org/iptv"
SEED = [
 ("iptv-org 中国频道", "中国地区免费公开频道列表，iptv-org 社区维护，每日更新。", "https://iptv-org.github.io/iptv/countries/cn.m3u", "地区"),
 ("iptv-org 中国台湾频道", "中国台湾地区免费公开频道列表。", "https://iptv-org.github.io/iptv/countries/tw.m3u", "地区"),
 ("iptv-org 中国香港频道", "中国香港地区免费公开频道列表。", "https://iptv-org.github.io/iptv/countries/hk.m3u", "地区"),
 ("iptv-org 华语频道", "全球华语免费公开频道列表。", "https://iptv-org.github.io/iptv/languages/zho.m3u", "地区"),
 ("iptv-org 全球频道", "全球免费公开频道全集，频道数最多，适合按需筛选。", "https://iptv-org.github.io/iptv/index.m3u", "全球"),
 ("iptv-org 新闻频道", "全球新闻类免费公开频道。", "https://iptv-org.github.io/iptv/categories/news.m3u", "新闻"),
 ("iptv-org 体育频道", "全球体育类免费公开频道。", "https://iptv-org.github.io/iptv/categories/sports.m3u", "体育"),
 ("iptv-org 电影频道", "全球电影类免费公开频道。", "https://iptv-org.github.io/iptv/categories/movies.m3u", "电影"),
 ("iptv-org 音乐频道", "全球音乐类免费公开频道。", "https://iptv-org.github.io/iptv/categories/music.m3u", "音乐"),
 ("iptv-org 纪录频道", "全球纪录类免费公开频道。", "https://iptv-org.github.io/iptv/categories/documentary.m3u", "纪录"),
 ("iptv-org 少儿频道", "全球少儿类免费公开频道。", "https://iptv-org.github.io/iptv/categories/kids.m3u", "少儿"),
 # 2026-12-28 扩充：不再只监测 iptv-org（用户要求）。以下均为许可实证可再分发清单或官方公开流合集。
 ("官方新闻合集", "DW、France 24、NHK World、CGTN、ABC News、半岛电视台、Arirang 等国际公共广播官方公开直播流，本站精选组包，流由各机构 CDN 直供。", "https://yuan.tvbox.org/m3u/official-news.m3u", "新闻",
  "各广播机构官方公开直播流直链（DW 明示可链接/嵌入并标注来源）；本站不托管不转播，权利归各机构，出现鉴权/地区限制即下架该频道", "https://www.dw.com/en/live-tv/channel-english", ["官方公开流", "公共广播", "新闻"]),
 ("TDTChannels 西班牙频道", "西班牙及国际免费地面频道精选，TDTChannels 社区维护，只收广播机构官网发布的链接。部分频道限西班牙地区。", "https://www.tdtchannels.com/lists/tv.m3u8", "地区",
  "TDTChannels 开源清单（Apache-2.0）；频道为各广播机构公开直播，权利归原机构", "https://github.com/LaQuay/TDTChannels", ["TDTChannels", "开源", "免费频道"]),
 ("OpenIPTVItaly 意大利频道", "意大利免费公开频道精选，OpenIPTVItaly 社区维护，只收公开合法可访问流。部分频道限意大利地区。", "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/main/OpenIPTVItaly.m3u", "地区",
  "OpenIPTVItaly 开源清单（MIT）；频道为各广播机构公开直播，权利归原机构", "https://github.com/xN1ckuz/OpenIPTVItaly", ["OpenIPTVItaly", "开源", "免费频道"]),
 ("json-teles 西语频道", "西班牙语及国际免费公开频道，json-teles 社区维护，要求公开可访问、无付费、带官网链接。", "https://raw.githubusercontent.com/Alplox/json-teles/main/channels.m3u", "地区",
  "json-teles 开源清单（Unlicense / public domain）；频道为各广播机构公开直播，权利归原机构", "https://github.com/Alplox/json-teles", ["json-teles", "开源", "免费频道"]),
]

def migrate():
    cols = {
        "license": "VARCHAR(200) NULL", "homepage": "VARCHAR(500) NULL",
        "channel_count": "INT NULL", "last_response_ms": "INT NULL",
        "last_error": "VARCHAR(500) NULL",
        "review_status": "VARCHAR(20) NOT NULL DEFAULT 'approved'",
    }
    with engine.begin() as conn:
        existing = {r[0] for r in conn.execute(text(
            "SELECT COLUMN_NAME FROM information_schema.COLUMNS "
            "WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='sources'"))}
        for name, ddl in cols.items():
            if name not in existing:
                conn.execute(text(f"ALTER TABLE sources ADD COLUMN {name} {ddl}"))
                print("added column", name)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--purge-legacy", action="store_true")
    args = ap.parse_args()
    migrate()
    db = SessionLocal()
    seed_urls = {s[2] for s in SEED}
    if args.purge_legacy:
        old = db.query(Source).filter(~Source.source_url.in_(seed_urls)).all()
        for s in old:
            db.delete(s)
        db.commit()
        print(f"purged legacy sources: {len(old)}")
    for entry in SEED:
        title, desc, url, cat = entry[:4]
        lic = entry[4] if len(entry) > 4 else LIC
        home = entry[5] if len(entry) > 5 else HOME
        tags = entry[6] if len(entry) > 6 else ["iptv-org", "开源", "免费频道"]
        row = db.query(Source).filter(Source.source_url == url).first()
        if not row:
            row = Source(title=title, description=desc, source_url=url,
                         source_type=SourceType.M3U, format="m3u", category=cat,
                         tags=tags, is_public=True,
                         is_official=True, status=SourceStatus.ACTIVE,
                         license=lic, homepage=home, review_status="approved")
            db.add(row)
        else:
            row.title, row.description, row.category = title, desc, cat
            row.is_public = row.is_official = True
            row.license, row.homepage, row.review_status = lic, home, "approved"
            row.tags = tags
            row.status = SourceStatus.ACTIVE
    db.commit()
    rows = db.query(Source).filter(Source.review_status == "approved").all()
    print(f"seeded approved sources: {len(rows)}")
    for row in rows:
        log = asyncio.run(check_source(db, row, CheckType.MANUAL))
        print(row.id, row.title, log.status.value, "channels=", row.channel_count,
              "ms=", row.last_response_ms, "err=", row.last_error)
    db.close()

if __name__ == "__main__":
    main()
