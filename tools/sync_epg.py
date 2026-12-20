#!/usr/bin/env python3
"""每日自抓 EPG 节目单（事实信息口径）。

来源：央视网官方节目表接口 api.cntv.cn（公开、无需登录），频道映射
tools/epg_channels.json 源自 iptv-org/epg（Unlicense）的 tv.cctv.com 清单。
只保留节目时间+节目名，不抓简介/剧照；署名与下架通道见前端 epg.html。
生成 epg.xml / epg.xml.gz / epg.json（今日节目页数据）到目标目录，
校验节目数后原子替换，失败保留旧版。
用法: python3 tools/sync_epg.py [目标目录]  # 默认 frontend/
服务器 cron（每日两次）:
  35 0,12 * * * /usr/bin/python3 /www/wwwroot/api.tvbox.org/tools/sync_epg.py /www/wwwroot/api.tvbox.org >> /www/wwwlogs/tvbox-yuan-epg.log 2>&1
"""
import gzip
import json
import os
import re
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from xml.sax.saxutils import escape

CST = timezone(timedelta(hours=8))
UA = "tvbox-yuan-epg/1.0 (+https://yuan.tvbox.org/epg.html)"
API = "https://api.cntv.cn/epg/getEpgInfoByChannelNew?c={c}&serviceId=tvcctv&d={d}"
DAYS = 2
MIN_PROGRAMMES = 500


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        if resp.status != 200:
            raise IOError(f"HTTP {resp.status}")
        return json.loads(resp.read().decode("utf-8", "replace"))


def cn_channels(dest_dir):
    """cn.m3u 的 tvg-id 变体 -> 显示名，用于覆盖率与今日节目页。"""
    path = os.path.join(dest_dir, "m3u", "cn.m3u")
    out = []
    if os.path.exists(path):
        text = open(path, encoding="utf-8", errors="replace").read()
        for m in re.finditer(r'#EXTINF:-1[^,]*tvg-id="([^"]+)"[^,]*,(.+)', text):
            out.append({"id": m.group(1), "name": m.group(2).strip()})
    return out


def atomic_write(dest_dir, name, data: bytes):
    fd, tmp = tempfile.mkstemp(dir=dest_dir, prefix=f".{name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.chmod(tmp, 0o644)
        os.replace(tmp, os.path.join(dest_dir, name))
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    dest_dir = os.path.abspath(sys.argv[1] if len(sys.argv) > 1
                               else os.path.join(here, "..", "frontend"))
    os.makedirs(dest_dir, exist_ok=True)
    mapping = json.load(open(os.path.join(here, "epg_channels.json"), encoding="utf-8"))
    cn = cn_channels(dest_dir)
    variants = {}
    for ch in cn:
        variants.setdefault(ch["id"].split("@")[0], []).append(ch["id"])

    today = datetime.now(CST).date()
    dates = [(today + timedelta(days=i)).strftime("%Y%m%d") for i in range(DAYS)]
    channels, programmes, failures = [], [], 0
    for entry in mapping:
        base = entry["xmltv_id"].split("@")[0]
        ids = variants.get(base) or [entry["xmltv_id"]]
        got = []
        for d in dates:
            try:
                data = fetch_json(API.format(c=entry["site_id"], d=d))
                lst = (data.get("data") or {}).get(entry["site_id"], {}).get("list") or []
                for p in lst:
                    title = (p.get("title") or "").strip()
                    if title and p.get("startTime") and p.get("endTime"):
                        got.append((int(p["startTime"]), int(p["endTime"]), title))
            except Exception as exc:  # 单频道失败不阻塞其余
                failures += 1
                print(f"  FAIL {entry['site_id']} {d}: {exc}")
            time.sleep(0.3)  # 礼貌限速
        if not got:
            continue
        got = sorted(set(got))
        for cid in ids:
            channels.append((cid, entry["name"]))
            programmes.extend((cid, s, e, t) for s, e, t in got)

    if len(programmes) < MIN_PROGRAMMES:
        print(f"programme count too low: {len(programmes)}, keep old")
        return 1
    old = os.path.join(dest_dir, "epg.xml")
    if os.path.exists(old):
        old_count = open(old, "rb").read().count(b"<programme")
        if old_count and len(programmes) < old_count * 0.5:
            print(f"programme count dropped {old_count} -> {len(programmes)}, keep old")
            return 1

    def ts(epoch):
        return datetime.fromtimestamp(epoch, CST).strftime("%Y%m%d%H%M%S +0800")

    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<tv generator-info-name="tvbox-yuan-epg" '
             'source-info-name="CCTV official programme guide (api.cntv.cn)" '
             'source-info-url="https://tv.cctv.com/">']
    for cid, name in channels:
        lines.append(f'  <channel id="{escape(cid, {chr(34): "&quot;"})}">'
                     f'<display-name lang="zh">{escape(name)}</display-name></channel>')
    for cid, s, e, t in programmes:
        lines.append(f'  <programme start="{ts(s)}" stop="{ts(e)}" '
                     f'channel="{escape(cid, {chr(34): "&quot;"})}">'
                     f'<title lang="zh">{escape(t)}</title></programme>')
    lines.append("</tv>")
    xml = ("\n".join(lines) + "\n").encode("utf-8")
    atomic_write(dest_dir, "epg.xml", xml)
    atomic_write(dest_dir, "epg.xml.gz", gzip.compress(xml, mtime=0))

    covered = {cid.split("@")[0] for cid, _ in channels}
    by_base = {}
    for cid, s, e, t in programmes:
        by_base.setdefault(cid.split("@")[0], {})[(s, e, t)] = True
    today_str = today.isoformat()
    page_channels = []
    seen = set()
    for ch in cn:
        base = ch["id"].split("@")[0]
        if base in seen:
            continue
        seen.add(base)
        items = [{"start": datetime.fromtimestamp(s, CST).strftime("%H:%M"),
                  "end": datetime.fromtimestamp(e, CST).strftime("%H:%M"),
                  "title": t, "ts": s}
                 for (s, e, t) in sorted(by_base.get(base, {}))
                 if datetime.fromtimestamp(s, CST).date() == today]
        page_channels.append({"id": ch["id"], "name": ch["name"],
                              "programmes": items or None})
    payload = {"date": today_str,
               "generated_at": datetime.now(CST).isoformat(timespec="seconds"),
               "source": "央视网官方节目表 (tv.cctv.com)",
               "total": len(page_channels),
               "covered": sum(1 for c in page_channels if c["programmes"]),
               "channels": page_channels}
    atomic_write(dest_dir, "epg.json",
                 json.dumps(payload, ensure_ascii=False).encode("utf-8"))
    print(f"[{datetime.now(CST).isoformat(timespec='seconds')}] epg: "
          f"{len(channels)} channel ids, {len(programmes)} programmes, "
          f"cn covered {payload['covered']}/{payload['total']}, failures {failures}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
