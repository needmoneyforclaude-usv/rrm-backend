from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Category, Resource


def get_categories(db: Session) -> list[Category]:
    return list(db.scalars(select(Category).order_by(Category.id)))


def get_category_by_id(db: Session, category_id: int) -> Category | None:
    return db.get(Category, category_id)


def get_resources(db: Session, category_id: int | None = None
                  ) -> list[Resource]:
    query = select(Resource).order_by(Resource.id)
    if category_id is not None:
        query = query.where(Resource.category_id == category_id)
    return list(db.scalars(query))


def get_resources_by_name(db: Session) -> list[Resource]:
    return list(db.scalars(select(Resource).order_by(Resource.name)))


def get_resource_by_id(db: Session, resource_id: int) -> Resource | None:
    return db.get(Resource, resource_id)


def add_resource(db: Session, resource: Resource) -> Resource:
    db.add(resource)
    db.flush()
    return resource


def delete_resource(db: Session, resource: Resource) -> None:
    db.delete(resource)
