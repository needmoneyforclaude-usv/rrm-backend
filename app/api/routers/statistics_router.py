from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.api.schemas.statistics_schemas import WeekStats
from app.api.services import statistics_service
from app.core.db.database import get_db

router = APIRouter(prefix="/api/statistics", tags=["Statistics"])


@router.get("", response_model=WeekStats)
def get_week_statistics(week: date | None = None,
                        _admin=Depends(require_roles("ADMIN")),
                        db: Session = Depends(get_db)):
    return statistics_service.get_week_statistics(db, week)
