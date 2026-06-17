from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import logging

from database import get_db
import models, schemas, crud
from deps import get_current_user

logger = logging.getLogger("nba_app")

router = APIRouter(prefix="/api", tags=["球员管理"])


# --- Helper: team_id 校验 ---
def _validate_team_id(db: Session, team_id: Optional[int]):
    """校验 team_id 对应的球队是否存在"""
    if team_id is not None:
        team = db.query(models.Team).filter(models.Team.id == team_id).first()
        if not team:
            raise HTTPException(
                status_code=400,
                detail=f"所属球队不存在（team_id={team_id}），请先创建球队或选择已有球队。"
            )


@router.get("/players", response_model=List[schemas.Player])
def read_players(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    players = crud.get_players(db, skip=skip, limit=limit)
    return players


@router.post("/players", response_model=schemas.Player)
def create_player(player: schemas.PlayerCreate, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    _validate_team_id(db, player.team_id)
    return crud.create_player(db=db, player=player)


@router.put("/players/{player_id}", response_model=schemas.Player)
def update_player(player_id: int, player: schemas.PlayerUpdate, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    _validate_team_id(db, player.team_id)
    db_player = crud.update_player(db=db, player_id=player_id, player_data=player)
    if db_player is None:
        raise HTTPException(status_code=404, detail="球员不存在。")
    return db_player


@router.patch("/players/{player_id}", response_model=schemas.Player)
def patch_player(player_id: int, player: schemas.PlayerUpdate, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    """PATCH 局部更新球员 —— 仅更新请求体中包含的字段"""
    _validate_team_id(db, player.team_id)
    db_player = crud.update_player(db=db, player_id=player_id, player_data=player)
    if db_player is None:
        raise HTTPException(status_code=404, detail="球员不存在。")
    return db_player


@router.delete("/players/{player_id}")
def delete_player(player_id: int, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    db_player = crud.delete_player(db=db, player_id=player_id)
    if db_player is None:
        raise HTTPException(status_code=404, detail="球员不存在。")
    return {"detail": "球员删除成功。"}
