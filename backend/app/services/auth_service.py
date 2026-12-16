from sqlalchemy.orm import Session
from datetime import timedelta
from ..models.user import User, UserRole
from ..utils.security import verify_password, get_password_hash, create_access_token
from ..utils.sanitize import sanitize_string
from ..config import settings
from ..schemas.user import UserCreate, UserLogin


def create_user(db: Session, user_data: UserCreate) -> User:
    """创建用户"""
    # 清理输入
    username = sanitize_string(user_data.username, max_length=50)
    email = sanitize_string(user_data.email, max_length=100) if user_data.email else None
    
    # 验证用户名格式
    if not username or len(username) < 3:
        raise ValueError("用户名至少需要3个字符")
    
    # 检查用户名是否已存在
    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        raise ValueError("用户名已存在")
    
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        username=username,
        password_hash=hashed_password,
        email=email,
        role=UserRole.USER
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, username: str, password: str) -> User | None:
    """验证用户"""
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    if not user.is_active:
        return None
    return user


def create_token_for_user(user: User) -> str:
    """为用户创建 Token"""
    access_token_expires = timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    token_data = {"sub": str(user.id), "username": user.username, "role": user.role.value}
    return create_access_token(data=token_data, expires_delta=access_token_expires)

