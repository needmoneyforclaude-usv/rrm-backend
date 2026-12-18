from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.schemas.auth_schemas import (LoginRequest, LoginResponse,
                                          RegisterRequest)
from app.api.schemas.user_schemas import UserOut
from app.api.services import auth_service
from app.core.db.database import get_db

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    return auth_service.register(db, data)


@router.post("/login", response_model=LoginResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    return auth_service.login(db, data)
