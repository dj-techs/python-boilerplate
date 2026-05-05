# Onboarding

Welcome. This is what you should read on day one. By the end you should have the app running locally and a working mental model of the codebase.

Time budget: 60–90 minutes.

---

## 1. Set up your machine (15 min)

Required:

| Tool       | Version  | Why                                  |
| ---------- | -------- | ------------------------------------ |
| Python     | 3.12+    | We use PEP 695 generics, `match`     |
| `uv`       | latest   | Dependency + venv manager            |
| Docker     | 24+      | Local Postgres + Redis               |
| `make`     | any      | Common task runner                   |
| `git`      | any      | obviously                            |

Install `uv`:
```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
# Windows (PowerShell)
irm https://astral.sh/uv/install.ps1 | iex
```

Verify:
```bash
python --version  # 3.12.x
uv --version
docker --version
```

---

## 2. Get the app running (10 min)

```bash
git clone <this-repo>
cd python-boilerplate
make dev          # creates .venv, installs deps, copies .env, installs pre-commit
make docker-up    # starts postgres + redis
make migrate      # applies migrations
make run          # starts the API on :8000
```

Open http://localhost:8000/docs — you should see the Swagger UI.

Try the canonical happy path:
```bash
curl -X POST http://localhost:8000/v1/users \
  -H 'Content-Type: application/json' \
  -d '{"email":"you@example.com","name":"You","password":"strong-password!"}'
```

---

## 3. The mental model (20 min)

Read [`docs/architecture.md`](architecture.md). Skim, then come back and read the canonical example:

```
src/app/domain/users/
  models.py       # SQLAlchemy ORM + Pydantic schemas
  repository.py   # DB access — methods take a session
  service.py      # business logic — takes a repo, raises domain errors
```

Then trace one request all the way through:

1. `src/app/main.py` — FastAPI app factory.
2. `src/app/api/v1/users.py` — `POST /v1/users` handler.
3. `src/app/api/deps.py` — how the service is injected.
4. `src/app/domain/users/service.py` — `UserService.create`.
5. `src/app/domain/users/repository.py` — `UserRepository.add`.
6. `src/app/domain/users/models.py` — the ORM model + schemas.

If you understand that path, you understand this codebase.

---

## 4. The test tiers (10 min)

Three tiers, each with its own purpose:

| Tier         | Speed | Hits real DB? | Use for                       |
| ------------ | ----- | ------------- | ----------------------------- |
| `unit`       | <1ms  | no            | Pure logic, mocked deps       |
| `integration`| ~10s  | yes           | Repos + API end-to-end        |
| `e2e`        | ~30s  | yes (running) | Full HTTP against live stack  |

Run them:
```bash
make test-unit         # fast feedback during dev
make test-integration  # before opening a PR
make test              # full suite (CI)
```

Read [`CLAUDE.md` §3](../CLAUDE.md#3-testing-requirements) for the full rules.

---

## 5. Working with Claude Code (10 min)

This repo is configured for AI-augmented development:

- **CLAUDE.md** — project memory loaded into every Claude Code session.
- **`.claude/commands/`** — slash commands (`/review`, `/test-all`, `/bootstrap`, …).
- **`.claude/skills/`** — auto-activated skills (Python review, security audit, …).
- **`.claude/agents/`** — sub-agents you can delegate work to.
- **`.claude/hooks/`** — lifecycle hooks (secret scan, autoformat).
- **`.mcp.json`** — Model Context Protocol servers (filesystem, postgres, github).

Your first session:

```
/test-all      # see what passes, what fails
/review main   # nothing to review yet, but try it
/bootstrap orders   # scaffold a new domain module
```

Customize for yourself: copy `.claude/settings.local.json.example` to `.claude/settings.local.json` (gitignored).

---

## 6. Your first task

Pick one:

- **[easy]** Add a `bio: str | None` field to the User model. Migration, model, schemas, tests.
- **[medium]** Add a `GET /v1/users?email=` filter. Repository, service, route, tests.
- **[harder]** Build a new domain module from `/bootstrap orders` and wire up CRUD.

For all of these:
1. Branch off `main`: `git checkout -b feat/<your-task>`.
2. Run `make format && make lint && make typecheck && make test` before pushing.
3. Open a PR. CI will run the same checks.

---

## 7. Where to ask

- **Architecture / patterns** — search `docs/`, then `docs/adr/`. If there's no ADR, raise it in your PR; we'll write one.
- **Stuck on tooling** — Slack #app-dev (or whatever your team uses).
- **Production / on-call** — read `docs/deployment.md`.

Welcome aboard.
