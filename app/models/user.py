from datetime import date

from sqlalchemy import Boolean, Date, ForeignKey, String, true
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(100), unique=True)
    password: Mapped[str] = mapped_column(String(255))
    name: Mapped[str] = mapped_column(String(100))
    role: Mapped[str] = mapped_column(String(20))
    affiliation_date: Mapped[date] = mapped_column(Date)
    team_id: Mapped[int | None] = mapped_column(ForeignKey("teams.id"))
    email_notifications: Mapped[bool] = mapped_column(
        Boolean, default=True, server_default=true()
    )
