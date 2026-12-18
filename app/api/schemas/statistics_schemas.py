from datetime import date

from pydantic import BaseModel


class ResourceStats(BaseModel):
    resource_id: int
    resource_name: str
    reserved_hours: float
    occupancy_percent: float


class WeekStats(BaseModel):
    week_start: date
    active_reservations: int
    in_maintenance: int
    resources: list[ResourceStats]
