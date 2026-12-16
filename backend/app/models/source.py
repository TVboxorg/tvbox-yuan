from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Enum, ForeignKey, DECIMAL, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from ..database import Base


class SourceType(str, enum.Enum):
    M3U = "m3u"
    M3U8 = "m3u8"
    TXT = "txt"
    JSON = "json"


class SourceStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    CHECKING = "checking"


class Source(Base):
    __tablename__ = "sources"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    source_url = Column(Text, nullable=False)
    source_type = Column(Enum(SourceType, values_callable=lambda x: [e.value for e in x]), nullable=False)
    format = Column(String(20), nullable=True)
    category = Column(String(50), nullable=True)
    tags = Column(JSON, nullable=True)
    is_public = Column(Boolean, default=True, nullable=False)
    is_official = Column(Boolean, default=False, nullable=False, index=True)
    status = Column(Enum(SourceStatus, values_callable=lambda x: [e.value for e in x]), default=SourceStatus.ACTIVE, nullable=False, index=True)
    speed_score = Column(DECIMAL(10, 2), default=0, nullable=False, index=True)
    license = Column(String(200), nullable=True)
    homepage = Column(String(500), nullable=True)
    channel_count = Column(Integer, nullable=True)
    last_response_ms = Column(Integer, nullable=True)
    last_error = Column(String(500), nullable=True)
    review_status = Column(String(20), default="approved", nullable=False, index=True)
    last_check_at = Column(DateTime, nullable=True)
    check_count = Column(Integer, default=0, nullable=False)
    success_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # 关系
    user = relationship("User", backref="sources")
    monitor_logs = relationship("MonitorLog", back_populates="source", cascade="all, delete-orphan")
    speed_tests = relationship("SpeedTest", back_populates="source", cascade="all, delete-orphan")

