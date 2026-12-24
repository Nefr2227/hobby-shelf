from functools import lru_cache
from typing import Annotated, Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения, читаются из .env или окружения."""

    app_name: str = "ODen API"
    env: str = "development"
    database_url: str = "postgresql+psycopg://oden:oden@localhost:5433/oden"

    jwt_secret: Annotated[str, Field(min_length=32)]
    jwt_alg: Literal["HS256"] = "HS256"
    jwt_expire_min: int = Field(default=60, gt=0)

    cors_origins: str = "http://localhost:5173"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    @field_validator("jwt_secret")
    @classmethod
    def validate_secret(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 32 or value.startswith("change-me"):
            raise ValueError("Set a generated JWT_SECRET in .env")
        return value

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
