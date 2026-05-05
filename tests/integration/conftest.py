"""Integration-tier fixtures.

Requires `make docker-up` — these tests hit a real Postgres + Redis.
Per CLAUDE.md §3: do NOT mock the database here.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import TYPE_CHECKING

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings
from app.db.base import Base
from app.db.session import get_session

if TYPE_CHECKING:
    from fastapi import FastAPI


@pytest.fixture(scope="session")
async def engine():
    """Test engine with a separate test DB. NullPool to avoid lingering connections."""
    from sqlalchemy.pool import NullPool

    eng = create_async_engine(settings.db.url, poolclass=NullPool)
    async with eng.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield eng
    async with eng.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await eng.dispose()


@pytest.fixture
async def session(engine) -> AsyncIterator[AsyncSession]:
    """A function-scoped session inside a transaction that's rolled back."""
    sm = async_sessionmaker(bind=engine, expire_on_commit=False)
    async with sm() as s:
        yield s
        await s.rollback()


@pytest.fixture
async def client(app: FastAPI, session: AsyncSession) -> AsyncIterator[AsyncClient]:
    """An httpx AsyncClient bound to the FastAPI app, with the test session injected."""

    async def _override_get_session() -> AsyncIterator[AsyncSession]:
        yield session

    app.dependency_overrides[get_session] = _override_get_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
