"""Small, pure utility functions."""

from __future__ import annotations

import datetime as dt
from typing import TypeVar

T = TypeVar("T")


def utcnow() -> dt.datetime:
    """Timezone-aware current time. Prefer this over `datetime.utcnow()`."""
    return dt.datetime.now(dt.timezone.utc)


def chunked(items: list[T], size: int) -> list[list[T]]:
    """Split a list into chunks of `size`. Last chunk may be shorter."""
    if size <= 0:
        msg = "size must be positive"
        raise ValueError(msg)
    return [items[i : i + size] for i in range(0, len(items), size)]


def first_or_none(items: list[T]) -> T | None:
    """Return the first item or None — like Ruby's `first`."""
    return items[0] if items else None
