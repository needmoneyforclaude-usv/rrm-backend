from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import Maintenance


def get_maintenance_by_id(db: Session, maintenance_id: int
                          ) -> Maintenance | None:
    return db.get(Maintenance, maintenance_id)


def get_resource_maintenance(db: Session, resource_id: int
                             ) -> list[Maintenance]:
    return list(db.scalars(select(Maintenance)
                           .where(Maintenance.resource_id == resource_id)
                           .order_by(Maintenance.start_time)))


def get_overlapping_maintenance(db: Session, resource_id: int,
                                start_time: datetime, end_time: datetime
                                ) -> list[Maintenance]:
    return list(db.scalars(select(Maintenance).where(
        Maintenance.resource_id == resource_id,
        Maintenance.start_time < end_time,
        Maintenance.end_time > start_time,
    ).order_by(Maintenance.start_time)))


def get_resource_ids_in_maintenance(db: Session, moment: datetime
                                    ) -> set[int]:
    return set(db.scalars(select(Maintenance.resource_id).where(
        Maintenance.start_time <= moment, Maintenance.end_time > moment)))


def add_maintenance(db: Session, maintenance: Maintenance) -> Maintenance:
    db.add(maintenance)
    db.flush()
    return maintenance


def delete_maintenance(db: Session, maintenance: Maintenance) -> None:
    db.delete(maintenance)


def delete_resource_maintenance(db: Session, resource_id: int) -> None:
    db.execute(delete(Maintenance).where(
        Maintenance.resource_id == resource_id))
