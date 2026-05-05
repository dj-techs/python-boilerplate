"""Seed the database with sample data for local development.

Usage:
    uv run python scripts/seed_db.py

Idempotent — safe to run multiple times. Skips records that already exist.
"""

from __future__ import annotations

import asyncio

from app.core.logging import configure_logging, get_logger
from app.db.session import sessionmaker
from app.domain.users.repository import UserRepository
from app.domain.users.service import UserService

configure_logging(level="INFO", env="development")
logger = get_logger(__name__)


SAMPLE_USERS = [
    {"email": "alice@example.com", "name": "Alice", "password": "alice-dev-pw!"},
    {"email": "bob@example.com", "name": "Bob", "password": "bob-dev-pw!"},
    {"email": "carol@example.com", "name": "Carol", "password": "carol-dev-pw!"},
]


async def main() -> None:
    async with sessionmaker() as session:
        repo = UserRepository(session)
        service = UserService(repo)

        for spec in SAMPLE_USERS:
            existing = await repo.find_by_email(spec["email"])
            if existing:
                logger.info("seed.skip", email=spec["email"])
                continue
            await service.create(**spec)
            logger.info("seed.created", email=spec["email"])

        await session.commit()
    logger.info("seed.done")


if __name__ == "__main__":
    asyncio.run(main())
