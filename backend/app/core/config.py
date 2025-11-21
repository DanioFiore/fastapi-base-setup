"""Application settings and configuration helpers."""

from __future__ import annotations

from functools import lru_cache
from urllib.parse import quote_plus

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    app_name: str = Field(default="FastAPI Base Setup", alias="APP_NAME")
    version: str = Field(default="0.1.0", alias="VERSION")
    api_prefix: str = Field(default="/api/v1", alias="API_PREFIX")
    environment: str = Field(default="local", alias="ENVIRONMENT")
    debug: bool = Field(default=True, alias="DEBUG")
    run_db_init: bool = Field(default=True, alias="RUN_DB_INIT")

    db_host: str = Field(default="127.0.0.1", alias="DB_HOST")
    db_port: int = Field(default=3306, alias="DB_PORT")
    db_user: str = Field(default="fastapi", alias="DB_USER")
    db_password: str = Field(default="fastapi", alias="DB_PASSWORD")
    db_name: str = Field(default="fastapi", alias="DB_NAME")
    db_echo: bool = Field(default=False, alias="DB_ECHO")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        validate_default=True,
        case_sensitive=False,
        populate_by_name=True,
    )

    @property
    def database_uri(self) -> str:
        """Return the async SQLAlchemy connection string."""
        password = quote_plus(self.db_password)
        return f"mysql+asyncmy://{self.db_user}:{password}@{self.db_host}:{self.db_port}/{self.db_name}"

    @property
    def sync_database_uri(self) -> str:
        """Return a sync connection string (useful for migrations)."""
        password = quote_plus(self.db_password)
        return f"mysql+mysqlconnector://{self.db_user}:{password}@{self.db_host}:{self.db_port}/{self.db_name}"


@lru_cache
def get_settings() -> Settings:
    """Return a cached instance of the application settings."""
    return Settings()

