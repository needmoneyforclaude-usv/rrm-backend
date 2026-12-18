from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.api.repositories import (maintenance_repository,
                                  reservation_repository)
from app.api.schemas.maintenance_schemas import (MaintenanceCreated,
                                                 MaintenanceIn,
                                                 MaintenanceOut)
from app.api.services.notification_service import (email_team_after_commit,
                                                   notify_team)
from app.api.services.reservation_service import ACTIVE_STATUSES, describe
from app.api.services.resource_service import get_resource_or_404
from app.models import Maintenance, Reservation, User


def get_resource_maintenance(db: Session,
                             resource_id: int) -> list[Maintenance]:
    get_resource_or_404(db, resource_id)
    return maintenance_repository.get_resource_maintenance(db, resource_id)


def get_affected_reservations(db: Session, resource_id: int,
                              start_time: datetime,
                              end_time: datetime) -> list[Reservation]:
    get_resource_or_404(db, resource_id)
    if end_time <= start_time:
        raise HTTPException(
            status_code=400,
            detail="Ora de sfarsit trebuie sa fie dupa ora de start",
        )
    return reservation_repository.get_overlapping_reservations(
        db, resource_id, start_time, end_time, ACTIVE_STATUSES)


def create_maintenance(db: Session, resource_id: int, data: MaintenanceIn,
                       admin: User) -> MaintenanceCreated:
    get_resource_or_404(db, resource_id)
    maintenance = maintenance_repository.add_maintenance(db, Maintenance(
        resource_id=resource_id,
        start_time=data.start_time,
        end_time=data.end_time,
        reason=data.reason,
        admin_id=admin.id,
    ))

    affected = reservation_repository.get_overlapping_reservations(
        db, resource_id, data.start_time, data.end_time, ACTIVE_STATUSES)
    for reservation in affected:
        reservation.status = "CANCELLED"
        message = ("Rezervare anulata din cauza mentenantei: "
                   f"{describe(reservation)}")
        notify_team(db, reservation.team_id, message, reservation.id)
        email_team_after_commit(db, reservation.team_id,
                                "Rezervare anulata - mentenanta", message)
    db.commit()
    db.refresh(maintenance)
    return MaintenanceCreated(
        maintenance=MaintenanceOut.model_validate(maintenance),
        cancelled_reservations=len(affected),
    )


def delete_maintenance(db: Session, maintenance_id: int) -> None:
    maintenance = maintenance_repository.get_maintenance_by_id(
        db, maintenance_id)
    if maintenance is None:
        raise HTTPException(status_code=404,
                            detail="Perioada de mentenanta nu exista")
    maintenance_repository.delete_maintenance(db, maintenance)
    db.commit()
