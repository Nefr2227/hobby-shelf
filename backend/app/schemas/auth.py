from typing import Annotated, Literal

from pydantic import BaseModel, EmailStr, Field, StringConstraints, field_validator

Role = Literal["user", "admin", "superadmin"]
Username = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=64)]


def validate_bcrypt_password(value: str) -> str:
    """bcrypt обрабатывает не более 72 байт, а не 72 символов."""
    if "\x00" in value:
        raise ValueError("Password must not contain zero bytes")
    if len(value.encode("utf-8")) > 72:
        raise ValueError("Password must contain at most 72 UTF-8 bytes")
    return value


class RegisterIn(BaseModel):
    email: EmailStr
    username: Username
    password: str = Field(min_length=6, max_length=72)

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        return validate_bcrypt_password(value)


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        return validate_bcrypt_password(value)


class UserOut(BaseModel):
    id: int
    email: EmailStr
    username: str
    role: str

    model_config = {"from_attributes": True}


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RoleUpdate(BaseModel):
    role: Role
