from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from typing import Optional
from ..database import get_db
from ..models.user import User, UserRole
from ..schemas.source import SourceCreate, SourceUpdate, SourceResponse, SourceListResponse
from ..services.source_service import (
    create_source, get_source, get_sources, get_user_sources,
    update_source, delete_source
)
from ..api.auth import get_current_user

router = APIRouter()


async def get_current_user_optional(
    request: Request,
    db: Session = Depends(get_db)
) -> Optional[User]:
    """获取当前用户（可选）"""
    from fastapi.security import HTTPBearer
    from ..utils.security import decode_access_token
    
    # 从 Header 获取 token
    authorization = request.headers.get("Authorization")
    if not authorization or not authorization.startswith("Bearer "):
        return None
    
    token = authorization.replace("Bearer ", "")
    payload = decode_access_token(token)
    if not payload:
        return None
    user_id = payload.get("sub")
    if not user_id:
        return None
    return db.query(User).filter(User.id == int(user_id)).first()


@router.get("", response_model=SourceListResponse)
async def list_sources(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    is_official: Optional[bool] = None,
    order_by: str = Query("created_at", regex="^(created_at|speed_score|check_count)$"),
    order_desc: bool = Query(True),
    db: Session = Depends(get_db)
):
    """获取直播源列表"""
    skip = (page - 1) * page_size
    items, total = get_sources(
        db, skip, page_size, search, category, status, is_official, order_by, order_desc
    )
    
    # 添加用户名
    for item in items:
        if item.user_id:
            user = db.query(User).filter(User.id == item.user_id).first()
            item.username = user.username if user else None
    
    return SourceListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=items
    )


@router.get("/{source_id}", response_model=SourceResponse)
async def get_source_detail(source_id: int, db: Session = Depends(get_db)):
    """获取直播源详情"""
    source = get_source(db, source_id)
    if not source or not source.is_public or source.review_status != "approved":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="直播源不存在")
    if source.user_id:
        user = db.query(User).filter(User.id == source.user_id).first()
        source.username = user.username if user else None
    return source


@router.post("", response_model=SourceResponse, status_code=status.HTTP_201_CREATED)
async def create_new_source(
    source_data: SourceCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    """创建直播源"""
    try:
        current_user = await get_current_user_optional(request, db)
        if not current_user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="提交直播源需先登录，提交后进入审核队列")
        user_id = current_user.id
        source = create_source(db, source_data, user_id)
        
        if source.user_id:
            user = db.query(User).filter(User.id == source.user_id).first()
            source.username = user.username if user else None
        
        return source
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put("/{source_id}", response_model=SourceResponse)
async def update_source_detail(
    source_id: int,
    source_data: SourceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新直播源"""
    try:
        is_admin = current_user.role == UserRole.ADMIN
        source = update_source(db, source_id, source_data, current_user.id, is_admin)
        if not source:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="直播源不存在")
        
        if source.user_id:
            user = db.query(User).filter(User.id == source.user_id).first()
            source.username = user.username if user else None
        
        return source
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_source_detail(
    source_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除直播源"""
    try:
        is_admin = current_user.role == UserRole.ADMIN
        success = delete_source(db, source_id, current_user.id, is_admin)
        if not success:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="直播源不存在")
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))


@router.get("/my/list", response_model=SourceListResponse)
async def list_my_sources(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取我的直播源"""
    skip = (page - 1) * page_size
    items, total = get_user_sources(db, current_user.id, skip, page_size)
    
    for item in items:
        item.username = current_user.username
    
    return SourceListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=items
    )

