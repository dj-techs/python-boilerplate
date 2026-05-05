"""Users — the canonical domain module. New modules should mirror this shape."""

from __future__ import annotations

from app.domain.users.models import User
from app.domain.users.repository import UserRepository
from app.domain.users.service import UserService

__all__ = ["User", "UserRepository", "UserService"]
