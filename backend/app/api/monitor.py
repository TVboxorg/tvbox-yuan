from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from ..models.user import User
from ..schemas.monitor import MonitorLogResponse, MonitorCheckRequest
from ..services.monitor_service import check_source, get_monitor_logs
from ..services.source_service import get_source
from ..models.monitor_log import CheckType
from ..api.auth import get_current_user_optional

router = APIRouter()


@router.post("/check/{source_id}", response_model=MonitorLogResponse)
async def check_source_availability(
    source_id: int,
    check_type: str = "manual",
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """手动触发监测"""
    source = get_source(db, source_id)
    if not source:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="直播源不存在")
    
    # 权限检查：只有登录用户才能触发监测，且必须是创建者或管理员
    if not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="请先登录才能进行监测")
    
    from ..models.user import UserRole
    if source.user_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权监测此直播源")
    
    check_type_enum = CheckType.MANUAL if check_type == "manual" else CheckType.AUTO
    log = await check_source(db, source, check_type_enum)
    return log


@router.get("/logs/{source_id}", response_model=List[MonitorLogResponse])
async def get_source_monitor_logs(
    source_id: int,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取监测历史"""
    source = get_source(db, source_id)
    if not source:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="直播源不存在")
    
    logs = get_monitor_logs(db, source_id, limit)
    return logs

