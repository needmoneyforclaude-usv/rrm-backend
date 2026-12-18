from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email))


def get_all_users(db: Session) -> list[User]:
    return list(db.scalars(select(User).order_by(User.name)))


def get_member_ids(db: Session, team_id: int) -> list[int]:
    return list(db.scalars(select(User.id).where(User.team_id == team_id)))


def get_admin_ids(db: Session) -> list[int]:
    return list(db.scalars(select(User.id).where(User.role == "ADMIN")))


def get_emails_for_notifications(db: Session, user_ids: list[int]
                                 ) -> list[str]:
    if not user_ids:
        return []
    return list(db.scalars(
        select(User.email).where(User.id.in_(user_ids),
                                 User.email_notifications.is_(True))
        .order_by(User.email)
    ))


def add_user(db: Session, user: User) -> User:
    db.add(user)
    db.flush()
    return user
