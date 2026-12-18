from datetime import date, datetime, time, timedelta

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.repositories import (maintenance_repository,
                                  reservation_repository, team_repository)
from app.api.schemas.reservation_schemas import (CancelIn, QuoteOut,
                                                 RejectIn, ReservationIn,
                                                 SlotOut)
from app.api.services.booking_window_service import (booking_window_days,
                                                     last_bookable_date)
from app.api.services.notification_service import (email_team_after_commit,
                                                   notify_admins, notify_team)
from app.api.services.pricing_service import calculate_price
from app.api.services.resource_service import get_resource_or_404
from app.models import Reservation, Resource, User

ACTIVE_STATUSES = ("PENDING", "CONFIRMED")
DAY_START_HOUR = 8
DAY_END_HOUR = 20
SLOT_HOURS = 2
WORK_DAYS = 5


def describe(reservation: Reservation) -> str:
    start, end = reservation.start_time, reservation.end_time
    interval = f"{start:%d.%m.%Y %H:%M}-{end:%H:%M}"
    if start.date() != end.date():
        interval = f"{start:%d.%m.%Y %H:%M} - {end:%d.%m.%Y %H:%M}"
    return f"{reservation.resource_name}, {interval}"


def expire_past_pending(db: Session) -> None:
    reservation_repository.expire_past_pending(db, datetime.now())


def find_conflict(db: Session, resource_id: int, start_time: datetime,
                  end_time: datetime,
                  exclude_id: int | None = None) -> str | None:
    if maintenance_repository.get_overlapping_maintenance(
            db, resource_id, start_time, end_time):
        return "Resursa este in mentenanta in intervalul ales"
    if reservation_repository.get_overlapping_reservations(
            db, resource_id, start_time, end_time, ("CONFIRMED",),
            exclude_id=exclude_id):
        return "Intervalul este deja rezervat"
    return None


def _overlaps(start, end, items) -> bool:
    return any(item.start_time < end and item.end_time > start
               for item in items)


def get_availability(db: Session, resource_id: int, week: date,
                     user: User | None) -> list[SlotOut]:
    get_resource_or_404(db, resource_id)
    monday = week - timedelta(days=week.weekday())
    week_start = datetime.combine(monday, time(0, 0))
    week_end = week_start + timedelta(days=WORK_DAYS)
    reservations = reservation_repository.get_overlapping_reservations(
        db, resource_id, week_start, week_end, ACTIVE_STATUSES)
    maintenance = maintenance_repository.get_overlapping_maintenance(
        db, resource_id, week_start, week_end)
    team_id = user.team_id if user else None
    confirmed = [r for r in reservations if r.status == "CONFIRMED"]
    team_confirmed = [r for r in confirmed
                      if team_id is not None and r.team_id == team_id]
    team_requests = [r for r in reservations
                     if r.status == "PENDING" and team_id is not None
                     and r.team_id == team_id]
    now = datetime.now()
    last_day = (last_bookable_date(user.affiliation_date, now.date())
                if user else None)

    slots = []
    for day in range(WORK_DAYS):
        current_day = monday + timedelta(days=day)
        for hour in range(DAY_START_HOUR, DAY_END_HOUR, SLOT_HOURS):
            start = datetime.combine(current_day, time(hour, 0))
            end = start + timedelta(hours=SLOT_HOURS)
            if _overlaps(start, end, maintenance):
                status = "MAINTENANCE"
            elif _overlaps(start, end, team_confirmed):
                status = "TEAM"
            elif _overlaps(start, end, confirmed):
                status = "BOOKED"
            elif start < now:
                status = "PAST"
            elif _overlaps(start, end, team_requests):
                status = "REQUESTED"
            elif last_day is not None and start.date() > last_day:
                status = "TOO_FAR"
            else:
                status = "FREE"
            slots.append(SlotOut(start_time=start, end_time=end,
                                 status=status))
    return slots


def _check_request(db: Session, data: ReservationIn, user: User) -> Resource:
    team_id = data.team_id if data.team_id is not None else user.team_id
    if team_id is None or team_id != user.team_id:
        raise HTTPException(status_code=403,
                            detail="Poti rezerva doar pentru echipa ta")
    if data.start_time < datetime.now():
        raise HTTPException(status_code=400,
                            detail="Nu poti rezerva un interval din trecut")
    today = date.today()
    last_day = last_bookable_date(user.affiliation_date, today)
    if data.start_time.date() > last_day:
        days = booking_window_days(user.affiliation_date, today)
        raise HTTPException(
            status_code=400,
            detail=f"Echipa ta poate rezerva cu cel mult {days} zile inainte "
                   f"(pana pe {last_day:%d.%m.%Y})",
        )
    resource = get_resource_or_404(db, data.resource_id)
    conflict = find_conflict(db, resource.id, data.start_time, data.end_time)
    if conflict:
        raise HTTPException(status_code=409, detail=conflict)
    return resource


def quote(db: Session, data: ReservationIn, user: User) -> QuoteOut:
    resource = _check_request(db, data, user)
    price = calculate_price(resource.price_per_hour, data.start_time,
                            data.end_time, user.affiliation_date)
    return QuoteOut(price=price.price, discount=price.discount,
                    final_price=price.final_price)


