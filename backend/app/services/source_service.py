from sqlalchemy.orm import Session
from sqlalchemy import or_, desc
from typing import Optional, List
from ..models.source import Source, SourceType, SourceStatus
from ..models.user import User
from ..schemas.source import SourceCreate, SourceUpdate
from ..utils.validator import validate_source_content, validate_source_url
from ..utils.sanitize import sanitize_string, sanitize_url, sanitize_tags


def create_source(db: Session, source_data: SourceCreate, user_id: Optional[int] = None) -> Source:
    """创建直播源"""
    # 清理输入
    title = sanitize_string(source_data.title, max_length=200)
    description = sanitize_string(source_data.description, max_length=1000) if source_data.description else None
    category = sanitize_string(source_data.category, max_length=50) if source_data.category else None
    tags = sanitize_tags(source_data.tags) if source_data.tags else []
    
    # 验证内容
    if source_data.source_url.startswith(('http://', 'https://')):
        # URL 格式
        source_url = sanitize_url(source_data.source_url)
        is_valid, error = validate_source_url(source_url)
        if not is_valid:
            raise ValueError(error)
    else:
        # 内容格式
        source_url = source_data.source_url
        is_valid, error = validate_source_content(source_url, source_data.source_type)
        if not is_valid:
            raise ValueError(error)
    
    db_source = Source(
        user_id=None if source_data.is_anonymous else user_id,
        title=title,
        description=description,
        source_url=source_url,
        source_type=SourceType(source_data.source_type),
        format=sanitize_string(source_data.format, max_length=20) if source_data.format else None,
        category=category,
        tags=tags,
        is_public=False,
        license=sanitize_string(source_data.license, max_length=200) if getattr(source_data, 'license', None) else None,
        homepage=sanitize_url(source_data.homepage) if getattr(source_data, 'homepage', None) else None,
        review_status="pending",
        status=SourceStatus.INACTIVE
    )
    db.add(db_source)
    db.commit()
    db.refresh(db_source)
    return db_source


def get_source(db: Session, source_id: int) -> Optional[Source]:
    """获取直播源"""
    return db.query(Source).filter(Source.id == source_id).first()


def get_sources(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    search: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    is_official: Optional[bool] = None,
    order_by: str = "created_at",
    order_desc: bool = True
) -> tuple[List[Source], int]:
    """获取直播源列表"""
    query = db.query(Source)
    
    # 只显示公开且已审核的
    query = query.filter(Source.is_public == True, Source.review_status == "approved")
    
    # 搜索
    if search:
        query = query.filter(
            or_(
                Source.title.contains(search),
                Source.description.contains(search)
            )
        )
    
    # 分类筛选
    if category:
        query = query.filter(Source.category == category)
    
    # 状态筛选
    if status:
        query = query.filter(Source.status == SourceStatus(status))
    
    # 官方推荐筛选
    if is_official is not None:
        query = query.filter(Source.is_official == is_official)
    
    # 排序
    order_column = getattr(Source, order_by, Source.created_at)
    if order_desc:
        query = query.order_by(desc(order_column))
    else:
        query = query.order_by(order_column)
    
    total = query.count()
    items = query.offset(skip).limit(limit).all()
    
    return items, total


def get_user_sources(db: Session, user_id: int, skip: int = 0, limit: int = 20) -> tuple[List[Source], int]:
    """获取用户的直播源"""
    query = db.query(Source).filter(Source.user_id == user_id)
    total = query.count()
    items = query.order_by(desc(Source.created_at)).offset(skip).limit(limit).all()
    return items, total


def update_source(db: Session, source_id: int, source_data: SourceUpdate, user_id: Optional[int] = None, is_admin: bool = False) -> Optional[Source]:
    """更新直播源"""
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        return None
    
    # 权限检查
    if not is_admin and source.user_id != user_id:
        raise PermissionError("无权修改此直播源")
    
    # 更新字段（清理输入）
    if source_data.title is not None:
        source.title = sanitize_string(source_data.title, max_length=200)
    if source_data.description is not None:
        source.description = sanitize_string(source_data.description, max_length=1000)
    if source_data.source_url is not None:
        # 验证新内容
        if source_data.source_url.startswith(('http://', 'https://')):
            is_valid, error = validate_source_url(source_data.source_url)
            if not is_valid:
                raise ValueError(error)
        else:
            source_type = source_data.source_type or source.source_type.value
            is_valid, error = validate_source_content(source_data.source_url, source_type)
            if not is_valid:
                raise ValueError(error)
        source.source_url = source_data.source_url
    if source_data.source_type is not None:
        source.source_type = SourceType(source_data.source_type)
    if source_data.format is not None:
        source.format = source_data.format
    if source_data.category is not None:
        source.category = sanitize_string(source_data.category, max_length=50)
    if source_data.tags is not None:
        source.tags = sanitize_tags(source_data.tags)
    if source_data.is_public is not None:
        source.is_public = source_data.is_public
    if source_data.is_official is not None and is_admin:
        source.is_official = source_data.is_official
    
    db.commit()
    db.refresh(source)
    return source


def delete_source(db: Session, source_id: int, user_id: Optional[int] = None, is_admin: bool = False) -> bool:
    """删除直播源"""
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        return False
    
    # 权限检查
    if not is_admin and source.user_id != user_id:
        raise PermissionError("无权删除此直播源")
    
    db.delete(source)
    db.commit()
    return True

