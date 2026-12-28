#!/usr/bin/env python3
"""每日同步各上游播放列表文本到自有域名目录（iptv-org / TDTChannels / OpenIPTVItaly / json-teles，均为开源许可）。

只同步 m3u 播放列表文本，不代理、不转播任何频道流。官方新闻合集为本站精选官方公开流组包，每日探活。
校验 #EXTM3U 头与频道数后原子替换；失败保留旧版并记录日志。
用法: python3 tools/sync_m3u.py [目标目录]   # 默认 frontend/m3u
服务器 cron 示例（每日 04:05，健康监测/首页刷新之前）:
  5 4 * * * /usr/bin/python3 /www/wwwroot/api.tvbox.org/tools/sync_m3u.py /www/wwwroot/api.tvbox.org/m3u >> /www/wwwlogs/tvbox-yuan-m3u-sync.log 2>&1
"""
import os
import sys
import tempfile
import urllib.request
from datetime import datetime

# slug -> 上游地址（与 backend/app/utils/mirror.py 保持一致）
SOURCES = {
    "cn": "https://iptv-org.github.io/iptv/countries/cn.m3u",
    "tw": "https://iptv-org.github.io/iptv/countries/tw.m3u",
    "hk": "https://iptv-org.github.io/iptv/countries/hk.m3u",
    "zho": "https://iptv-org.github.io/iptv/languages/zho.m3u",
    "index": "https://iptv-org.github.io/iptv/index.m3u",
    "news": "https://iptv-org.github.io/iptv/categories/news.m3u",
    "sports": "https://iptv-org.github.io/iptv/categories/sports.m3u",
    "movies": "https://iptv-org.github.io/iptv/categories/movies.m3u",
    "music": "https://iptv-org.github.io/iptv/categories/music.m3u",
    "documentary": "https://iptv-org.github.io/iptv/categories/documentary.m3u",
    "kids": "https://iptv-org.github.io/iptv/categories/kids.m3u",
    # 2026-12-28 扩充
    "tdt": "https://www.tdtchannels.com/lists/tv.m3u8",
    "italy": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/main/OpenIPTVItaly.m3u",
    "teles": "https://raw.githubusercontent.com/Alplox/json-teles/main/channels.m3u",
}

# 官方新闻合集：本站精选的国际公共广播官方公开直播流（直链各机构 CDN，不托管不转播）。
# 每日同步时逐条探活，失效频道自动剔除并记录；出现鉴权/地区限制的频道人工下架。
OFFICIAL_NEWS = [
    ("DW English", "https://dwamdstream102.akamaized.net/hls/live/2015525/dwstream102/index.m3u8"),
    ("France 24 English", "https://live.france24.com/hls/live/2037218-b/F24_EN_HI_HLS/master_5000.m3u8"),
    ("France 24 Français", "https://live.france24.com/hls/live/2037179-b/F24_FR_HI_HLS/master_5000.m3u8"),
    ("NHK World-Japan", "https://media-tyo.hls.nhkworld.jp/hls/w/live/master.m3u8"),
    ("CGTN English", "https://news.cgtn.com/resource/live/english/cgtn-news.m3u8"),
    ("ABC News (Australia)", "https://abc-news-dmd-streams-1.akamaized.net/out/v1/701126012d044971b3fa89406a440133/index.m3u8"),
    ("Al Jazeera English", "https://live-hls-apps-aje-fa.getaj.net/AJE/index.m3u8"),
    ("Arirang TV", "https://amdlive-ch01-ctnd-com.akamaized.net/arirang_1ch/smil:arirang_1ch.smil/playlist.m3u8"),
]
MIN_CHANNELS = 10


def channel_count(data: bytes) -> int:
    return data.count(b"#EXTINF")


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "tvbox-yuan-mirror/1.0 (+https://yuan.tvbox.org/)"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        if resp.status != 200:
            raise IOError(f"HTTP {resp.status}")
        return resp.read()


def sync_one(slug: str, url: str, dest_dir: str) -> str:
    dest = os.path.join(dest_dir, f"{slug}.m3u")
    data = fetch(url)
    if not data.lstrip().startswith(b"#EXTM3U"):
        raise ValueError("missing #EXTM3U header")
    # 指向自有域名 EPG，播放器自动匹配节目单（覆盖央视/主要卫视）
    first, _, rest = data.partition(b"\n")
    if b"x-tvg-url" not in first:
        data = first.rstrip(b"\r") + b' x-tvg-url="https://yuan.tvbox.org/epg.xml"\n' + rest
    count = channel_count(data)
    if count < MIN_CHANNELS:
        raise ValueError(f"channel count too low: {count}")
    if os.path.exists(dest):
        with open(dest, "rb") as fh:
            old_count = channel_count(fh.read())
        if old_count and count < old_count * 0.5:
            raise ValueError(f"channel count dropped {old_count} -> {count}, keep old")
    fd, tmp = tempfile.mkstemp(dir=dest_dir, prefix=f".{slug}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.chmod(tmp, 0o644)
        os.replace(tmp, dest)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    return f"{slug}: {count} channels, {len(data)} bytes"


def main() -> int:
    dest_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "frontend", "m3u")
    dest_dir = os.path.abspath(dest_dir)
    os.makedirs(dest_dir, exist_ok=True)
    print(f"[{datetime.now().isoformat(timespec='seconds')}] sync to {dest_dir}")
    failures = 0
    # 官方新闻合集组包（探活后写入，至少 5 条可用才替换旧版）
    try:
        alive = []
        for name, url in OFFICIAL_NEWS:
            try:
                fetch(url)
                alive.append((name, url))
            except Exception as exc:
                print(f"  SKIP official-news {name}: {exc}")
        if len(alive) < 5:
            raise ValueError(f"official-news alive {len(alive)} < 5, keep old")
        lines = ['#EXTM3U x-tvg-url="https://yuan.tvbox.org/epg.xml"']
        for name, url in alive:
            lines.append(f'#EXTINF:-1 group-title="官方新闻",{name}')
            lines.append(url)
        data = ("\n".join(lines) + "\n").encode()
        dest = os.path.join(dest_dir, "official-news.m3u")
        fd, tmp = tempfile.mkstemp(dir=dest_dir, prefix=".official-news.", suffix=".tmp")
        try:
            with os.fdopen(fd, "wb") as fh:
                fh.write(data)
            os.chmod(tmp, 0o644)
            os.replace(tmp, dest)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise
        print(f"  OK  official-news: {len(alive)} channels, {len(data)} bytes")
    except Exception as exc:
        failures += 1
        print(f"  FAIL official-news: {exc} (keep old)")
    for slug, url in SOURCES.items():
        try:
            print("  OK  " + sync_one(slug, url, dest_dir))
        except Exception as exc:  # 失败保留旧版
            failures += 1
            print(f"  FAIL {slug}: {exc} (keep old)")
    print(f"done: {len(SOURCES) + 1 - failures}/{len(SOURCES) + 1} ok")
    return 1 if failures == len(SOURCES) + 1 else 0


if __name__ == "__main__":
    sys.exit(main())
