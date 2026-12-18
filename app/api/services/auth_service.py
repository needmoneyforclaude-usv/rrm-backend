from datetime import date

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.api.repositories import team_repository, user_repository
from app.api.schemas.auth_schemas import (LoginRequest, LoginResponse,
                                          RegisterRequest)
from app.api.schemas.user_schemas import UserOut
from app.core.security import (create_access_token, hash_password,
                               verify_password)
from app.models import User


def register(db: Session, data: RegisterRequest) -> User:
    if user_repository.get_user_by_email(db, data.email) is not None:
        raise HTTPException(status_code=409,
                            detail="Exista deja un cont cu acest email")
    if (data.team_id is not None
            and team_repository.get_team_by_id(db, data.team_id) is None):
        raise HTTPException(status_code=400, detail="Echipa nu exista")

    new_team = None
    if data.new_team_name is not None:
        if team_repository.get_team_by_name(db, data.new_team_name):
            raise HTTPException(status_code=409,
                                detail="Exista deja o echipa cu acest nume")
        new_team = team_repository.add_team(db, data.new_team_name)

    user = user_repository.add_user(db, User(
        email=data.email,
        password=hash_password(data.password),
        name=data.name.strip(),
        role="LEAD" if new_team else "MEMBER",
        affiliation_date=date.today(),
        team_id=new_team.id if new_team else data.team_id,
    ))
    if new_team:
        new_team.lead_id = user.id
    db.commit()
    db.refresh(user)
    return user


def login(db: Session, data: LoginRequest) -> LoginResponse:
    user = user_repository.get_user_by_email(db, data.email.strip().lower())
    if user is None or not verify_password(data.password, user.password):
        raise HTTPException(status_code=401,
                            detail="Email sau parola gresita")
    return LoginResponse(token=create_access_token(user.id, user.role),
                         user=UserOut.model_validate(user))
