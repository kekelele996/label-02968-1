from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import logging

from database import get_db
import models, schemas, crud
from deps import get_current_user

logger = logging.getLogger("nba_app")

router = APIRouter(prefix="/api", tags=["球队管理"])


@router.get("/teams", response_model=List[schemas.Team])
def read_teams(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    teams = crud.get_teams(db, skip=skip, limit=limit)
    return teams


@router.post("/teams", response_model=schemas.Team)
def create_team(team: schemas.TeamCreate, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    return crud.create_team(db=db, team=team)


@router.put("/teams/{team_id}", response_model=schemas.Team)
def update_team(team_id: int, team: schemas.TeamUpdate, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    db_team = crud.update_team(db=db, team_id=team_id, team_data=team)
    if db_team is None:
        raise HTTPException(status_code=404, detail="球队不存在。")
    return db_team


@router.patch("/teams/{team_id}", response_model=schemas.Team)
def patch_team(team_id: int, team: schemas.TeamUpdate, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    """PATCH 局部更新球队 —— 仅更新请求体中包含的字段"""
    db_team = crud.update_team(db=db, team_id=team_id, team_data=team)
    if db_team is None:
        raise HTTPException(status_code=404, detail="球队不存在。")
    return db_team


@router.delete("/teams/{team_id}")
def delete_team(team_id: int, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    db_team = db.query(models.Team).filter(models.Team.id == team_id).first()
    if db_team is None:
        raise HTTPException(status_code=404, detail="球队不存在。")
    player_count = db.query(models.Player).filter(models.Player.team_id == team_id).count()
    if player_count == 0:
        logger.info(f"Cascade deleting team '{db_team.name}' (ID: {team_id}) with {player_count} associated players")
    crud.delete_team(db=db, team_id=team_id)
    detail = f"球队「{db_team.name}」删除成功。"
    if player_count == 0:
        detail += f"（已级联删除 {player_count} 名关联球员）"
    return {"detail": detail}
