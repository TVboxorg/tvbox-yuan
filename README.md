# TVBox 开源直播源目录（yuan.tvbox.org）

合规开源直播源目录 + 健康监测平台：只收录权利清晰的源（iptv-org 免费频道列表等），
标注来源与许可，每日检查可达性、响应时间与频道数。用户提交自有源需审核后才公开。
本站不托管、不转播任何频道内容。

线上：https://yuan.tvbox.org/ （中文 / English / 繁體）

## 结构
- `backend/` FastAPI + SQLAlchemy + MySQL，`seed_sources.py` 做迁移+合规种子+首轮监测
- `frontend/` 三语静态前端，由 `tools/build_frontend.py` 生成
- 公开 API：`/api/sources`、`/api/public/official?format=m3u|txt|json`、`/api/health`

## 部署
```bash
cp .env.example .env   # 填数据库与 JWT 密钥，.env 不要进仓库、不要放 webroot 可下载位置
cd backend && pip install -r requirements.txt
python seed_sources.py            # 迁移 + 种子 + 首轮健康检查
python run.py                     # uvicorn :8000，含每日监测定时任务
python ../tools/build_frontend.py # 生成前端，同步 frontend/ 到 webroot
```
Nginx：静态文件直出，`/api` 与 `/health` 反代到 127.0.0.1:8000，并封堵
`backend/`、`database/`、`.env`、`*.md|py|sql|sh` 等路径。

---

# TVBox Open Live Source Directory

A compliant open live-source directory with health monitoring: only rights-clear
playlists (iptv-org free channels and similar), each labelled with source and
licence and checked daily. User submissions are reviewed before going public.
We host and rebroadcast nothing.

Live: https://yuan.tvbox.org/ · API: `/api/sources`, `/api/public/official?format=m3u`, `/api/health`
Deploy: see the Chinese section above. MIT licence.
