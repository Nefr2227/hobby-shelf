from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

Kind = Literal["movies", "games"]


class CollectionCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str | None = None
    kind: Kind = "movies"


class CollectionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = None
    kind: Kind | None = None


class CollectionOut(BaseModel):
    id: int
    user_id: int
    title: str
    description: str | None
    kind: str
    created_at: datetime
    items_count: int = 0

    model_config = {"from_attributes": True}