"""Unit tests for the structlog setup."""

from __future__ import annotations

import pytest
import structlog

from app.core.logging import configure_logging, get_logger


@pytest.mark.unit
def test_get_logger_returns_bound_logger() -> None:
    configure_logging(level="DEBUG", env="development")
    logger = get_logger(__name__)
    assert logger is not None
    # Should accept structured kwargs without raising.
    logger.info("test.event", key="value")


@pytest.mark.unit
def test_configure_logging_is_idempotent() -> None:
    configure_logging(level="INFO", env="production")
    configure_logging(level="INFO", env="production")  # second call must not raise
    assert structlog.is_configured()
