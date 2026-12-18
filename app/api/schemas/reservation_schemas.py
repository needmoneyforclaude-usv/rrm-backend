from datetime import datetime

from pydantic import (BaseModel, ConfigDict, Field, field_validator,
                      model_validator)


def to_local_naive(value: datetime) -> datetime:
    if value.tzinfo is not None:
        value = value.astimezone().replace(tzinfo=None)
    return value


class SlotOut(BaseModel):
    start_time: datetime
    end_time: datetime
    status: str


class ReservationIn(BaseModel):
    resource_id: int
    team_id: int | None = None
    start_time: datetime
    end_time: datetime
    purpose: str | None = Field(default=None, max_length=255)

    @field_validator("start_time", "end_time")
    @classmethod
    def local_time(cls, value: datetime) -> datetime:
        return to_local_naive(value)

    @model_validator(mode="after")
    def check_interval(self):
        if self.end_time <= self.start_time:
            raise ValueError("Ora de sfarsit trebuie sa fie dupa ora de start")
        return self


class ReservationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    resource_id: int
    resource_name: str | None = None
    team_id: int
    team_name: str | None = None
    user_id: int
    user_name: str | None = None
    user_email: str | None = None
    start_time: datetime
    end_time: datetime
    price: float | None
    discount: float
    final_price: float | None
    status: str
    purpose: str | None = None
    created_at: datetime | None = None


class QuoteOut(BaseModel):
    price: float
    discount: float
    final_price: float


class RejectIn(BaseModel):
    reason: str | None = Field(default=None, max_length=200)


class CancelIn(BaseModel):
    reason: str | None = Field(default=None, max_length=200)
