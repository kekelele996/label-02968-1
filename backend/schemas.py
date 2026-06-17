import re
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Literal

# 球员位置枚举 —— 与前端保持一致
VALID_POSITIONS = Literal["PG", "SG", "SF", "PF", "C"]

# --- User Schemas ---
class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        """密码复杂度校验：最少8位，需包含大小写字母、数字和特殊字符"""
        if len(v) < 8:
            raise ValueError("密码长度不能少于 8 位")
        if not re.search(r"[A-Z]", v):
            raise ValueError("密码必须包含至少一个大写字母")
        if not re.search(r"[a-z]", v):
            raise ValueError("密码必须包含至少一个小写字母")
        if not re.search(r"\d", v):
            raise ValueError("密码必须包含至少一个数字")
        if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>/?]", v):
            raise ValueError("密码必须包含至少一个特殊字符（如 !@#$%^&*）")
        return v

class User(UserBase):
    id: int
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# --- Team Schemas ---
class TeamBase(BaseModel):
    name: str = Field(..., min_length=1)
    city: str = Field(..., min_length=1)
    championships: int = Field(default=0, ge=0)

class TeamCreate(TeamBase):
    pass

class TeamUpdate(BaseModel):
    """球队更新模型 —— 所有字段可选，支持局部更新"""
    name: Optional[str] = Field(default=None, min_length=1)
    city: Optional[str] = Field(default=None, min_length=1)
    championships: Optional[int] = Field(default=None, ge=0)

class Team(TeamBase):
    id: int
    class Config:
        from_attributes = True

# --- Player Schemas ---
class PlayerBase(BaseModel):
    name: str = Field(..., min_length=1)
    position: VALID_POSITIONS = Field(..., description="球员位置：PG/SG/SF/PF/C")
    points_per_game: float = Field(default=0.0, ge=0)
    rebounds_per_game: float = Field(default=0.0, ge=0)
    assists_per_game: float = Field(default=0.0, ge=0)
    team_id: Optional[int] = None

class PlayerCreate(PlayerBase):
    pass

class PlayerUpdate(BaseModel):
    """球员更新模型 —— 所有字段可选，支持局部更新"""
    name: Optional[str] = Field(default=None, min_length=1)
    position: Optional[VALID_POSITIONS] = Field(default=None, description="球员位置：PG/SG/SF/PF/C")
    points_per_game: Optional[float] = Field(default=None, ge=0)
    rebounds_per_game: Optional[float] = Field(default=None, ge=0)
    assists_per_game: Optional[float] = Field(default=None, ge=0)
    team_id: Optional[int] = None

class Player(PlayerBase):
    id: int
    team: Optional[Team] = None
    class Config:
        from_attributes = True
