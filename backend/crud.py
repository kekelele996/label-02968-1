from sqlalchemy.orm import Session
import models, schemas, auth
import logging

logger = logging.getLogger("nba_app.crud")

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(username=user.username, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    logger.info(f"Created user: {db_user.username}")
    return db_user

def get_players(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Player).offset(skip).limit(limit).all()

def get_player(db: Session, player_id: int):
    return db.query(models.Player).filter(models.Player.id == player_id).first()

def create_player(db: Session, player: schemas.PlayerCreate):
    db_player = models.Player(**player.model_dump())
    db.add(db_player)
    db.commit()
    db.refresh(db_player)
    logger.info(f"Created player: {db_player.name}")
    return db_player

def update_player(db: Session, player_id: int, player_data: schemas.PlayerUpdate):
    """更新球员信息 —— 仅更新请求中包含的字段，支持局部更新；显式传 null 可清空字段"""
    db_player = db.query(models.Player).filter(models.Player.id == player_id).first()
    if db_player:
        update_dict = player_data.model_dump(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(db_player, key, value)
        db.commit()
        db.refresh(db_player)
        logger.info(f"Updated player: {db_player.name} (ID: {player_id})")
    else:
        logger.warning(f"Failed to update player: ID {player_id} not found")
    return db_player

def delete_player(db: Session, player_id: int):
    db_player = db.query(models.Player).filter(models.Player.id == player_id).first()
    if db_player:
        db.delete(db_player)
        db.commit()
        logger.info(f"Deleted player: {db_player.name} (ID: {player_id})")
    else:
        logger.warning(f"Failed to delete player: ID {player_id} not found")
    return db_player

def get_teams(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Team).offset(skip).limit(limit).all()

def create_team(db: Session, team: schemas.TeamCreate):
    db_team = models.Team(**team.model_dump())
    db.add(db_team)
    db.commit()
    db.refresh(db_team)
    logger.info(f"Created team: {db_team.name}")
    return db_team

def update_team(db: Session, team_id: int, team_data: schemas.TeamUpdate):
    """更新球队信息 —— 仅更新请求中包含的字段，支持局部更新；显式传 null 可清空字段"""
    db_team = db.query(models.Team).filter(models.Team.id == team_id).first()
    if db_team:
        update_dict = team_data.model_dump(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(db_team, key, value)
        db.commit()
        db.refresh(db_team)
        logger.info(f"Updated team: {db_team.name} (ID: {team_id})")
    else:
        logger.warning(f"Failed to update team: ID {team_id} not found")
    return db_team

def delete_team(db: Session, team_id: int):
    db_team = db.query(models.Team).filter(models.Team.id == team_id).first()
    if db_team:
        db.delete(db_team)
        db.commit()
        logger.info(f"Deleted team: {db_team.name} (ID: {team_id})")
    else:
        logger.warning(f"Failed to delete team: ID {team_id} not found")
    return db_team
