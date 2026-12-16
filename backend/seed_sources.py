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
 ("iptv-org 台湾频道", "台湾地区免费公开频道列表。", "https://iptv-org.github.io/iptv/countries/tw.m3u", "地区"),
 ("iptv-org 香港频道", "香港地区免费公开频道列表。", "https://iptv-org.github.io/iptv/countries/hk.m3u", "地区"),
 ("iptv-org 华语频道", "全球华语免费公开频道列表。", "https://iptv-org.github.io/iptv/languages/zho.m3u", "地区"),
 ("iptv-org 全球频道", "全球免费公开频道全集，频道数最多，适合按需筛选。", "https://iptv-org.github.io/iptv/index.m3u", "全球"),
 ("iptv-org 新闻频道", "全球新闻类免费公开频道。", "https://iptv-org.github.io/iptv/categories/news.m3u", "新闻"),
 ("iptv-org 体育频道", "全球体育类免费公开频道。", "https://iptv-org.github.io/iptv/categories/sports.m3u", "体育"),
 ("iptv-org 电影频道", "全球电影类免费公开频道。", "https://iptv-org.github.io/iptv/categories/movies.m3u", "电影"),
 ("iptv-org 音乐频道", "全球音乐类免费公开频道。", "https://iptv-org.github.io/iptv/categories/music.m3u", "音乐"),
 ("iptv-org 纪录频道", "全球纪录类免费公开频道。", "https://iptv-org.github.io/iptv/categories/documentary.m3u", "纪录"),
 ("iptv-org 少儿频道", "全球少儿类免费公开频道。", "https://iptv-org.github.io/iptv/categories/kids.m3u", "少儿"),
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
    for title, desc, url, cat in SEED:
        row = db.query(Source).filter(Source.source_url == url).first()
        if not row:
            row = Source(title=title, description=desc, source_url=url,
                         source_type=SourceType.M3U, format="m3u", category=cat,
                         tags=["iptv-org", "开源", "免费频道"], is_public=True,
                         is_official=True, status=SourceStatus.ACTIVE,
                         license=LIC, homepage=HOME, review_status="approved")
            db.add(row)
        else:
            row.title, row.description, row.category = title, desc, cat
            row.is_public = row.is_official = True
            row.license, row.homepage, row.review_status = LIC, HOME, "approved"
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
