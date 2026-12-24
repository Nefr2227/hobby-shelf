from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, field_validator

Kind = Literal["movies", "games"]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]


class CollectionCreate(BaseModel):
    title: Title
    description: str | None = None
    kind: Kind = "movies"


class CollectionUpdate(BaseModel):
    title: Title | None = Field(default=None)
    description: str | None = None
    kind: Kind | None = None

    @field_validator("title", "kind", mode="before")
    @classmethod
    def reject_null(cls, value: object) -> object:
        # При PATCH поле можно не передать, но явно передавать null нельзя.
        if value is None:
            raise ValueError("Field must not be null")
        return value


class CollectionOut(BaseModel):
    id: int
    user_id: int
    title: str
    description: str | None
    kind: str
    created_at: datetime

    model_config = {"from_attributes": True}
