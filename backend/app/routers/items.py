from typing import Literal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Item, User
from app.schemas.item import ItemCreate, ItemOut, ItemUpdate
from app.services.collections import get_owned_collection

router = APIRouter(tags=["items"])


@router.get("/collections/{collection_id}/items", response_model=list[ItemOut])
def list_items(
    collection_id: int,
    search: str | None = Query(default=None, description="Поиск по названию/жанру"),
    status_: str | None = Query(default=None, alias="status"),
    genre: str | None = Query(default=None),
    sort: Literal["new", "title", "rating"] = Query(default="new"),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    get_owned_collection(db, collection_id, user)  # проверка владельца -> 403/404

    query = select(Item).where(Item.collection_id == collection_id)

    if search:
        pattern = f"%{search}%"
        query = query.where(or_(Item.title.ilike(pattern), Item.genre.ilike(pattern)))
    if status_:
        query = query.where(Item.status == status_)
    if genre:
        query = query.where(Item.genre.ilike(f"%{genre}%"))

    if sort == "title":
        query = query.order_by(Item.title.asc())
    elif sort == "rating":
        query = query.order_by(Item.rating.desc().nullslast())
    else:
        query = query.order_by(Item.created_at.desc())

    return list(db.scalars(query))


@router.post("/collections/{collection_id}/items", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
def create_item(
    collection_id: int,
    payload: ItemCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    get_owned_collection(db, collection_id, user)
    item = Item(collection_id=collection_id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def _get_owned_item(db: Session, item_id: int, user: User) -> Item:
    item = db.get(Item, item_id)
    if item is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    get_owned_collection(db, item.collection_id, user)  # 403, если чужая коллекция
    return item


@router.get("/items/{item_id}", response_model=ItemOut)
def get_item(item_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _get_owned_item(db, item_id, user)


@router.patch("/items/{item_id}", response_model=ItemOut)
def update_item(
    item_id: int,
    payload: ItemUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    item = _get_owned_item(db, item_id, user)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = _get_owned_item(db, item_id, user)
    db.delete(item)
    db.commit()