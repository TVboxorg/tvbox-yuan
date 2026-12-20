#!/usr/bin/env python3
"""每日同步 iptv-org 播放列表文本到自有域名目录。

只同步 m3u 播放列表文本（Unlicense），不代理、不转播任何频道流。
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
}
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
    for slug, url in SOURCES.items():
        try:
            print("  OK  " + sync_one(slug, url, dest_dir))
        except Exception as exc:  # 失败保留旧版
            failures += 1
            print(f"  FAIL {slug}: {exc} (keep old)")
    print(f"done: {len(SOURCES) - failures}/{len(SOURCES)} ok")
    return 1 if failures == len(SOURCES) else 0


if __name__ == "__main__":
    sys.exit(main())
