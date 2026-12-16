from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from ..database import Base


class CheckType(str, enum.Enum):
    AUTO = "auto"
    MANUAL = "manual"


class CheckStatus(str, enum.Enum):
    SUCCESS = "success"
    FAILED = "failed"


class MonitorLog(Base):
    __tablename__ = "monitor_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("sources.id", ondelete="CASCADE"), nullable=False, index=True)
    check_type = Column(Enum(CheckType, values_callable=lambda x: [e.value for e in x]), nullable=False)
    status = Column(Enum(CheckStatus, values_callable=lambda x: [e.value for e in x]), nullable=False)
    ping_latency = Column(Integer, nullable=True)
    http_response_time = Column(Integer, nullable=True)
    error_message = Column(Text, nullable=True)
    checked_at = Column(DateTime, server_default=func.now(), index=True)
    
    # 关系
    source = relationship("Source", back_populates="monitor_logs")

