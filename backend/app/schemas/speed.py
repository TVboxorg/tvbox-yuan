from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class SpeedTestRequest(BaseModel):
    source_id: int


class SpeedTestResponse(BaseModel):
    id: int
    source_id: int
    ping_latency: Optional[int]
    http_response_time: Optional[int]
    total_score: Optional[Decimal]
    tested_at: datetime
    
    class Config:
        from_attributes = True

