from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, field_validator

Status = Literal["owned", "wishlist", "played", "watched"]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class ItemCreate(BaseModel):
    title: Title
    year: int | None = Field(default=None, ge=1888, le=2100)
    genre: str | None = Field(default=None, max_length=80)
    status: Status = "wishlist"
    rating: int | None = Field(default=None, ge=0, le=10)
    notes: str | None = None


class ItemUpdate(BaseModel):
    title: Title | None = None
    year: int | None = Field(default=None, ge=1888, le=2100)
    genre: str | None = Field(default=None, max_length=80)
    status: Status | None = None
    rating: int | None = Field(default=None, ge=0, le=10)
    notes: str | None = None

    @field_validator("title", "status", mode="before")
    @classmethod
    def reject_null(cls, value: object) -> object:
        if value is None:
            raise ValueError("Field must not be null")
        return value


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
