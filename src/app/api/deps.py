"""FastAPI dependencies: DB session, auth, service factories."""

from __future__ import annotations

from typing import TYPE_CHECKING, Annotated

from fastapi import Depends, Header

from app.core.exceptions import UnauthorizedError
from app.db.session import get_session
from app.domain.users.repository import UserRepository
from app.domain.users.service import UserService

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession


SessionDep = Annotated["AsyncSession", Depends(get_session)]


def get_user_service(session: SessionDep) -> UserService:
    return UserService(UserRepository(session))


UserServiceDep = Annotated[UserService, Depends(get_user_service)]


async def require_bearer_token(
    authorization: Annotated[str | None, Header()] = None,
) -> str:
    """Extract a bearer token from the Authorization header. Raise 401 if missing."""
    if not authorization or not authorization.lower().startswith("bearer "):
        msg = "Missing or invalid Authorization header."
        raise UnauthorizedError(msg)
    return authorization.split(" ", 1)[1]


BearerTokenDep = Annotated[str, Depends(require_bearer_token)]
