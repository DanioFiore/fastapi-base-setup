"""Import all ORM models so Alembic and metadata can discover them."""

from app.db.base_class import Base
from app.models.user import User

__all__ = ["Base", "User"]

