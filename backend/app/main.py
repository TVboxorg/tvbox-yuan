from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .config import settings
from .database import engine, Base
from .api import api_router
from .middleware.rate_limit import rate_limit_middleware

# 创建数据库表
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="TVBox 开源直播源目录",
    description="yuan.tvbox.org 合规开源直播源目录与健康监测 API",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 添加速率限制中间件
@app.middleware("http")
async def add_rate_limit(request: Request, call_next):
    return await rate_limit_middleware(request, call_next)

# 注册路由
app.include_router(api_router, prefix=settings.API_PREFIX)


@app.get("/")
async def root():
    return {
        "message": "TVBox 直播源服务平台 API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/api/health")
async def api_health_check():
    return {"status": "ok"}


@app.get("/health")
async def health_check():
    return {"status": "ok"}

