from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta, datetime
from collections import defaultdict
import logging

from database import get_db
import schemas, crud, auth
from config import settings

logger = logging.getLogger("nba_app")

router = APIRouter(prefix="/api", tags=["认证"])

# ========== 登录防爆破 ==========
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_SECONDS = 300  # 5 分钟
login_attempts: dict = defaultdict(lambda: {"count": 0, "locked_until": None})


@router.post("/token", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    username = form_data.username
    # 防爆破检查：若该用户名已被锁定，直接拒绝
    attempt_info = login_attempts[username]
    if attempt_info["locked_until"] and datetime.utcnow() < attempt_info["locked_until"]:
        remaining = int((attempt_info["locked_until"] - datetime.utcnow()).total_seconds())
        logger.warning(f"登录被锁定：用户 '{username}'，剩余 {remaining} 秒")
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"登录失败次数过多，请在 {remaining} 秒后重试。",
        )

    user = crud.get_user_by_username(db, username=username)
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        # 记录失败次数
        attempt_info["count"] += 1
        if attempt_info["count"] >= MAX_LOGIN_ATTEMPTS:
            attempt_info["locked_until"] = datetime.utcnow() + timedelta(seconds=LOCKOUT_SECONDS)
            attempt_info["count"] = 0
            logger.warning(f"用户 '{username}' 连续登录失败 {MAX_LOGIN_ATTEMPTS} 次，已锁定 {LOCKOUT_SECONDS} 秒")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 登录成功，重置失败计数
    login_attempts.pop(username, None)
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    logger.info(f"用户 '{username}' 登录成功")
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/register", response_model=schemas.User)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="该用户名已被注册")
    return crud.create_user(db=db, user=user)
