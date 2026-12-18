from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import Reservation


def get_reservation_by_id(db: Session, reservation_id: int
                          ) -> Reservation | None:
    return db.get(Reservation, reservation_id)


def get_overlapping_reservations(db: Session, resource_id: int,
                                 start_time: datetime, end_time: datetime,
                                 statuses: tuple[str, ...],
                                 exclude_id: int | None = None
                                 ) -> list[Reservation]:
    query = select(Reservation).where(
        Reservation.resource_id == resource_id,
        Reservation.status.in_(statuses),
        Reservation.start_time < end_time,
        Reservation.end_time > start_time,
    )
    if exclude_id is not None:
        query = query.where(Reservation.id != exclude_id)
    return list(db.scalars(query.order_by(Reservation.start_time)))


def get_confirmed_in_interval(db: Session, start_time: datetime,
                              end_time: datetime) -> list[Reservation]:
    return list(db.scalars(select(Reservation).where(
        Reservation.status == "CONFIRMED",
        Reservation.start_time < end_time,
        Reservation.end_time > start_time,
    )))


def search_reservations(db: Session, team_id: int | None = None,
                        resource_id: int | None = None,
                        status: str | None = None,
                        start_after: datetime | None = None,
                        start_before: datetime | None = None
                        ) -> list[Reservation]:
    query = select(Reservation).order_by(Reservation.start_time.desc())
    if team_id is not None:
        query = query.where(Reservation.team_id == team_id)
    if resource_id is not None:
        query = query.where(Reservation.resource_id == resource_id)
    if status is not None:
        query = query.where(Reservation.status == status)
    if start_after is not None:
        query = query.where(Reservation.end_time > start_after)
    if start_before is not None:
        query = query.where(Reservation.start_time < start_before)
    return list(db.scalars(query))


def resource_has_reservations(db: Session, resource_id: int) -> bool:
    return db.scalar(select(Reservation.id)
                     .where(Reservation.resource_id == resource_id)
                     .limit(1)) is not None


def expire_past_pending(db: Session, now: datetime) -> None:
    db.execute(update(Reservation)
               .where(Reservation.status == "PENDING",
                      Reservation.start_time <= now)
               .values(status="EXPIRED"))
    db.flush()


def add_reservation(db: Session, reservation: Reservation) -> Reservation:
    db.add(reservation)
    db.flush()
    return reservation
