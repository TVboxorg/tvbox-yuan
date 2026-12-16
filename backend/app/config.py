from pydantic_settings import BaseSettings
from typing import List
import os
from pathlib import Path
from dotenv import load_dotenv

# 加载 .env 文件（从项目根目录）
# .env 放在 backend/ 下，不进 webroot 根目录、不进仓库
for _p in (Path(__file__).parent.parent / ".env", Path(__file__).parent.parent.parent / ".env"):
    if _p.exists():
        load_dotenv(dotenv_path=_p)
        break


class Settings(BaseSettings):
    # 数据库配置
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_NAME: str = os.getenv("DB_NAME", "yuan")
    DB_USER: str = os.getenv("DB_USER", "yuan")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")
    
    # JWT 配置
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "change-me-in-env")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_EXPIRE_MINUTES: int = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))
    
    # 应用配置
    API_PREFIX: str = os.getenv("API_PREFIX", "/api")
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    CORS_ORIGINS: List[str] = ["*"]
    
    # 任务调度配置
    MONITOR_INTERVAL_HOURS: int = int(os.getenv("MONITOR_INTERVAL_HOURS", "24"))
    SPEED_TEST_INTERVAL_HOURS: int = int(os.getenv("SPEED_TEST_INTERVAL_HOURS", "24"))
    
    @property
    def database_url(self) -> str:
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

