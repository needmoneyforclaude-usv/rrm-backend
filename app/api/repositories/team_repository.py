from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Team


def get_team_by_id(db: Session, team_id: int) -> Team | None:
    return db.get(Team, team_id)


def get_team_by_name(db: Session, name: str) -> Team | None:
    return db.scalar(select(Team).where(func.lower(Team.name)
                                        == name.lower()))


def get_all_teams(db: Session) -> list[Team]:
    return list(db.scalars(select(Team).order_by(Team.name)))


def get_teams_led_by(db: Session, user_id: int) -> list[Team]:
    return list(db.scalars(select(Team).where(Team.lead_id == user_id)))


def add_team(db: Session, name: str) -> Team:
    team = Team(name=name)
    db.add(team)
    db.flush()
    return team
