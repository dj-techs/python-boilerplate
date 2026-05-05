"""Structured logging via structlog.

Usage:
    from app.core.logging import get_logger
    logger = get_logger(__name__)
    logger.info("user.login", user_id=user.id)

In dev, output is human-friendly (colored). In production it's JSON
(parseable by Datadog, Cloud Logging, ELK, etc.).
"""

from __future__ import annotations

import logging
import sys
from typing import Any

import structlog


def configure_logging(level: str = "INFO", env: str = "development") -> None:
    """Configure structlog + stdlib logging once at startup.

    Idempotent — safe to call multiple times (e.g., from tests).
    """
    log_level = getattr(logging, level.upper(), logging.INFO)

    # Capture stdlib logs (uvicorn, sqlalchemy, …) into structlog.
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=log_level,
        force=True,
    )

    shared_processors: list[Any] = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
    ]

    if env == "development":
        renderer: Any = structlog.dev.ConsoleRenderer(colors=True)
    else:
        renderer = structlog.processors.JSONRenderer()

    structlog.configure(
        processors=[
            *shared_processors,
            structlog.processors.format_exc_info,
            renderer,
        ],
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    """Return a configured structlog logger bound to the calling module."""
    return structlog.get_logger(name)
