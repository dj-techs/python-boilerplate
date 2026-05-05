"""Database layer: SQLAlchemy 2.0 async session, base model, migrations.

Migrations live in `/alembic/versions/`. The runtime imports here only
bootstrap the session factory and `Base` for declarative models.
"""

from __future__ import annotations

from app.db.base import Base
from app.db.session import get_session, sessionmaker

__all__ = ["Base", "get_session", "sessionmaker"]
