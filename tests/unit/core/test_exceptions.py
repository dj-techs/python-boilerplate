"""Unit tests for the domain exception hierarchy."""

from __future__ import annotations

import pytest
from starlette import status

from app.core.exceptions import (
    AppError,
    ConflictError,
    DependencyError,
    ForbiddenError,
    NotFoundError,
    RateLimitError,
    UnauthorizedError,
    ValidationError,
)


@pytest.mark.unit
@pytest.mark.parametrize(
    ("exc_cls", "expected_status"),
    [
        (NotFoundError, status.HTTP_404_NOT_FOUND),
        (ConflictError, status.HTTP_409_CONFLICT),
        (ValidationError, status.HTTP_422_UNPROCESSABLE_ENTITY),
        (UnauthorizedError, status.HTTP_401_UNAUTHORIZED),
        (ForbiddenError, status.HTTP_403_FORBIDDEN),
        (RateLimitError, status.HTTP_429_TOO_MANY_REQUESTS),
        (DependencyError, status.HTTP_503_SERVICE_UNAVAILABLE),
    ],
)
def test_domain_exceptions_have_expected_status(exc_cls: type[AppError], expected_status: int) -> None:
    assert exc_cls.status_code == expected_status


@pytest.mark.unit
def test_app_error_with_detail_carries_detail() -> None:
    e = NotFoundError("User 42 not found.")
    assert e.detail == "User 42 not found."
    assert str(e) == "User 42 not found."


@pytest.mark.unit
def test_app_error_without_detail_uses_title() -> None:
    e = NotFoundError()
    assert e.detail == NotFoundError.title


@pytest.mark.unit
def test_app_error_extras_are_preserved() -> None:
    e = ConflictError("dup", field="email", value="a@b.com")
    assert e.extras == {"field": "email", "value": "a@b.com"}
