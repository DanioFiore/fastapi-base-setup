"""Helpers for initializing the database schema."""

from __future__ import annotations

import logging

from sqlalchemy.exc import SQLAlchemyError

from app.core.logging import configure_logging
from app.db.base import Base
from app.db.session import engine


async def init_db() -> None:
    """Create database tables based on SQLAlchemy models (dev convenience)."""
    configure_logging()
    logger = logging.getLogger("app.db.init_db")

    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database schema ensured")
    except SQLAlchemyError as exc:
        logger.exception("Failed to initialize database schema: %s", exc)
        raise

