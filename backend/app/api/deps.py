"""Shared FastAPI dependencies."""

from __future__ import annotations

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.db.session import get_async_session


def get_settings_dep() -> Settings:
    """Provide application settings through dependency injection."""
    return get_settings()


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Yield a database session that is automatically closed."""
    async for session in get_async_session():
        yield session

