from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.api.schemas.resource_schemas import (CategoryOut, ImageUpload,
                                              ResourceIn, ResourceOut)
from app.api.services import resource_service
from app.core.db.database import get_db

router = APIRouter(prefix="/api", tags=["Resources"])


@router.get("/categories", response_model=list[CategoryOut])
def get_categories(db: Session = Depends(get_db)):
    return resource_service.get_categories(db)


@router.get("/resources", response_model=list[ResourceOut])
def get_resources(category_id: int | None = None,
                  db: Session = Depends(get_db)):
    return resource_service.get_resources(db, category_id)


@router.get("/resources/{resource_id}", response_model=ResourceOut)
def get_resource(resource_id: int, db: Session = Depends(get_db)):
    return resource_service.get_resource_or_404(db, resource_id)


@router.post("/resources", response_model=ResourceOut, status_code=201)
def create_resource(data: ResourceIn,
                    _admin=Depends(require_roles("ADMIN")),
                    db: Session = Depends(get_db)):
    return resource_service.create_resource(db, data)


@router.put("/resources/{resource_id}", response_model=ResourceOut)
def update_resource(resource_id: int, data: ResourceIn,
                    _admin=Depends(require_roles("ADMIN")),
                    db: Session = Depends(get_db)):
    return resource_service.update_resource(db, resource_id, data)


@router.delete("/resources/{resource_id}", status_code=204)
def delete_resource(resource_id: int,
                    _admin=Depends(require_roles("ADMIN")),
                    db: Session = Depends(get_db)):
    resource_service.delete_resource(db, resource_id)


@router.post("/resources/{resource_id}/image", response_model=ResourceOut)
def upload_resource_image(resource_id: int, data: ImageUpload,
                          _admin=Depends(require_roles("ADMIN")),
                          db: Session = Depends(get_db)):
    return resource_service.upload_image(db, resource_id, data)
