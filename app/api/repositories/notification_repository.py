from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Notification


def get_user_notifications(db: Session, user_id: int,
                           only_unread: bool = False) -> list[Notification]:
    query = (select(Notification)
             .where(Notification.user_id == user_id)
             .order_by(Notification.created_at.desc(),
                       Notification.id.desc()))
    if only_unread:
        query = query.where(Notification.is_read.is_(False))
    return list(db.scalars(query))


def get_notification_by_id(db: Session, notification_id: int
                           ) -> Notification | None:
    return db.get(Notification, notification_id)


def add_notification(db: Session, notification: Notification
                     ) -> Notification:
    db.add(notification)
    return notification
