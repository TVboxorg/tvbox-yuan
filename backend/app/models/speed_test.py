from sqlalchemy import Column, Integer, DateTime, ForeignKey, DECIMAL
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..database import Base


class SpeedTest(Base):
    __tablename__ = "speed_tests"
    
    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("sources.id", ondelete="CASCADE"), nullable=False, index=True)
    ping_latency = Column(Integer, nullable=True)
    http_response_time = Column(Integer, nullable=True)
    total_score = Column(DECIMAL(10, 2), nullable=True)
    tested_at = Column(DateTime, server_default=func.now(), index=True)
    
    # 关系
    source = relationship("Source", back_populates="speed_tests")

