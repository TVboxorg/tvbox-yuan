"""自有域名订阅地址映射。

DB 中 source_url 保留上游原始地址（健康监测查上游）；
对外输出（页面/API/复制按钮）映射为 yuan.tvbox.org/m3u/<slug>.m3u，
该目录由 tools/sync_m3u.py 每日同步各上游播放列表文本（iptv-org Unlicense、
TDTChannels Apache-2.0、OpenIPTVItaly MIT、json-teles Unlicense），官方新闻合集由本站精选官方公开流组包。
来源与许可标注仍保留各上游出处。
"""

MIRROR_BASE = "https://yuan.tvbox.org/m3u"

# 上游地址 -> 自有 slug（与 tools/sync_m3u.py 保持一致）
UPSTREAM_TO_SLUG = {
    "https://iptv-org.github.io/iptv/countries/cn.m3u": "cn",
    "https://iptv-org.github.io/iptv/countries/tw.m3u": "tw",
    "https://iptv-org.github.io/iptv/countries/hk.m3u": "hk",
    "https://iptv-org.github.io/iptv/languages/zho.m3u": "zho",
    "https://iptv-org.github.io/iptv/index.m3u": "index",
    "https://iptv-org.github.io/iptv/categories/news.m3u": "news",
    "https://iptv-org.github.io/iptv/categories/sports.m3u": "sports",
    "https://iptv-org.github.io/iptv/categories/movies.m3u": "movies",
    "https://iptv-org.github.io/iptv/categories/music.m3u": "music",
    "https://iptv-org.github.io/iptv/categories/documentary.m3u": "documentary",
    "https://iptv-org.github.io/iptv/categories/kids.m3u": "kids",
    # 2026-12-28 扩充（许可实证：Apache-2.0 / MIT / Unlicense）
    "https://www.tdtchannels.com/lists/tv.m3u8": "tdt",
    "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/main/OpenIPTVItaly.m3u": "italy",
    "https://raw.githubusercontent.com/Alplox/json-teles/main/channels.m3u": "teles",
}


def public_source_url(url: str) -> str:
    """对外订阅地址：已镜像的源返回自有域名地址，其余原样返回。"""
    if not url:
        return url
    slug = UPSTREAM_TO_SLUG.get(url.strip())
    return f"{MIRROR_BASE}/{slug}.m3u" if slug else url


def upstream_source_url(url: str):
    """已镜像源的上游原始地址（归属标注用），未镜像返回 None。"""
    if url and url.strip() in UPSTREAM_TO_SLUG:
        return url.strip()
    return None
