from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.api.schemas.maintenance_schemas import (MaintenanceCreated,
                                                 MaintenanceIn,
                                                 MaintenanceOut)
from app.api.schemas.reservation_schemas import ReservationOut
from app.api.services import maintenance_service
from app.core.db.database import get_db
from app.models import User

router = APIRouter(prefix="/api/resources", tags=["Maintenance"])
periods_router = APIRouter(prefix="/api/maintenance", tags=["Maintenance"])


@router.get("/{resource_id}/maintenance",
            response_model=list[MaintenanceOut])
def get_resource_maintenance(resource_id: int,
                             db: Session = Depends(get_db)):
    return maintenance_service.get_resource_maintenance(db, resource_id)


@router.get("/{resource_id}/maintenance/affected-reservations",
            response_model=list[ReservationOut])
def get_affected_reservations(resource_id: int, start_time: datetime,
                              end_time: datetime,
                              _admin=Depends(require_roles("ADMIN")),
                              db: Session = Depends(get_db)):
    return maintenance_service.get_affected_reservations(
        db, resource_id, start_time, end_time)


@router.post("/{resource_id}/maintenance",
             response_model=MaintenanceCreated, status_code=201)
def create_maintenance(resource_id: int, data: MaintenanceIn,
                       admin: User = Depends(require_roles("ADMIN")),
                       db: Session = Depends(get_db)):
    return maintenance_service.create_maintenance(db, resource_id, data,
                                                  admin)


@periods_router.delete("/{maintenance_id}", status_code=204)
def delete_maintenance(maintenance_id: int,
                       _admin=Depends(require_roles("ADMIN")),
                       db: Session = Depends(get_db)):
    maintenance_service.delete_maintenance(db, maintenance_id)
