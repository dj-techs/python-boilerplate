# python-boilerplate

A production-grade Python service template for **AI-driven, multi-agent applications at scale** — wired end-to-end for an AI-augmented workflow with [Claude Code](https://docs.claude.com/claude-code).

It is opinionated. It is not minimal. The point is that you can clone it and start building features the same day, instead of spending a week on tooling.

---

## What you get

**Application stack**
- **Python 3.12+** (PEP 695 generics, `match`)
- **FastAPI** + **Pydantic v2** for the API and validation
- **SQLAlchemy 2.0 async** + **Alembic** for the database
- **Redis** for cache/queues
- **Anthropic SDK** with a small but production-ready agent orchestrator (bounded loops, validated tool calls, prompt caching, token tracking)
- **structlog** + **OpenTelemetry** for observability

**Tooling**
- `uv` for deps, `ruff` for lint+format, `mypy --strict` for types, `pytest` for tests (3 tiers, 80% floor)
- Multi-stage **Dockerfile** running as non-root, healthchecks, signal handling
- `docker-compose.yml` for the local stack
- **GitHub Actions**: CI (lint, typecheck, test, security, build), deploy, and Claude PR review
- **pre-commit** hooks (ruff, mypy, gitleaks)

**Claude Code integration** (the real value-add)
- `CLAUDE.md` — project memory, loaded into every session
- `.claude/commands/` — slash commands (`/review`, `/test-all`, `/bootstrap`, `/refactor`, `/document`, `/security-scan`, `/deploy`, `/benchmark`)
- `.claude/skills/` — auto-activated skills (Python code review, security audit, agent design, DB migrations, API design, test writing)
- `.claude/agents/` — sub-agents (code-reviewer, test-writer, security-auditor, devops-sre, data-engineer, docs-writer)
- `.claude/hooks/` — write-time secret scan, post-write autoformat, session-start context, stop summary
- `.claude/plugins/` — bundled manifest so another team can install the whole toolkit at once
- `.mcp.json` — filesystem, postgres (read-only), github, fetch, memory MCP servers

---

## Quickstart

```bash
git clone <this-repo> && cd python-boilerplate

make dev            # creates .venv, installs deps, copies .env, installs pre-commit
make docker-up      # postgres + redis
make migrate        # alembic upgrade head
make run            # FastAPI on :8000

# Try it
curl -X POST http://localhost:8000/v1/users \
  -H 'Content-Type: application/json' \
  -d '{"email":"alice@example.com","name":"Alice","password":"strong-password!"}'
```

Swagger UI at http://localhost:8000/docs.

---

## Project structure

```
python-boilerplate/
├── CLAUDE.md                  Project memory for Claude Code — read this
├── .claude/                   Claude Code config (versioned with the team)
│   ├── settings.json          Permissions, env, hooks
│   ├── commands/              /review, /test-all, /bootstrap, …
│   ├── skills/                Auto-activated workflows
│   ├── agents/                Sub-agent definitions
│   ├── hooks/                 Lifecycle hook scripts
│   └── plugins/               Bundled distribution manifest
├── .mcp.json                  MCP server configuration
├── pyproject.toml             Deps + ruff + mypy + pytest config
├── Dockerfile                 Multi-stage, non-root runtime
├── docker-compose.yml         Local postgres + redis (+ optional api)
├── Makefile                   Common dev tasks
├── alembic/                   DB migrations
├── src/app/
│   ├── api/                     HTTP layer (FastAPI)
│   │   ├── deps.py              Auth, session, service injection
│   │   └── v1/                  v1 endpoints
│   ├── core/                    Cross-cutting infra
│   │   ├── logging.py           structlog setup
│   │   ├── exceptions.py        Domain exceptions + RFC 7807 handler
│   │   ├── middleware.py        request_id, timing, contextvars
│   │   └── security.py          bcrypt, secrets, constant-time compare
│   ├── domain/                  Business logic, by bounded context
│   │   └── users/               Canonical example — copy this shape
│   │       ├── models.py        SQLAlchemy ORM + Pydantic schemas
│   │       ├── repository.py    DB access
│   │       └── service.py       Business logic
│   ├── db/                      Session factory + base model
│   ├── agents/                  Multi-agent orchestration (Anthropic SDK)
│   │   ├── base.py              Tool, Agent, AgentResult
│   │   ├── tools.py             Typed tool registry
│   │   └── orchestrator.py      Bounded loop with validated tool calls
│   ├── workers/                 Background tasks
│   ├── utils/                   Pure helpers
│   ├── config.py                pydantic-settings
│   ├── main.py                  FastAPI app factory
│   └── __main__.py              CLI entrypoint
├── tests/
│   ├── unit/                    No I/O, mocked deps
│   ├── integration/             Real DB + httpx
│   └── e2e/                     Against a running stack
├── docs/
│   ├── architecture.md
│   ├── onboarding.md            Read on day one
│   ├── deployment.md
│   ├── agents.md
│   ├── api-reference.md
│   └── adr/                     Architecture Decision Records
├── scripts/                     setup.sh, deploy.sh, seed_db.py, lint.sh, test.sh
└── .github/                     Workflows, PR template, CODEOWNERS
```

---

## Common tasks

| Command                  | What it does                              |
| ------------------------ | ----------------------------------------- |
| `make dev`               | First-time setup (deps, .env, pre-commit) |
| `make docker-up`         | Start postgres + redis                    |
| `make run`               | FastAPI on :8000 with reload              |
| `make migrate`           | Apply Alembic migrations                  |
| `make seed`              | Insert sample data                        |
| `make format`            | Ruff format + lint --fix                  |
| `make lint`              | Ruff check                                |
| `make typecheck`         | Mypy strict                               |
| `make test`              | Full test suite + coverage                |
| `make test-unit`         | Just the unit tier (fast)                 |
| `make test-integration`  | Integration tier (needs docker-up)        |
| `make docker-build`      | Build the production image                |
| `make clean`             | Remove caches & build artifacts           |

Full list: `make help`.

---

## Working with Claude Code

This repo is configured for an AI-augmented workflow. Open it in Claude Code and you get:

**Slash commands** — `.claude/commands/`:
- `/review [base]` — review the current diff
- `/test-all` — run lint + typecheck + tests, summarize
- `/bootstrap <name>` — scaffold a new domain module
- `/refactor <path>` — propose a plan before touching code
- `/document <path>` — docstrings + ADR if architectural
- `/security-scan` — bandit + gitleaks + dep audit
- `/deploy [env]` — pre-deploy checks (does NOT actually deploy)
- `/benchmark <path>` — micro-benchmark with pytest-benchmark

**Sub-agents** — `.claude/agents/` (delegate via the Agent tool):
- `code-reviewer`, `test-writer`, `security-auditor`, `devops-sre`, `data-engineer`, `docs-writer`

**Skills** — `.claude/skills/` (auto-activate on relevant tasks):
- `python-code-review`, `security-audit`, `agent-design`, `db-migrations`, `api-design`, `test-writer`

**Hooks** — `.claude/hooks/`:
- `pre_tool_use_secret_scan.py` — blocks Write/Edit if it contains a secret pattern
- `post_tool_use_format.py` — auto-formats Python files after Write/Edit
- `session_start_context.py` — stamps git/branch/env context at session start
- `stop_summary.py` — appends a JSON summary of each session

**MCP servers** — `.mcp.json`: filesystem, postgres (read-only), github, fetch, memory.

Personal overrides go in `.claude/settings.local.json` (gitignored). Copy `settings.local.json.example` and edit.

---

## Testing tiers

Three tiers, three jobs:

| Tier         | Speed | Hits real DB? | Mark with                  |
| ------------ | ----- | ------------- | -------------------------- |
| `unit`       | <1ms  | no            | `@pytest.mark.unit`        |
| `integration`| ~10s  | yes (docker)  | `@pytest.mark.integration` |
| `e2e`        | ~30s  | yes (running) | `@pytest.mark.e2e`         |

**Do not mock the database in integration tests.** See [`CLAUDE.md` §3](./CLAUDE.md#3-testing-requirements). Coverage floor is 80% (enforced by `pytest`).

---

## Adding a new domain module

```
/bootstrap orders
```

This scaffolds `src/app/domain/orders/{models,service,repository}.py`, an API router, and test stubs. Then:

1. Define your fields in `models.py`.
2. `make migrate` — autogenerate the Alembic revision and **inspect it** before applying.
3. Implement service logic.
4. Add unit tests for the service, integration tests for the API.
5. If architecturally significant, add an ADR in `docs/adr/`.

See [`docs/onboarding.md`](docs/onboarding.md) for a guided first-task walkthrough.

---

## Customization checklist

Before using this for a real project, search-and-replace:

- [ ] Project name `app` in `pyproject.toml`, `Dockerfile`, `Makefile`, `docker-compose.yml`
- [ ] `your-org` in `.github/CODEOWNERS`, `.github/workflows/`, plugin manifest
- [ ] `app.example.com` URLs in `docs/`, `core/exceptions.py`
- [ ] License attribution in `LICENSE`
- [ ] CLAUDE.md §1 (stack), §2 (naming), §9 (pointers) — adjust to your reality

Then commit, push, and let CI run. The first green build is your starting line.

---

## Where to read next

- [`CLAUDE.md`](./CLAUDE.md) — conventions and how Claude Code is wired
- [`docs/onboarding.md`](docs/onboarding.md) — read on day one
- [`docs/architecture.md`](docs/architecture.md) — three-layer architecture and the dependency rule
- [`docs/agents.md`](docs/agents.md) — the AI orchestration design
- [`docs/deployment.md`](docs/deployment.md) — release runbook
- [`docs/adr/`](docs/adr/) — why we made the calls we did

## License

MIT — see [LICENSE](LICENSE).
