from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.user import User
from ..schemas.speed import SpeedTestResponse, SpeedTestRequest
from ..services.speed_test_service import test_source_speed
from ..services.source_service import get_source
from ..api.auth import get_current_user

router = APIRouter()


@router.post("/test/{source_id}", response_model=SpeedTestResponse)
async def test_source_speed_endpoint(
    source_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """测试单个源速度"""
    source = get_source(db, source_id)
    if not source:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="直播源不存在")
    
    # 权限检查：只有创建者或管理员可以测试
    from ..models.user import UserRole
    if source.user_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权测试此直播源")
    
    speed_test = await test_source_speed(db, source)
    return speed_test


@router.post("/test/batch", response_model=List[SpeedTestResponse])
async def test_sources_speed_batch(
    source_ids: List[int],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """批量测试速度"""
    from ..models.user import UserRole
    results = []
    
    for source_id in source_ids:
        source = get_source(db, source_id)
        if not source:
            continue
        
        # 权限检查
        if source.user_id != current_user.id and current_user.role != UserRole.ADMIN:
            continue
        
        speed_test = await test_source_speed(db, source)
        results.append(speed_test)
    
    return results

