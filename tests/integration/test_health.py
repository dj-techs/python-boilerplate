"""Integration tests for /healthz and /readyz."""

from __future__ import annotations

import pytest


@pytest.mark.integration
async def test_healthz_returns_200(client) -> None:
    resp = await client.get("/v1/healthz")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


@pytest.mark.integration
async def test_readyz_returns_200_when_db_is_up(client) -> None:
    resp = await client.get("/v1/readyz")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["checks"]["database"] == "ok"
