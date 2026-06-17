"""
应用配置模块
使用 pydantic-settings 从环境变量加载配置，符合"密钥不入仓"的专业实践。
本地开发请创建 backend/.env 文件并设置 SECRET_KEY（.env 已在 .gitignore 中排除）。
"""
import os
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # JWT 密钥 —— 必须通过环境变量或 .env 文件注入，不提供硬编码默认值
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7天

    # CORS 允许的源地址列表，多个地址用逗号分隔
    # 示例: CORS_ORIGINS=http://localhost:8081,http://localhost:5173
    CORS_ORIGINS: str = "http://localhost:8081,http://localhost:5173"

    @property
    def cors_origins_list(self) -> List[str]:
        """将逗号分隔的 CORS_ORIGINS 字符串解析为列表"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    class Config:
        env_file = ".env"


settings = Settings()
