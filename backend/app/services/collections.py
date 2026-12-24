from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Collection, User

ADMIN_ROLES = ("admin", "superadmin")


def is_admin(user: User) -> bool:
    return user.role in ADMIN_ROLES


def get_owned_collection(db: Session, collection_id: int, user: User) -> Collection:
    """Возвращает коллекцию: владельцу или admin/superadmin. Иначе 404/403."""
    collection = db.get(Collection, collection_id)
    if collection is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found"
        )
    if collection.user_id != user.id and not is_admin(user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Not your collection"
        )
    return collection


def list_user_collections(
    db: Session, user: User, search: str | None = None
) -> list[Collection]:
    """
    Пользователь видит только свои коллекции.
    admin/superadmin видят все коллекции (для управления каталогом).
    """
    query = select(Collection)
    if not is_admin(user):
        query = query.where(Collection.user_id == user.id)
    if search:
        query = query.where(Collection.title.ilike(f"%{search}%"))
    return list(db.scalars(query.order_by(Collection.created_at.desc())))