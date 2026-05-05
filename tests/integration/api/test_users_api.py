"""Integration tests for /v1/users — full HTTP round-trip + real DB."""

from __future__ import annotations

import pytest


@pytest.mark.integration
async def test_post_users_creates_user(client) -> None:
    resp = await client.post(
        "/v1/users",
        json={"email": "alice@example.com", "name": "Alice", "password": "strong-password!"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["email"] == "alice@example.com"
    assert body["is_active"] is True
    assert "id" in body
    assert "password" not in body
    assert "password_hash" not in body


@pytest.mark.integration
async def test_post_users_with_duplicate_email_returns_409(client) -> None:
    payload = {"email": "dup@example.com", "name": "Dup", "password": "strong-password!"}
    first = await client.post("/v1/users", json=payload)
    assert first.status_code == 201

    second = await client.post("/v1/users", json=payload)
    assert second.status_code == 409
    assert second.json()["title"] == "Conflict"


@pytest.mark.integration
async def test_post_users_with_invalid_email_returns_422(client) -> None:
    resp = await client.post(
        "/v1/users",
        json={"email": "not-an-email", "name": "X", "password": "strong-password!"},
    )
    assert resp.status_code == 422


@pytest.mark.integration
async def test_get_user_with_missing_id_returns_404(client) -> None:
    resp = await client.get("/v1/users/999999")
    assert resp.status_code == 404
    assert resp.json()["title"] == "Resource not found"
