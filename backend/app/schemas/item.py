from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

Status = Literal["owned", "wishlist", "played", "watched"]


class ItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    year: int | None = Field(default=None, ge=1888, le=2100)
    genre: str | None = Field(default=None, max_length=80)
    status: Status = "wishlist"
    rating: int | None = Field(default=None, ge=0, le=10)
    notes: str | None = None


class ItemUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    year: int | None = Field(default=None, ge=1888, le=2100)
    genre: str | None = Field(default=None, max_length=80)
    status: Status | None = None
    rating: int | None = Field(default=None, ge=0, le=10)
    notes: str | None = None


class ItemOut(BaseModel):
    id: int
    collection_id: int
    title: str
    year: int | None
    genre: str | None
    status: str
    rating: int | None
    notes: str | None
    created_at: datetime

    model_config = {"from_attributes": True}