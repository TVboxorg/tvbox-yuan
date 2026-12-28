# TVBox 开源直播源目录（yuan.tvbox.org）

合规开源直播源目录 + 健康监测平台：只收录权利清晰的源（iptv-org、TDTChannels、OpenIPTVItaly、json-teles 等开源清单与官方新闻合集），
标注来源与许可，每日检查可达性、响应时间与频道数。用户提交自有源需审核后才公开。
本站不转播任何频道内容。订阅地址为自有域名（`https://yuan.tvbox.org/m3u/<slug>.m3u`），
播放列表文本由 `tools/sync_m3u.py` 每日从各上游同步（iptv-org Unlicense、TDTChannels Apache-2.0、OpenIPTVItaly MIT、json-teles Unlicense；官方新闻合集为本站精选 DW/France 24/NHK World/CGTN 等官方公开流组包并每日探活），来源与许可在页面/API 标注，
上游原始地址见 API 的 `upstream_url` 字段。

线上：https://yuan.tvbox.org/ （中文 / English / 繁體）

## 结构
- `backend/` FastAPI + SQLAlchemy + MySQL，`seed_sources.py` 做迁移+合规种子+首轮监测
- `frontend/` 三语静态前端，由 `tools/build_frontend.py` 生成
- 公开 API：`/api/sources`、`/api/public/official?format=m3u|txt|json`、`/api/health`
- EPG 节目单：`https://yuan.tvbox.org/epg.xml`（今日节目页 `/epg.html`，覆盖央视与主要卫视，未覆盖频道明示暂无）

## 部署
```bash
cp .env.example .env   # 填数据库与 JWT 密钥，.env 不要进仓库、不要放 webroot 可下载位置
cd backend && pip install -r requirements.txt
python seed_sources.py            # 迁移 + 种子 + 首轮健康检查
python run.py                     # uvicorn :8000，含每日监测定时任务
python ../tools/build_frontend.py # 生成前端，同步 frontend/ 到 webroot
python ../tools/sync_m3u.py /path/to/webroot/m3u  # 同步播放列表，cron 每日跑
python ../tools/sync_epg.py /path/to/webroot      # 自抓 EPG 节目单（央视网官方节目表，只留时间+节目名），cron 每日两次
```
Nginx：静态文件直出，`/api` 与 `/health` 反代到 127.0.0.1:8000，并封堵
`backend/`、`database/`、`.env`、`*.md|py|sql|sh` 等路径。

---

# TVBox Open Live Source Directory

A compliant open live-source directory with health monitoring: only rights-clear
playlists (iptv-org, TDTChannels, OpenIPTVItaly, json-teles and an official news collection), each labelled with source and
licence and checked daily. User submissions are reviewed before going public.
We rebroadcast nothing. Subscription URLs are on our own domain
(`https://yuan.tvbox.org/m3u/<slug>.m3u`); playlist text is synced daily from
upstream by `tools/sync_m3u.py` (iptv-org Unlicense, TDTChannels Apache-2.0, OpenIPTVItaly MIT, json-teles Unlicense; the official news collection is curated by us from broadcasters' public streams and probed daily), with source/licence
labelled on pages and in the API (`upstream_url`).

Live: https://yuan.tvbox.org/ · API: `/api/sources`, `/api/public/official?format=m3u`, `/api/health`
Deploy: see the Chinese section above. MIT licence.
