from pydantic import BaseModel, Field, field_validator, model_validator

from app.api.schemas.user_schemas import UserOut


class RegisterRequest(BaseModel):
    email: str = Field(max_length=100)
    password: str = Field(min_length=6, max_length=100)
    name: str = Field(min_length=1, max_length=100)
    team_id: int | None = None
    new_team_name: str | None = Field(default=None, max_length=100)

    @field_validator("email")
    @classmethod
    def email_usv(cls, value: str) -> str:
        value = value.strip().lower()
        local_part, _, domain = value.partition("@")
        if not local_part or not (domain == "usv.ro"
                                  or domain.endswith(".usv.ro")):
            raise ValueError("Foloseste emailul institutional (@usv.ro sau "
                             "@student.usv.ro)")
        return value

    @field_validator("new_team_name")
    @classmethod
    def clean_team_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = " ".join(value.split())
        return value or None

    @model_validator(mode="after")
    def one_team_choice(self):
        if self.team_id is not None and self.new_team_name is not None:
            raise ValueError("Alege o echipa existenta sau creeaza una noua, "
                             "nu amandoua")
        return self


class LoginRequest(BaseModel):
    email: str
    password: str


class LoginResponse(BaseModel):
    token: str
    user: UserOut
