from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class MonitorCheckRequest(BaseModel):
    source_id: int


class MonitorLogResponse(BaseModel):
    id: int
    source_id: int
    check_type: str
    status: str
    ping_latency: Optional[int]
    http_response_time: Optional[int]
    error_message: Optional[str]
    checked_at: datetime
    
    class Config:
        from_attributes = True

