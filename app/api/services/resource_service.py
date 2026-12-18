import base64
import binascii
import time
from datetime import datetime
from pathlib import Path

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.api.repositories import (maintenance_repository,
                                  reservation_repository,
                                  resource_repository)
from app.api.schemas.resource_schemas import (ImageUpload, ResourceIn,
                                              ResourceOut)
from app.models import Category, Resource

IMAGES_DIR = Path(__file__).resolve().parents[3] / "static" / "images"
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_IMAGE_BYTES = 5 * 1024 * 1024


def get_resource_or_404(db: Session, resource_id: int) -> Resource:
    resource = resource_repository.get_resource_by_id(db, resource_id)
    if resource is None:
        raise HTTPException(status_code=404, detail="Resursa nu exista")
    return resource


def _check_category(db: Session, category_id: int | None) -> None:
    if (category_id is not None and resource_repository
            .get_category_by_id(db, category_id) is None):
        raise HTTPException(status_code=400, detail="Categoria nu exista")


def get_categories(db: Session) -> list[Category]:
    return resource_repository.get_categories(db)


def get_resources(db: Session, category_id: int | None) -> list[ResourceOut]:
    resources = resource_repository.get_resources(db, category_id)
    in_maintenance = maintenance_repository.get_resource_ids_in_maintenance(
        db, datetime.now())
    return [ResourceOut.model_validate(r).model_copy(
        update={"in_maintenance": r.id in in_maintenance}) for r in resources]


def create_resource(db: Session, data: ResourceIn) -> Resource:
    _check_category(db, data.category_id)
    resource = resource_repository.add_resource(db,
                                                Resource(**data.model_dump()))
    db.commit()
    db.refresh(resource)
    return resource


def update_resource(db: Session, resource_id: int,
                    data: ResourceIn) -> Resource:
    resource = get_resource_or_404(db, resource_id)
    _check_category(db, data.category_id)
    for key, value in data.model_dump().items():
        setattr(resource, key, value)
    db.commit()
    db.refresh(resource)
    return resource


def delete_resource(db: Session, resource_id: int) -> None:
    resource = get_resource_or_404(db, resource_id)
    if reservation_repository.resource_has_reservations(db, resource_id):
        raise HTTPException(
            status_code=409,
            detail="Resursa are rezervari si nu poate fi stearsa",
        )
    maintenance_repository.delete_resource_maintenance(db, resource_id)
    resource_repository.delete_resource(db, resource)
    db.commit()


def upload_image(db: Session, resource_id: int,
                 data: ImageUpload) -> Resource:
    resource = get_resource_or_404(db, resource_id)
    extension = Path(data.filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400,
                            detail="Imaginea trebuie sa fie jpg, png sau webp")
    try:
        content = base64.b64decode(data.content_base64, validate=True)
    except (binascii.Error, ValueError):
        raise HTTPException(status_code=400, detail="Imagine invalida")
    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=400,
                            detail="Imaginea poate avea maxim 5 MB")

    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    name = f"resource-{resource.id}-{int(time.time())}{extension}"
    (IMAGES_DIR / name).write_bytes(content)
    resource.image_url = f"/static/images/{name}"
    db.commit()
    db.refresh(resource)
    return resource
