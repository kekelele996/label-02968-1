from datetime import timedelta, datetime
from typing import List, Optional
from collections import defaultdict
from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from contextlib import asynccontextmanager
import logging
import logging.handlers
import os
import json
import time

# ========== 结构化日志配置 ==========
# 确保日志目录存在
os.makedirs("logs", exist_ok=True)

class JsonFormatter(logging.Formatter):
    """结构化 JSON 日志格式化器"""
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        if record.exc_info and record.exc_info[1]:
            log_data["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_data, ensure_ascii=False)

# 应用日志 —— 滚动归档到文件（最大 5MB/文件，保留 3 份历史）
app_file_handler = logging.handlers.RotatingFileHandler(
    "logs/app.log", maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
)
app_file_handler.setLevel(logging.INFO)
app_file_handler.setFormatter(JsonFormatter())

# 控制台日志 —— 便于开发调试
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(logging.Formatter(
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
))

# 访问日志 —— 单独归档到 access.log
access_file_handler = logging.handlers.RotatingFileHandler(
    "logs/access.log", maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
)
access_file_handler.setLevel(logging.INFO)
access_file_handler.setFormatter(JsonFormatter())

# 主应用 logger
logger = logging.getLogger("nba_app")
logger.setLevel(logging.INFO)
logger.addHandler(app_file_handler)
logger.addHandler(console_handler)

# 访问日志 logger
access_logger = logging.getLogger("nba_app.access")
access_logger.setLevel(logging.INFO)
access_logger.addHandler(access_file_handler)
access_logger.addHandler(console_handler)
access_logger.propagate = False  # 避免重复输出

from database import engine, Base, get_db
import models, schemas, crud, auth
from config import settings

# --- Context Manager for Startup ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 创建数据库表
    Base.metadata.create_all(bind=engine)
    # 初始化种子数据 —— 首次启动时注入默认管理员和示范球队/球员
    db = next(get_db())
    admin = crud.get_user_by_username(db, "admin")
    if not admin:
        crud.create_user(db, schemas.UserCreate(username="admin", password="Admin@2024!"))
        logger.info("已初始化默认管理员账号")
        
        # 注入示范球队和球员种子数据
        t1 = crud.create_team(db, schemas.TeamCreate(name="Lakers", city="Los Angeles", championships=17))
        t2 = crud.create_team(db, schemas.TeamCreate(name="Warriors", city="Golden State", championships=7))
        crud.create_player(db, schemas.PlayerCreate(name="LeBron James", position="SF", points_per_game=25.0, rebounds_per_game=7.5, assists_per_game=7.4, team_id=t1.id))
        crud.create_player(db, schemas.PlayerCreate(name="Stephen Curry", position="PG", points_per_game=24.6, rebounds_per_game=4.7, assists_per_game=6.5, team_id=t2.id))
        crud.create_player(db, schemas.PlayerCreate(name="Anthony Davis", position="PF", points_per_game=24.0, rebounds_per_game=10.6, assists_per_game=2.4, team_id=t1.id))
        logger.info("已初始化种子数据（示范球队和球员）")
    yield

app = FastAPI(title="NBA 数据管理系统 API", lifespan=lifespan)

# ========== 全局异常处理 ==========
@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    logger.error(f"Database Integrity Error: {exc.orig}")
    return JSONResponse(
        status_code=400,
        content={"detail": "数据存在冲突或违反唯一约束限制。"}
    )

@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
    logger.error(f"Database Error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "数据库操作发生异常。"}
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unexpected Error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "服务器内部发生未知错误。"}
    )

# CORS 中间件 —— 通过环境变量配置域名白名单
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

# ========== 请求访问日志中间件 ==========
class AccessLogMiddleware(BaseHTTPMiddleware):
    """记录每个 HTTP 请求的方法、路径、状态码和耗时"""
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        duration_ms = round((time.time() - start_time) * 1000, 2)
        access_logger.info(
            f"{request.method} {request.url.path} -> {response.status_code} ({duration_ms}ms)"
        )
        return response

app.add_middleware(AccessLogMiddleware)

# ========== 注册路由模块 ==========
from routers import auth_router, players_router, teams_router

app.include_router(auth_router.router)
app.include_router(players_router.router)
app.include_router(teams_router.router)
