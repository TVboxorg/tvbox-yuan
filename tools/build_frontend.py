#!/usr/bin/env python3
"""生成三语静态前端到 frontend/（部署时同步到 webroot）。"""
from pathlib import Path
ROOT = Path(__file__).parent.parent
OUT = ROOT / "frontend"
DOMAIN = "https://yuan.tvbox.org"

LANGS = {
 "zh": dict(dir="", html="zh-CN", title="TVBox 开源直播源目录 - 合规免费频道订阅与健康监测",
   desc="精选权利清晰的开源直播源：iptv-org、TDTChannels、OpenIPTVItaly、json-teles 等开源清单与官方新闻合集，每日健康检查，订阅地址一键复制到 TVBox。",
   h1="开源直播源目录", logo="直播源",
   hero="只收录权利清晰的开源直播源（iptv-org、TDTChannels、OpenIPTVItaly、json-teles 等开源清单与官方公开流合集），标注来源与许可，每日检查可达性、响应时间与频道数。复制订阅地址，粘贴到 TVBox 的直播设置即可。",
   search="搜索直播源，如 中国、新闻、体育", nav_dir="目录", nav_app="开源应用", nav_forum="社区论坛", nav_submit="提交直播源", nav_login="登录",
   foot="本站只做合规开源直播源的目录与健康监测，不托管、不转播任何频道内容；频道权利归各广播机构所有。"),
 "en": dict(dir="en/", html="en", title="TVBox Open Live Sources — Curated Free Channel Playlists & Health Checks",
   desc="Curated, rights-clear open live-source playlists (iptv-org, TDTChannels, OpenIPTVItaly, json-teles and an official news collection), checked daily. Copy a subscription URL into TVBox.",
   h1="Open Live Source Directory", logo="Live Sources",
   hero="Only rights-clear open playlists (iptv-org, TDTChannels, OpenIPTVItaly, json-teles and official public streams), each labelled with source and licence and checked daily for reachability, response time and channel count. Copy a subscription URL into TVBox live settings.",
   search="Search sources, e.g. China, news, sports", nav_dir="Directory", nav_app="Open Apps", nav_forum="Forum", nav_submit="Submit", nav_login="Log in",
   foot="A directory and health monitor for compliant open live sources. We host and rebroadcast nothing; channel rights belong to their broadcasters."),
 "tw": dict(dir="tw/", html="zh-TW", title="TVBox 開源直播源目錄 - 合規免費頻道訂閱與健康監測",
   desc="精選權利清晰的開源直播源：iptv-org、TDTChannels、OpenIPTVItaly、json-teles 等開源清單與官方新聞合集，每日健康檢查，訂閱地址一鍵複製到 TVBox。",
   h1="開源直播源目錄", logo="直播源",
   hero="只收錄權利清晰的開源直播源（iptv-org、TDTChannels、OpenIPTVItaly、json-teles 等開源清單與官方公開流合集），標註來源與授權，每日檢查可達性、回應時間與頻道數。複製訂閱地址，貼上到 TVBox 的直播設定即可。",
   search="搜尋直播源，如 中國、新聞、體育", nav_dir="目錄", nav_app="開源應用", nav_forum="社區論壇", nav_submit="提交直播源", nav_login="登入",
   foot="本站只做合規開源直播源的目錄與健康監測，不託管、不轉播任何頻道內容；頻道權利歸各廣播機構所有。"),
}

def head(cfg, path, title=None, desc=None):
    alt = "".join(f'<link rel="alternate" hreflang="{c["html"]}" href="{DOMAIN}/{c["dir"]}{path}">\n' for c in LANGS.values())
    alt += f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}/{path}">\n'
    return f"""<!DOCTYPE html>
<html lang="{cfg['html']}">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title or cfg['title']}</title>
<meta name="description" content="{desc or cfg['desc']}">
<link rel="canonical" href="{DOMAIN}/{cfg['dir']}{path}">
{alt}<meta property="og:type" content="website"><meta property="og:title" content="{title or cfg['title']}">
<meta property="og:description" content="{desc or cfg['desc']}"><meta property="og:url" content="{DOMAIN}/{cfg['dir']}{path}">
<meta name="twitter:card" content="summary">
<link rel="icon" href="/favicon.ico">
<link rel="stylesheet" href="/assets/style.css?v=20261216c">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebSite","name":"{cfg['title']}","url":"{DOMAIN}/{cfg['dir']}"}}</script>
</head>"""

def top(cfg):
    return f"""<body>
<header class="top"><a class="logo" href="/{cfg['dir']}">TVBox <span>{cfg['logo']}</span></a>
<nav><a href="/{cfg['dir']}">{cfg['nav_dir']}</a><a href="https://app.tvbox.org/">{cfg['nav_app']}</a>
<a href="https://www.tvbox.org/">{cfg['nav_forum']}</a><a href="/create_source.html">{cfg['nav_submit']}</a>
<a href="/login.html">{cfg['nav_login']}</a><a href="/">中文</a><a href="/en/">EN</a><a href="/tw/">繁體</a></nav></header>"""

def foot(cfg):
    return f"""<footer><p>{cfg['foot']}</p>
<p><a href="https://www.tvbox.org/">TVBox.org</a> · <a href="https://app.tvbox.org/">app.tvbox.org</a> · <a href="https://github.com/TVboxorg/tvbox-yuan">GitHub</a></p></footer>
<script src="/assets/app.js"></script></body></html>"""

