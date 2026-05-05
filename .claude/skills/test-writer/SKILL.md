---
name: test-writer
description: Use when generating pytest tests for Python code — produces tests at the right tier (unit/integration/e2e) following this repo's conventions. Triggers when the user asks for "tests for X", "cover this with tests", or after adding new service/repository code.
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(uv:*), Bash(pytest:*)
---

# Test writer skill

Generate pytest tests for the target module. Match this repo's conventions exactly.

## Pick the right tier

| If the code is...                          | Tier         | Location              |
| ------------------------------------------ | ------------ | --------------------- |
| Pure logic, no I/O                         | unit         | `tests/unit/`         |
| Service that takes a repo (mock the repo)  | unit         | `tests/unit/`         |
| Repository — hits the real DB              | integration  | `tests/integration/`  |
| FastAPI endpoint via `httpx.AsyncClient`   | integration  | `tests/integration/`  |
| Full HTTP flow against running stack       | e2e          | `tests/e2e/`          |

**Never** mock the database in an integration test. Use the real Postgres from `docker-compose.yml`. (See CLAUDE.md §3 — past incident.)

## Conventions

- File: `test_<module>.py`. Mirror the source path under `tests/`.
- Test name: `test_<unit>_<scenario>_<expected>`. e.g., `test_create_user_with_existing_email_raises_conflict`.
- Use `pytest-asyncio` (auto mode is enabled) — just write `async def test_…`.
- Use `mocker` fixture from `pytest-mock`, not `unittest.mock` directly.
- One assertion concept per test. Multiple `assert` lines are fine if they verify the same behavior.
- Add `@pytest.mark.unit`, `@pytest.mark.integration`, or `@pytest.mark.e2e` on every test (CI relies on these).
- Fixtures: prefer `conftest.py` over per-test setup.

## Template — service unit test

```python
import pytest
from app.domain.users.service import UserService
from app.core.exceptions import ConflictError, NotFoundError


@pytest.mark.unit
async def test_create_user_with_new_email_returns_user(mocker):
    repo = mocker.AsyncMock()
    repo.find_by_email.return_value = None
    repo.create.return_value = mocker.sentinel.user

    service = UserService(repo)
    result = await service.create(email="a@b.com", name="A")

    assert result is mocker.sentinel.user
    repo.create.assert_awaited_once()


@pytest.mark.unit
async def test_create_user_with_existing_email_raises_conflict(mocker):
    repo = mocker.AsyncMock()
    repo.find_by_email.return_value = mocker.sentinel.existing

    service = UserService(repo)
    with pytest.raises(ConflictError, match="email"):
        await service.create(email="a@b.com", name="A")
```

## Template — API integration test

```python
import pytest
from httpx import AsyncClient


@pytest.mark.integration
async def test_post_users_creates_user(client: AsyncClient):
    resp = await client.post("/v1/users", json={"email": "a@b.com", "name": "A"})

    assert resp.status_code == 201
    assert resp.json()["email"] == "a@b.com"


@pytest.mark.integration
async def test_post_users_with_duplicate_email_returns_409(client: AsyncClient):
    await client.post("/v1/users", json={"email": "a@b.com", "name": "A"})
    resp = await client.post("/v1/users", json={"email": "a@b.com", "name": "B"})

    assert resp.status_code == 409
```

## Coverage guidance

Aim for: every public method has a happy-path test + one edge case + one failure mode. Don't write tests for getters, dataclass equality, or framework code. Don't write tests just to bump coverage — write tests that document behavior.

## What to skip

- Don't generate tests for things that don't exist yet (no speculative scaffolding).
- Don't generate tests that pass by checking `is not None` — test the actual contract.
- Don't write a test per branch of a long if-chain — refactor the code instead, or use `pytest.mark.parametrize`.
