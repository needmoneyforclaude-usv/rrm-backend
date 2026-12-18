from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.api.schemas.notification_schemas import NotificationOut
from app.api.services import notification_service
from app.core.db.database import get_db
from app.models import User

router = APIRouter(prefix="/api/notifications", tags=["Notifications"])


@router.get("", response_model=list[NotificationOut])
def get_my_notifications(unread: bool | None = None,
                         user: User = Depends(get_current_user),
                         db: Session = Depends(get_db)):
    return notification_service.get_my_notifications(db, user, unread)


@router.put("/{notification_id}/read", response_model=NotificationOut)
def mark_as_read(notification_id: int,
                 user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    return notification_service.mark_as_read(db, notification_id, user)
