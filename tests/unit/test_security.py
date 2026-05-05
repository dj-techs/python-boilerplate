"""Tests for app.core.security."""

from __future__ import annotations

import pytest

from app.core.security import (
    constant_time_equals,
    generate_token,
    hash_password,
    verify_password,
)


@pytest.mark.unit
def test_hash_password_with_valid_input_returns_bcrypt_hash() -> None:
    h = hash_password("a-strong-password")
    assert h.startswith("$2b$")
    assert len(h) == 60


@pytest.mark.unit
def test_hash_password_with_empty_string_raises() -> None:
    with pytest.raises(ValueError, match="empty"):
        hash_password("")


@pytest.mark.unit
def test_verify_password_with_correct_password_returns_true() -> None:
    h = hash_password("hunter2-is-bad-but-fine-here")
    assert verify_password("hunter2-is-bad-but-fine-here", h) is True


@pytest.mark.unit
def test_verify_password_with_wrong_password_returns_false() -> None:
    h = hash_password("hunter2-is-bad-but-fine-here")
    assert verify_password("wrong", h) is False


@pytest.mark.unit
def test_verify_password_with_garbage_hash_returns_false() -> None:
    assert verify_password("anything", "not-a-hash") is False


@pytest.mark.unit
def test_generate_token_is_url_safe_and_long_enough() -> None:
    t = generate_token()
    assert len(t) >= 32
    assert all(c.isalnum() or c in "-_" for c in t)


@pytest.mark.unit
def test_constant_time_equals_matches() -> None:
    assert constant_time_equals("abc", "abc") is True
    assert constant_time_equals("abc", "abd") is False
