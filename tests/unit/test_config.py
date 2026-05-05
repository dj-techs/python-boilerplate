"""Smoke tests for app.config."""

from __future__ import annotations

import pytest

from app.config import Settings, get_settings


@pytest.mark.unit
def test_settings_load_with_defaults() -> None:
    s = Settings()
    assert s.env in {"development", "staging", "production"}
    assert s.port > 0


@pytest.mark.unit
def test_get_settings_is_cached() -> None:
    a = get_settings()
    b = get_settings()
    assert a is b
