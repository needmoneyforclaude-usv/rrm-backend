from datetime import datetime

from pydantic import (BaseModel, ConfigDict, Field, field_validator,
                      model_validator)

from app.api.schemas.reservation_schemas import to_local_naive


class MaintenanceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    resource_id: int
    start_time: datetime
    end_time: datetime
    reason: str | None
    admin_id: int | None


class MaintenanceIn(BaseModel):
    start_time: datetime
    end_time: datetime
    reason: str | None = Field(default=None, max_length=255)

    @field_validator("start_time", "end_time")
    @classmethod
    def local_time(cls, value: datetime) -> datetime:
        return to_local_naive(value)

    @model_validator(mode="after")
    def check_interval(self):
        if self.end_time <= self.start_time:
            raise ValueError("Ora de sfarsit trebuie sa fie dupa ora de start")
        return self


class MaintenanceCreated(BaseModel):
    maintenance: MaintenanceOut
    cancelled_reservations: int
