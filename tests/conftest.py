"""Shared pytest fixtures.

Tier-specific fixtures live alongside the tests that use them. Anything
truly global belongs here — keep this file small.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Iterator
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from fastapi import FastAPI


@pytest.fixture(scope="session")
def event_loop() -> Iterator[asyncio.AbstractEventLoop]:
    """Single event loop across the test session — required for async fixtures."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def app() -> AsyncIterator[FastAPI]:
    """A fresh FastAPI app instance per test. Override deps via app.dependency_overrides."""
    from app.main import create_app

    instance = create_app()
    yield instance
    instance.dependency_overrides.clear()
