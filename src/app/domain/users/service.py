"""User service — business logic. Stateless, takes a repository.

Service methods accept primitives or Pydantic schemas. They never see
HTTP types. They raise domain exceptions from `app.core.exceptions`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from app.core.exceptions import ConflictError, NotFoundError
from app.core.logging import get_logger
from app.core.security import hash_password, verify_password
from app.domain.users.models import User

if TYPE_CHECKING:
    from app.domain.users.repository import UserRepository

logger = get_logger(__name__)


class UserService:
    """Business operations for the User entity."""

    def __init__(self, repo: UserRepository) -> None:
        self._repo = repo

    async def create(self, *, email: str, name: str, password: str) -> User:
        if await self._repo.find_by_email(email):
            msg = f"A user with email {email!r} already exists."
            raise ConflictError(msg)

        user = User(
            email=email,
            name=name,
            password_hash=hash_password(password),
            is_active=True,
        )
        await self._repo.add(user)
        logger.info("user.created", user_id=user.id)
        return user

    async def get(self, user_id: int) -> User:
        user = await self._repo.get(user_id)
        if user is None:
            msg = f"User {user_id} not found."
            raise NotFoundError(msg)
        return user

    async def list(self, *, limit: int = 50, after_id: int | None = None) -> list[User]:
        return await self._repo.list(limit=limit, after_id=after_id)

    async def update(
        self, user_id: int, *, name: str | None = None, is_active: bool | None = None
    ) -> User:
        user = await self.get(user_id)
        if name is not None:
            user.name = name
        if is_active is not None:
            user.is_active = is_active
        logger.info("user.updated", user_id=user.id)
        return user

    async def authenticate(self, email: str, password: str) -> User | None:
        """Return the user iff credentials are valid. Returns None otherwise.

        Always runs the bcrypt verify — even on a missing user — so the
        timing doesn't reveal whether an email is registered.
        """
        user = await self._repo.find_by_email(email)
        # Compare against a dummy hash if the user is missing, to keep timing flat.
        ref_hash = user.password_hash if user else "$2b$12$" + "x" * 53
        if verify_password(password, ref_hash) and user is not None and user.is_active:
            return user
        return None

    async def delete(self, user_id: int) -> None:
        user = await self.get(user_id)
        await self._repo.delete(user)
        logger.info("user.deleted", user_id=user_id)