for cfg in LANGS.values():
    d = OUT / cfg["dir"]; d.mkdir(parents=True, exist_ok=True)
    index = head(cfg, "") + top(cfg) + f"""
<main><section class="hero"><h1>{cfg['h1']}</h1><p>{cfg['hero']}</p>
<div class="tools"><input id="q" type="search" placeholder="{cfg['search']}" aria-label="{cfg['search']}">
<div class="filters" id="filters"></div></div></section>
<section class="grid" id="grid"></section></main>""" + foot(cfg)
    (d / "index.html").write_text(index, encoding="utf-8")
    detail = head(cfg, "source.html") + top(cfg) + """
<main class="detail" id="detail"></main>""" + foot(cfg)
    (d / "source.html").write_text(detail, encoding="utf-8")

# 账号页（中文，功能入口）
cfg = LANGS["zh"]
pages = {
"login.html": ("登录", """
<main><form class="card" id="f"><h1>登录</h1>
<label>用户名</label><input name="username" required autocomplete="username">
<label>密码</label><input name="password" type="password" required autocomplete="current-password">
<div class="actions"><button class="btn">登录</button><a class="btn ghost" href="/register.html">注册</a></div>
<p class="msg" id="msg"></p></form></main>
<script>
document.getElementById('f').onsubmit=async e=>{e.preventDefault();const fd=new FormData(e.target);
const r=await fetch('/api/auth/login',{method:'POST',body:new URLSearchParams(fd)});
const d=await r.json();const m=document.getElementById('msg');
if(r.ok){localStorage.setItem('token',d.access_token);m.textContent='登录成功，正在跳转…';location.href='/my_sources.html';}
else m.textContent=d.detail||'登录失败';};
</script>"""),
"register.html": ("注册", """
<main><form class="card" id="f"><h1>注册</h1>
<label>用户名</label><input name="username" required autocomplete="username">
<label>邮箱（可选）</label><input name="email" type="email" autocomplete="email">
<label>密码</label><input name="password" type="password" required autocomplete="new-password">
<label id="capq">验证码</label><input name="captcha_answer" required inputmode="numeric">
<div class="actions"><button class="btn">注册</button><a class="btn ghost" href="/login.html">登录</a></div>
<p class="msg" id="msg"></p></form></main>
<script>
let capToken='';
async function loadCap(){const r=await fetch('/api/auth/captcha');const d=await r.json();capToken=d.token;
document.getElementById('capq').textContent='验证码：'+d.question;}
loadCap();
document.getElementById('f').onsubmit=async e=>{e.preventDefault();const fd=Object.fromEntries(new FormData(e.target));
if(!fd.email)delete fd.email;fd.captcha_token=capToken;
const r=await fetch('/api/auth/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(fd)});
const d=await r.json();const m=document.getElementById('msg');
if(r.ok){m.textContent='注册成功，请登录。';setTimeout(()=>location.href='/login.html',800);}
else{m.textContent=d.detail||'注册失败';loadCap();}};
</script>"""),
"create_source.html": ("提交直播源", """
<main><form class="card" id="f"><h1>提交直播源</h1>
<p class="note">只接受权利清晰的源（自有、官方公开、开源许可）。提交后进入审核队列，审核通过才公开；侵权源会被下架。</p>
<label>标题</label><input name="title" required maxlength="200">
<label>订阅地址（m3u/txt/json 的 URL）</label><input name="source_url" required type="url">
<label>格式</label><select name="source_type"><option>m3u</option><option>txt</option><option>json</option></select>
<label>分类</label><input name="category" maxlength="50" placeholder="如 新闻 / 体育 / 地区">
<label>来源与许可说明</label><input name="license" maxlength="200" placeholder="如 iptv-org（Unlicense）">
<label>介绍</label><textarea name="description" rows="3"></textarea>
<div class="actions"><button class="btn">提交审核</button></div>
<p class="msg" id="msg"></p></form></main>
<script>
document.getElementById('f').onsubmit=async e=>{e.preventDefault();const t=localStorage.getItem('token');
const m=document.getElementById('msg');
if(!t){m.innerHTML='请先<a href="/login.html">登录</a>再提交。';return;}
const fd=Object.fromEntries(new FormData(e.target));
const r=await fetch('/api/sources',{method:'POST',headers:{'Content-Type':'application/json','Authorization':'Bearer '+t},body:JSON.stringify(fd)});
const d=await r.json();
m.textContent=r.ok?'已提交，审核通过后公开。':(d.detail||'提交失败');};
</script>"""),
"my_sources.html": ("我的提交", """
<main><h1>我的提交</h1><section class="grid" id="grid"></section><p class="note" id="msg"></p></main>
<script>
(async()=>{const t=localStorage.getItem('token');const m=document.getElementById('msg');
if(!t){m.innerHTML='请先<a href="/login.html">登录</a>。';return;}
const r=await fetch('/api/sources/my/list',{headers:{'Authorization':'Bearer '+t}});
if(!r.ok){m.textContent='加载失败，请重新登录。';return;}
const d=await r.json();
document.getElementById('grid').innerHTML=(d.items||[]).map(x=>
`<article class="card"><h2>${x.title}</h2><p>${x.source_url}</p>
<div class="meta"><span class="tag">${x.review_status==='approved'?'已公开':'待审核'}</span></div></article>`).join('')
||'<p class="note">还没有提交。</p>';})();
</script>"""),
}
for name, (title, body) in pages.items():
    (OUT / name).write_text(head(cfg, name, f"{title} | TVBox 开源直播源目录") + top(cfg) + body + foot(cfg), encoding="utf-8")

(OUT / "robots.txt").write_text("User-agent: *\nAllow: /\nDisallow: /api/\nSitemap: https://yuan.tvbox.org/sitemap.xml\n", encoding="utf-8")
print("frontend built")
