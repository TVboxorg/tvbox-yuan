from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import Optional
from ..database import get_db
from ..schemas.user import UserCreate, UserLogin, UserResponse, Token
from ..schemas.source import SourceResponse
from ..services.auth_service import create_user, authenticate_user, create_token_for_user
from ..utils.security import decode_access_token
from ..models.user import User

router = APIRouter()

import hashlib, hmac, random, time
from ..config import settings as _settings

def _captcha_sig(a: int, b: int, ts: int) -> str:
    msg = f"{a}+{b}@{ts}".encode()
    return hmac.new(_settings.JWT_SECRET_KEY.encode(), msg, hashlib.sha256).hexdigest()[:24]

@router.get("/captcha")
async def get_captcha():
    a, b = random.randint(2, 9), random.randint(2, 9)
    ts = int(time.time())
    return {"question": f"{a} + {b} = ?", "token": f"{a}.{b}.{ts}.{_captcha_sig(a, b, ts)}"}

def _verify_captcha(token, answer) -> bool:
    try:
        a, b, ts, sig = token.split(".")
        a, b, ts = int(a), int(b), int(ts)
        if abs(int(time.time()) - ts) > 600:
            return False
        return hmac.compare_digest(sig, _captcha_sig(a, b, ts)) and int(answer) == a + b
    except Exception:
        return False

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl="api/auth/login", auto_error=False)


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """获取当前用户（必需）"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的认证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    user_id: str = payload.get("sub")
    if user_id is None:
        raise credentials_exception
    
    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None:
        raise credentials_exception
    
    return user


async def get_current_user_optional(
    token: Optional[str] = Depends(oauth2_scheme_optional),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """获取当前用户（可选）"""
    if not token:
        return None
    
    try:
        payload = decode_access_token(token)
        if payload is None:
            return None
        
        user_id: str = payload.get("sub")
        if user_id is None:
            return None
        
        user = db.query(User).filter(User.id == int(user_id)).first()
        return user
    except Exception:
        return None


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """用户注册"""
    if not _verify_captcha(user_data.captcha_token, user_data.captcha_answer):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="验证码不正确或已过期")
    try:
        user = create_user(db, user_data)
        return user
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """用户登录"""
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_token_for_user(user)
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """获取当前用户信息"""
    return current_user

