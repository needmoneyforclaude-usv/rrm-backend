from datetime import date

from pydantic import BaseModel, ConfigDict, field_validator

ROLES = ("MEMBER", "LEAD", "ADMIN")


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    name: str
    role: str
    affiliation_date: date
    team_id: int | None
    email_notifications: bool = True


class AdminUserOut(UserOut):
    team_name: str | None = None


class PreferencesUpdate(BaseModel):
    email_notifications: bool


class UserUpdate(BaseModel):
    role: str | None = None
    team_id: int | None = None
    affiliation_date: date | None = None

    @field_validator("role")
    @classmethod
    def valid_role(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.upper()
        if value not in ROLES:
            raise ValueError("Rolul trebuie sa fie MEMBER, LEAD sau ADMIN")
        return value

    @field_validator("affiliation_date")
    @classmethod
    def not_in_future(cls, value: date | None) -> date | None:
        if value is not None and value > date.today():
            raise ValueError("Data afilierii nu poate fi in viitor")
        return value
