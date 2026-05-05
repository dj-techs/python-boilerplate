# Project Memory — `app`

> Read this first. It is loaded into every Claude Code session and is the single source of truth for how to work in this repo. **Keep under 500 lines.** Anything longer belongs in `docs/`.

---

## 1. What this project is

A production-grade Python service template for building **AI-driven, multi-agent applications at scale**. The reference stack is:

- **Runtime:** Python 3.12+, FastAPI, async-first.
- **Persistence:** PostgreSQL via SQLAlchemy 2.0 async + Alembic; Redis for cache/queues.
- **AI:** Anthropic SDK (Claude) for agent orchestration in `src/app/agents/`.
- **Observability:** structlog (JSON logs) + OpenTelemetry traces.
- **Tooling:** `uv` for deps, `ruff` for lint/format, `mypy --strict` for types, `pytest` for tests.

This repo is a **template**, not a finished product. When you scaffold a new module, follow the existing patterns under `src/app/domain/users/` — it is the canonical example.

---

## 2. Project conventions & style

### Layout (three-layer architecture)

```
src/app/
  api/           — HTTP layer (FastAPI routers, request/response schemas, auth deps)
  domain/        — Business logic, organized by bounded context (users/, billing/, …)
                   Each context has: models.py, service.py, repository.py
  db/            — SQLAlchemy session, base model, migrations live in alembic/
  core/          — Cross-cutting infra: logging, exceptions, middleware, security
  agents/        — Multi-agent orchestration (Claude SDK)
  workers/       — Background tasks
  utils/         — Pure helpers, no I/O
```

**Dependency rule:** `api → domain → db`. Never import upward. `core` is leaf-only.

### Naming

- Modules: `snake_case`. Classes: `PascalCase`. Functions/vars: `snake_case`.
- Pydantic models for I/O end in `Request` / `Response` (e.g., `CreateUserRequest`).
- SQLAlchemy models live in `domain/<ctx>/models.py` and end in nothing (`User`, not `UserModel`).
- Async functions: prefix with `a` only when a sync sibling exists. Otherwise just name normally.

### Type discipline

- `mypy --strict` is enforced in CI. **Do not add `# type: ignore` without a comment explaining why.**
- Prefer `from __future__ import annotations` at the top of every module.
- Use `TYPE_CHECKING` blocks for import-time-only types.

### Errors

- Raise domain exceptions from `app.core.exceptions` (e.g., `NotFoundError`, `ConflictError`).
- The FastAPI exception handler in `app.core.middleware` translates them to HTTP responses.
- **Never** catch `Exception` to swallow errors. Catch the specific class.

### Logging

- Use `structlog` via `app.core.logging.get_logger(__name__)`. Never `print`, never stdlib `logging` directly.
- Logs are JSON in production, pretty in dev. Bind context with `logger.bind(user_id=...)`.

---

## 3. Testing requirements

- **Coverage floor: 80%** (enforced by pytest config). Don't lower it; raise it as you go.
- Three test tiers — pick the right one:
  - `tests/unit/` — pure functions, no I/O, no mocks of our own code. `pytest -m unit` < 5s total.
  - `tests/integration/` — hit a real Postgres + Redis (use `make docker-up` first). Mark with `@pytest.mark.integration`.
  - `tests/e2e/` — full HTTP round-trip against the running app. Mark with `@pytest.mark.e2e`.
- **Do not mock the database in integration tests.** We got burned by mocked tests passing while a migration broke prod. Use the real Postgres in docker-compose.
- Use `pytest-mock`'s `mocker` fixture, not `unittest.mock` directly.
- One assertion concept per test. Multiple `assert` lines are fine if they verify the same behavior.
- Test names: `test_<unit>_<scenario>_<expected>`. e.g., `test_create_user_with_existing_email_raises_conflict`.

---

## 4. Git workflow & branch strategy

- **Trunk-based.** `main` is always deployable. Feature branches off `main`, merge via PR.
- Branch names: `<type>/<short-desc>` where type ∈ {`feat`, `fix`, `chore`, `docs`, `refactor`}. e.g., `feat/agent-tool-registry`.
- Commits: **Conventional Commits**. `<type>(<scope>): <summary>`. e.g., `feat(agents): add tool registry`.
- PRs: must pass CI (lint, typecheck, tests) and have one approval. Squash-merge.
- **Never force-push `main`.** Never commit secrets — pre-commit (`gitleaks`) + the `.claude/hooks/pre_tool_use_secret_scan.py` write-time hook block this.

