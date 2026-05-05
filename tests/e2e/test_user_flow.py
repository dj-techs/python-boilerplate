"""End-to-end test against a fully-running stack.

Run only with: `make docker-up && pytest -m e2e`. The base URL points at
the live API container, not an in-process app instance.
"""

from __future__ import annotations

import os

import httpx
import pytest

BASE_URL = os.getenv("E2E_BASE_URL", "http://localhost:8000")
pytestmark = [pytest.mark.e2e, pytest.mark.skipif(
    os.getenv("RUN_E2E") != "1",
    reason="e2e tests require RUN_E2E=1 + a running stack",
)]


async def test_user_create_then_fetch_then_delete() -> None:
    async with httpx.AsyncClient(base_url=BASE_URL, timeout=10.0) as c:
        create = await c.post(
            "/v1/users",
            json={"email": "e2e@example.com", "name": "E2E", "password": "strong-password!"},
        )
        assert create.status_code == 201, create.text
        user_id = create.json()["id"]

        try:
            fetched = await c.get(f"/v1/users/{user_id}")
            assert fetched.status_code == 200
            assert fetched.json()["email"] == "e2e@example.com"
        finally:
            deleted = await c.delete(f"/v1/users/{user_id}")
            assert deleted.status_code == 204
