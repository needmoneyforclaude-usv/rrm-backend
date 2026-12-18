from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.api.schemas.user_schemas import (AdminUserOut, PreferencesUpdate,
                                          UserOut, UserUpdate)
from app.api.services import user_service
from app.core.db.database import get_db
from app.models import User

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/me", response_model=UserOut)
def get_me(user: User = Depends(get_current_user)):
    return user


@router.put("/me/preferences", response_model=UserOut)
def update_my_preferences(data: PreferencesUpdate,
                          user: User = Depends(get_current_user),
                          db: Session = Depends(get_db)):
    return user_service.update_preferences(db, user, data)


@router.get("", response_model=list[AdminUserOut])
def get_users(_admin: User = Depends(require_roles("ADMIN")),
              db: Session = Depends(get_db)):
    return user_service.get_users(db)


@router.put("/{user_id}", response_model=AdminUserOut)
def update_user(user_id: int, data: UserUpdate,
                admin: User = Depends(require_roles("ADMIN")),
                db: Session = Depends(get_db)):
    return user_service.update_user(db, user_id, data, admin)
