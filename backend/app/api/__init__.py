from fastapi import APIRouter

api_router = APIRouter()

from . import auth, sources, monitor, speed, public

api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(sources.router, prefix="/sources", tags=["直播源"])
api_router.include_router(monitor.router, prefix="/monitor", tags=["监测"])
api_router.include_router(speed.router, prefix="/speed", tags=["速度测试"])
api_router.include_router(public.router, prefix="/public", tags=["公开API"])

