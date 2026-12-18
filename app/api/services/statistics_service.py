from datetime import date, datetime, time, timedelta

from sqlalchemy.orm import Session

from app.api.repositories import (maintenance_repository,
                                  reservation_repository,
                                  resource_repository)
from app.api.schemas.statistics_schemas import ResourceStats, WeekStats

HOURS_PER_WEEK = 5 * 12


def _overlap_hours(start: datetime, end: datetime, week_start: datetime,
                   week_end: datetime) -> float:
    start = max(start, week_start)
    end = min(end, week_end)
    return max((end - start).total_seconds() / 3600, 0)


def get_week_statistics(db: Session, week: date | None) -> WeekStats:
    week = week or date.today()
    monday = week - timedelta(days=week.weekday())
    week_start = datetime.combine(monday, time(0, 0))
    week_end = week_start + timedelta(days=7)

    reservations = reservation_repository.get_confirmed_in_interval(
        db, week_start, week_end)
    in_maintenance = len(maintenance_repository
                         .get_resource_ids_in_maintenance(db, datetime.now()))

    stats = []
    for resource in resource_repository.get_resources_by_name(db):
        hours = sum(_overlap_hours(r.start_time, r.end_time, week_start,
                                   week_end)
                    for r in reservations if r.resource_id == resource.id)
        stats.append(ResourceStats(
            resource_id=resource.id,
            resource_name=resource.name,
            reserved_hours=round(hours, 1),
            occupancy_percent=round(min(hours / HOURS_PER_WEEK * 100, 100)),
        ))
    stats.sort(key=lambda s: s.occupancy_percent, reverse=True)

    return WeekStats(week_start=monday,
                     active_reservations=len(reservations),
                     in_maintenance=in_maintenance,
                     resources=stats)
