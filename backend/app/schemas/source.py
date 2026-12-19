from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from decimal import Decimal


class SourceCreate(BaseModel):
    title: str
    description: Optional[str] = None
    source_url: str
    source_type: str  # m3u, m3u8, txt, json
    format: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    is_public: bool = False
    is_anonymous: bool = False
    license: Optional[str] = None
    homepage: Optional[str] = None


class SourceUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    source_url: Optional[str] = None
    source_type: Optional[str] = None
    format: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    is_public: Optional[bool] = None
    is_official: Optional[bool] = None


class SourceResponse(BaseModel):
    id: int
    user_id: Optional[int]
    title: str
    description: Optional[str]
    source_url: str
    source_type: str
    format: Optional[str]
    category: Optional[str]
    tags: Optional[List[str]]
    is_public: bool
    is_official: bool
    status: str
    speed_score: Decimal
    last_check_at: Optional[datetime]
    check_count: int
    success_count: int
    created_at: datetime
    updated_at: datetime
    username: Optional[str] = None
    license: Optional[str] = None
    homepage: Optional[str] = None
    channel_count: Optional[int] = None
    last_response_ms: Optional[int] = None
    last_error: Optional[str] = None
    review_status: str = "approved"
    upstream_url: Optional[str] = None  # 已镜像源的上游原始地址（归属标注）
    
    class Config:
        from_attributes = True


class SourceListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[SourceResponse]