---

## 5. Security & compliance rules

- Secrets only in `.env` (gitignored) or your secret manager. **Never** in code, comments, or test fixtures.
- All DB queries go through SQLAlchemy ORM or `text()` with bound params — **no f-string SQL**.
- All user input is validated by Pydantic at the API boundary.
- HTTP clients use `httpx` with explicit timeouts. Never an unbounded request.
- The `S` (bandit) ruff rules are on; do not blanket-disable them.

---

## 6. How to work with Claude Code in this repo

This repo is configured for an AI-augmented workflow. Use the tooling:

### Slash commands (`.claude/commands/`)
- `/review` — review the current diff for bugs, security, style.
- `/test-all` — run lint + typecheck + tests, summarize failures.
- `/bootstrap <module>` — scaffold a new domain module following the `users/` pattern.
- `/refactor <path>` — propose a refactor plan before touching code.
- `/document <path>` — generate or update docstrings + ADR if architectural.
- `/security-scan` — run bandit + gitleaks + dependency audit.
- `/deploy` — run pre-deploy checks (migrations, env vars, smoke test).
- `/benchmark <path>` — micro-benchmark a function with pytest-benchmark.

### Sub-agents (`.claude/agents/`)
Delegate specialized work — they run with their own context window.
- `code-reviewer` — independent review pass.
- `test-writer` — generates tests for a target module.
- `security-auditor` — focused security review.
- `devops-sre` — Dockerfile, CI, infra changes.
- `data-engineer` — schema, migrations, ETL.
- `docs-writer` — README, ADRs, API reference.

### Skills (`.claude/skills/`)
Auto-activate on relevant tasks. Don't invoke directly; trust the matcher.

### MCP servers (`.mcp.json`)
- `filesystem` — scoped FS access.
- `postgres` — read-only DB introspection.
- `github` — issues, PRs, releases. Requires `GH_TOKEN`.

---

## 7. Common workflows

### Adding a new domain module (e.g., `billing`)
1. `/bootstrap billing` — scaffolds `src/app/domain/billing/{models,service,repository}.py`, a router stub, and a test scaffold.
2. Define SQLAlchemy models in `models.py`. Run `make migrate` to autogenerate Alembic migration; **inspect it before applying**.
3. Implement service logic. Service methods take primitives and Pydantic models; never raw HTTP types.
4. Wire the router in `app/api/v1/router.py`.
5. Add unit tests for the service and integration tests for the API.
6. If the change is architecturally significant, add an ADR in `docs/adr/`.

### Running things locally
```bash
make dev            # one-time setup
make docker-up      # start postgres + redis
make migrate        # apply migrations
make run            # FastAPI on :8000 with reload
make test           # full suite
```

### Before opening a PR
```bash
make format && make lint && make typecheck && make test
```
Or just push — CI runs the same checks.

---

## 8. What NOT to do

- Don't add new top-level packages without discussion. Extend `domain/` instead.
- Don't introduce a new dependency without checking `pyproject.toml` for an existing one that already covers it.
- Don't write sync I/O in request handlers — everything in `api/` and `domain/` is async.
- Don't pin Python version below 3.12 — we use PEP 695 generics and `match` statements.
- Don't bypass the linter with broad `# noqa`. Disable a specific rule with a reason: `# noqa: E501  # url in error message`.
- Don't write multi-paragraph docstrings on internal functions. Public API gets full docstrings; private helpers get a one-liner if anything.
- Don't create planning/analysis markdown files unless the user explicitly asks.

---

## 9. Pointers

- **Architecture deep-dive:** `docs/architecture.md`
- **API reference:** `docs/api-reference.md` (auto-generated from OpenAPI)
- **Onboarding:** `docs/onboarding.md` — read on day one
- **Deployment runbook:** `docs/deployment.md`
- **Decision records:** `docs/adr/`
- **Agent design notes:** `docs/agents.md`

If something here disagrees with the code, the **code wins** — but flag the drift so this file gets updated.
