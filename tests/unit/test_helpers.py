"""Tests for app.utils.helpers."""

from __future__ import annotations

import datetime as dt

import pytest

from app.utils.helpers import chunked, first_or_none, utcnow


@pytest.mark.unit
def test_utcnow_is_timezone_aware() -> None:
    now = utcnow()
    assert now.tzinfo is not None
    assert now.tzinfo == dt.timezone.utc


@pytest.mark.unit
def test_chunked_splits_evenly() -> None:
    assert chunked([1, 2, 3, 4], 2) == [[1, 2], [3, 4]]


@pytest.mark.unit
def test_chunked_with_remainder() -> None:
    assert chunked([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]


@pytest.mark.unit
def test_chunked_with_size_zero_raises() -> None:
    with pytest.raises(ValueError, match="positive"):
        chunked([1, 2, 3], 0)


@pytest.mark.unit
def test_first_or_none_with_items_returns_first() -> None:
    assert first_or_none([1, 2, 3]) == 1


@pytest.mark.unit
def test_first_or_none_with_empty_returns_none() -> None:
    assert first_or_none([]) is None
