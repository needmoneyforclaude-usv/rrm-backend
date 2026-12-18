from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import (get_current_user, get_optional_user,
                                  require_roles)
from app.api.schemas.reservation_schemas import (CancelIn, QuoteOut,
                                                 RejectIn, ReservationIn,
                                                 ReservationOut, SlotOut)
from app.api.services import reservation_service
from app.core.db.database import get_db
from app.models import User

router = APIRouter(prefix="/api/reservations", tags=["Reservations"])


@router.get("/availability", response_model=list[SlotOut])
def get_availability(resource_id: int, week: date,
                     user: User | None = Depends(get_optional_user),
                     db: Session = Depends(get_db)):
    return reservation_service.get_availability(db, resource_id, week, user)


@router.post("/quote", response_model=QuoteOut)
def quote_reservation(data: ReservationIn,
                      user: User = Depends(require_roles("LEAD")),
                      db: Session = Depends(get_db)):
    return reservation_service.quote(db, data, user)


@router.post("", response_model=ReservationOut, status_code=201)
def create_reservation(data: ReservationIn,
                       user: User = Depends(require_roles("LEAD")),
                       db: Session = Depends(get_db)):
    return reservation_service.create_reservation(db, data, user)


@router.post("/{reservation_id}/approve", response_model=ReservationOut)
def approve_reservation(reservation_id: int,
                        _admin: User = Depends(require_roles("ADMIN")),
                        db: Session = Depends(get_db)):
    return reservation_service.approve(db, reservation_id)


@router.post("/{reservation_id}/reject", response_model=ReservationOut)
def reject_reservation(reservation_id: int,
                       data: RejectIn | None = None,
                       _admin: User = Depends(require_roles("ADMIN")),
                       db: Session = Depends(get_db)):
    return reservation_service.reject(db, reservation_id, data)


@router.get("", response_model=list[ReservationOut])
def get_team_reservations(status: str | None = None,
                          resource_id: int | None = None,
                          team_id: int | None = None,
                          date_from: date | None = None,
                          date_to: date | None = None,
                          user: User = Depends(get_current_user),
                          db: Session = Depends(get_db)):
    return reservation_service.get_reservations(
        db, user, status, resource_id, team_id, date_from, date_to)


@router.get("/{reservation_id}", response_model=ReservationOut)
def get_reservation(reservation_id: int,
                    user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    return reservation_service.get_team_reservation(db, reservation_id, user)


@router.post("/{reservation_id}/cancel", response_model=ReservationOut)
def cancel_reservation(reservation_id: int,
                       data: CancelIn | None = None,
                       user: User = Depends(require_roles("LEAD", "ADMIN")),
                       db: Session = Depends(get_db)):
    return reservation_service.cancel(db, reservation_id, data, user)