def create_reservation(db: Session, data: ReservationIn,
                       user: User) -> Reservation:
    resource = _check_request(db, data, user)
    already_requested = reservation_repository.get_overlapping_reservations(
        db, resource.id, data.start_time, data.end_time, ("PENDING",))
    if any(r.team_id == user.team_id for r in already_requested):
        raise HTTPException(status_code=409,
                            detail="Echipa ta a cerut deja acest interval")

    price = calculate_price(resource.price_per_hour, data.start_time,
                            data.end_time, user.affiliation_date)
    reservation = reservation_repository.add_reservation(db, Reservation(
        resource_id=resource.id,
        team_id=user.team_id,
        user_id=user.id,
        start_time=data.start_time,
        end_time=data.end_time,
        price=price.price,
        discount=price.discount,
        final_price=price.final_price,
        purpose=data.purpose.strip() if data.purpose else None,
        status="PENDING",
    ))
    team = team_repository.get_team_by_id(db, user.team_id)
    notify_admins(db, f"Cerere noua de rezervare de la {team.name}: "
                      f"{describe(reservation)}", reservation.id)
    notify_team(db, team.id,
                f"{user.name} a trimis o cerere de rezervare: "
                f"{describe(reservation)}", reservation.id)
    db.commit()
    db.refresh(reservation)
    return reservation


def get_team_reservation(db: Session, reservation_id: int,
                         user: User) -> Reservation:
    reservation = reservation_repository.get_reservation_by_id(
        db, reservation_id)
    if reservation is None:
        raise HTTPException(status_code=404, detail="Rezervarea nu exista")
    if user.role != "ADMIN" and reservation.team_id != user.team_id:
        raise HTTPException(status_code=403,
                            detail="Rezervarea nu apartine echipei tale")
    return reservation


def _get_pending_request(db: Session, reservation_id: int) -> Reservation:
    expire_past_pending(db)
    reservation = reservation_repository.get_reservation_by_id(
        db, reservation_id)
    if reservation is None:
        raise HTTPException(status_code=404, detail="Rezervarea nu exista")
    if reservation.status == "EXPIRED":
        db.commit()
        raise HTTPException(status_code=410,
                            detail="Cererea a expirat, intervalul a inceput")
    if reservation.status != "PENDING":
        raise HTTPException(status_code=409,
                            detail="Cererea a primit deja un raspuns")
    return reservation


def approve(db: Session, reservation_id: int) -> Reservation:
    reservation = _get_pending_request(db, reservation_id)
    conflict = find_conflict(db, reservation.resource_id,
                             reservation.start_time, reservation.end_time,
                             exclude_id=reservation.id)
    if conflict:
        raise HTTPException(status_code=409, detail=conflict)

    reservation.status = "CONFIRMED"
    notify_team(db, reservation.team_id,
                f"Rezervare aprobata: {describe(reservation)}",
                reservation.id)
    email_team_after_commit(db, reservation.team_id, "Rezervare aprobata",
                            f"Rezervarea a fost aprobata: "
                            f"{describe(reservation)}")

    competing = reservation_repository.get_overlapping_reservations(
        db, reservation.resource_id, reservation.start_time,
        reservation.end_time, ("PENDING",), exclude_id=reservation.id)
    for other in competing:
        other.status = "REJECTED"
        notify_team(db, other.team_id,
                    f"Cerere respinsa: {describe(other)} "
                    "(intervalul a fost aprobat pentru alta echipa)",
                    other.id)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409,
                            detail="Intervalul este deja rezervat")
    db.refresh(reservation)
    return reservation


def reject(db: Session, reservation_id: int,
           data: RejectIn | None) -> Reservation:
    reservation = _get_pending_request(db, reservation_id)
    reservation.status = "REJECTED"
    message = f"Cerere respinsa: {describe(reservation)}"
    if data is not None and data.reason:
        message += f" (motiv: {data.reason.strip()})"
    notify_team(db, reservation.team_id, message, reservation.id)
    db.commit()
    db.refresh(reservation)
    return reservation


def get_reservations(db: Session, user: User, status: str | None,
                     resource_id: int | None, team_id: int | None,
                     date_from: date | None,
                     date_to: date | None) -> list[Reservation]:
    expire_past_pending(db)
    db.commit()
    if user.role != "ADMIN":
        if user.team_id is None:
            return []
        team_id = user.team_id
    start_after = (datetime.combine(date_from, time(0, 0))
                   if date_from is not None else None)
    start_before = (datetime.combine(date_to + timedelta(days=1), time(0, 0))
                    if date_to is not None else None)
    return reservation_repository.search_reservations(
        db, team_id=team_id, resource_id=resource_id,
        status=status.upper() if status else None,
        start_after=start_after, start_before=start_before)


def cancel(db: Session, reservation_id: int, data: CancelIn | None,
           user: User) -> Reservation:
    reservation = get_team_reservation(db, reservation_id, user)
    if reservation.status not in ACTIVE_STATUSES:
        raise HTTPException(status_code=409,
                            detail="Rezervarea nu mai poate fi anulata")
    if reservation.start_time <= datetime.now():
        raise HTTPException(
            status_code=409,
            detail="Rezervarea a inceput deja si nu mai poate fi anulata",
        )

    was_pending = reservation.status == "PENDING"
    by_admin = user.role == "ADMIN"
    reservation.status = "CANCELLED"

    if by_admin:
        prefix = ("Cerere anulata de administrator" if was_pending
                  else "Rezervare anulata de administrator")
    else:
        prefix = (f"{user.name} a retras cererea de rezervare" if was_pending
                  else f"{user.name} a anulat rezervarea")
    message = f"{prefix}: {describe(reservation)}"
    if data is not None and data.reason:
        message += f" (motiv: {data.reason.strip()})"
    notify_team(db, reservation.team_id, message, reservation.id)
    if not was_pending:
        email_team_after_commit(db, reservation.team_id, "Rezervare anulata",
                                message)
    if was_pending and not by_admin:
        notify_admins(db, message, reservation.id)
    db.commit()
    db.refresh(reservation)
    return reservation
