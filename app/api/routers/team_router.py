from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.schemas.team_schemas import TeamOut
from app.api.services import team_service
from app.core.db.database import get_db

router = APIRouter(prefix="/api/teams", tags=["Teams"])


@router.get("", response_model=list[TeamOut])
def get_teams(db: Session = Depends(get_db)):
    return team_service.get_teams(db)
