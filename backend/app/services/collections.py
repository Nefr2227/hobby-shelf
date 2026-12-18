from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Collection, User


def get_owned_collection(db: Session, collection_id: int, user: User) -> Collection:
    """Возвращает коллекцию, если она принадлежит пользователю. Иначе 404/403."""
    collection = db.get(Collection, collection_id)
    if collection is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found")
    if collection.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your collection")
    return collection


def list_user_collections(db: Session, user: User) -> list[Collection]:
    return list(
        db.scalars(
            select(Collection).where(Collection.user_id == user.id).order_by(Collection.created_at.desc())
        )
    )