from sqlalchemy.orm import Session

from app.api.repositories import team_repository
from app.models import Team


def get_teams(db: Session) -> list[Team]:
    return team_repository.get_all_teams(db)
