from fastapi import HTTPException
from sqlalchemy import event
from sqlalchemy.orm import Session

from app.api.repositories import notification_repository, user_repository
from app.api.services.email_service import send_in_background
from app.models import Notification, User

MAX_MESSAGE_LENGTH = 255


def notify_user(db: Session, user_id: int, message: str,
                reservation_id: int | None = None) -> Notification:
    notification = Notification(user_id=user_id,
                                reservation_id=reservation_id,
                                message=message[:MAX_MESSAGE_LENGTH],
                                is_read=False)
    return notification_repository.add_notification(db, notification)


def notify_team(db: Session, team_id: int, message: str,
                reservation_id: int | None = None) -> int:
    member_ids = user_repository.get_member_ids(db, team_id)
    for member_id in member_ids:
        notify_user(db, member_id, message, reservation_id)
    return len(member_ids)


def notify_admins(db: Session, message: str,
                  reservation_id: int | None = None) -> int:
    admin_ids = user_repository.get_admin_ids(db)
    for admin_id in admin_ids:
        notify_user(db, admin_id, message, reservation_id)
    return len(admin_ids)


def email_team_after_commit(db: Session, team_id: int, subject: str,
                            body: str) -> None:
    member_ids = user_repository.get_member_ids(db, team_id)
    recipients = user_repository.get_emails_for_notifications(db, member_ids)
    if not recipients:
        return

    def send(_session):
        send_in_background(recipients, subject, body)

    event.listen(db, "after_commit", send, once=True)


def get_my_notifications(db: Session, user: User,
                         unread: bool | None) -> list[Notification]:
    return notification_repository.get_user_notifications(
        db, user.id, only_unread=bool(unread))


def mark_as_read(db: Session, notification_id: int,
                 user: User) -> Notification:
    notification = notification_repository.get_notification_by_id(
        db, notification_id)
    if notification is None or notification.user_id != user.id:
        raise HTTPException(status_code=404, detail="Notificarea nu exista")
    notification.is_read = True
    db.commit()
    db.refresh(notification)
    return notification
