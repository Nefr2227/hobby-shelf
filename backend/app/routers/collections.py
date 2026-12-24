from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Collection, User
from app.schemas.collection import CollectionCreate, CollectionOut, CollectionUpdate
from app.services.collections import get_owned_collection, list_user_collections

router = APIRouter(prefix="/collections", tags=["collections"])


def _to_out(collection: Collection) -> CollectionOut:
    out = CollectionOut.model_validate(collection)
    return out.model_copy(update={"items_count": len(collection.items)})


@router.get("", response_model=list[CollectionOut])
def get_collections(
    search: str | None = Query(default=None, description="Поиск по названию"),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return [_to_out(c) for c in list_user_collections(db, user, search)]


@router.post("", response_model=CollectionOut, status_code=status.HTTP_201_CREATED)
def create_collection(
    payload: CollectionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    collection = Collection(
        user_id=user.id,
        title=payload.title,
        description=payload.description,
        kind=payload.kind,
    )
    db.add(collection)
    db.commit()
    db.refresh(collection)
    return _to_out(collection)


@router.get("/{collection_id}", response_model=CollectionOut)
def get_collection(
    collection_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return _to_out(get_owned_collection(db, collection_id, user))


@router.patch("/{collection_id}", response_model=CollectionOut)
def update_collection(
    collection_id: int,
    payload: CollectionUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    collection = get_owned_collection(db, collection_id, user)
    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(collection, key, value)
    db.commit()
    db.refresh(collection)
    return _to_out(collection)


@router.delete("/{collection_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_collection(
    collection_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    collection = get_owned_collection(db, collection_id, user)
    db.delete(collection)
    db.commit()