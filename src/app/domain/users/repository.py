"""User repository — DB access only. No business logic here.

Contract:
    - Methods take primitives or ORM models.
    - Methods return ORM models or None — never Pydantic schemas.
    - Caller (service) handles transactions; repo does not commit.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import select

from app.domain.users.models import User

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession


class UserRepository:
    """SQLAlchemy-backed repo for the User entity."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, user_id: int) -> User | None:
        return await self._session.get(User, user_id)

    async def find_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def list(self, *, limit: int = 50, after_id: int | None = None) -> list[User]:
        stmt = select(User).order_by(User.id.asc()).limit(limit)
        if after_id is not None:
            stmt = stmt.where(User.id > after_id)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, user: User) -> User:
        self._session.add(user)
        await self._session.flush()  # populate id without committing
        return user

    async def delete(self, user: User) -> None:
        await self._session.delete(user)
