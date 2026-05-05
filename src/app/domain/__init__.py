"""Business logic, organized by bounded context.

Each subpackage is a context (users, billing, …) with this shape:
    models.py      — SQLAlchemy ORM + Pydantic schemas
    repository.py  — DB access, takes a session
    service.py     — business logic, takes a repository

Side-effect imports below ensure all models register on Base.metadata so
Alembic autogenerate sees them.
"""

from __future__ import annotations

from app.domain.users import models as _users_models  # noqa: F401
