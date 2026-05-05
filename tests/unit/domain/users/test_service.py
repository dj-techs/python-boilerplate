"""Unit tests for UserService — repo is mocked."""

from __future__ import annotations

import pytest

from app.core.exceptions import ConflictError, NotFoundError
from app.domain.users.models import User
from app.domain.users.service import UserService


def _make_user(**overrides: object) -> User:
    defaults = {
        "id": 1,
        "email": "a@b.com",
        "name": "A",
        "password_hash": "$2b$12$" + "x" * 53,
        "is_active": True,
    }
    defaults.update(overrides)
    return User(**defaults)  # type: ignore[arg-type]


@pytest.mark.unit
async def test_create_user_with_new_email_returns_user(mocker) -> None:
    repo = mocker.AsyncMock()
    repo.find_by_email.return_value = None
    repo.add.side_effect = lambda u: u  # echo what we passed in

    service = UserService(repo)
    user = await service.create(email="new@example.com", name="New", password="strong-password!")

    assert user.email == "new@example.com"
    assert user.password_hash.startswith("$2b$")
    repo.add.assert_awaited_once()


@pytest.mark.unit
async def test_create_user_with_existing_email_raises_conflict(mocker) -> None:
    repo = mocker.AsyncMock()
    repo.find_by_email.return_value = _make_user()

    service = UserService(repo)
    with pytest.raises(ConflictError, match="already exists"):
        await service.create(email="a@b.com", name="A", password="strong-password!")
    repo.add.assert_not_called()


@pytest.mark.unit
async def test_get_user_with_missing_id_raises_not_found(mocker) -> None:
    repo = mocker.AsyncMock()
    repo.get.return_value = None

    service = UserService(repo)
    with pytest.raises(NotFoundError, match="not found"):
        await service.get(999)


@pytest.mark.unit
async def test_authenticate_with_correct_password_returns_user(mocker) -> None:
    from app.core.security import hash_password

    user = _make_user(password_hash=hash_password("strong-password!"))
    repo = mocker.AsyncMock()
    repo.find_by_email.return_value = user

    service = UserService(repo)
    result = await service.authenticate("a@b.com", "strong-password!")
    assert result is user


@pytest.mark.unit
async def test_authenticate_with_wrong_password_returns_none(mocker) -> None:
    from app.core.security import hash_password

    user = _make_user(password_hash=hash_password("strong-password!"))
    repo = mocker.AsyncMock()
    repo.find_by_email.return_value = user

    service = UserService(repo)
    result = await service.authenticate("a@b.com", "incorrect")
    assert result is None


@pytest.mark.unit
async def test_authenticate_with_unknown_email_returns_none(mocker) -> None:
    repo = mocker.AsyncMock()
    repo.find_by_email.return_value = None

    service = UserService(repo)
    result = await service.authenticate("nope@example.com", "anything")
    assert result is None
