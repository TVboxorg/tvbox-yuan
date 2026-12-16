#!/usr/bin/env python3
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import uvicorn
from app.main import app
from app.tasks.scheduler import start_scheduler, shutdown_scheduler
import atexit

if __name__ == "__main__":
    # 启动定时任务
    start_scheduler()
    
    # 注册关闭时的清理函数
    atexit.register(shutdown_scheduler)
    
    # 启动 FastAPI 应用
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False
    )

