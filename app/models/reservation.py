from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db.database import Base
from app.models.resource import Resource
from app.models.team import Team
from app.models.user import User


class Reservation(Base):
    __tablename__ = "reservations"

    id: Mapped[int] = mapped_column(primary_key=True)
    resource_id: Mapped[int] = mapped_column(ForeignKey("resources.id"))
    team_id: Mapped[int] = mapped_column(ForeignKey("teams.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    start_time: Mapped[datetime] = mapped_column(DateTime)
    end_time: Mapped[datetime] = mapped_column(DateTime)
    price: Mapped[float | None] = mapped_column(Numeric(10, 2))
    discount: Mapped[float] = mapped_column(Numeric(5, 2), default=0)
    final_price: Mapped[float | None] = mapped_column(Numeric(10, 2))
    status: Mapped[str] = mapped_column(String(20), default="PENDING")
    purpose: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    resource: Mapped[Resource] = relationship()
    user: Mapped[User] = relationship()
    team: Mapped[Team] = relationship()

    @property
    def resource_name(self) -> str | None:
        return self.resource.name if self.resource else None

    @property
    def user_name(self) -> str | None:
        return self.user.name if self.user else None

    @property
    def user_email(self) -> str | None:
        return self.user.email if self.user else None

    @property
    def team_name(self) -> str | None:
        return self.team.name if self.team else None
