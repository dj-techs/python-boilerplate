# Architecture

## High-level shape

```
                    ┌──────────────────────────┐
HTTP requests ────► │  FastAPI (api/)          │
                    │  - routers, schemas       │
                    │  - middleware             │
                    └────────────┬─────────────┘
                                 │  primitives, Pydantic
                                 ▼
                    ┌──────────────────────────┐
                    │  Services (domain/)       │
                    │  - business logic         │
                    │  - raises domain errors   │
                    └────────────┬─────────────┘
                                 │  ORM models
                                 ▼
                    ┌──────────────────────────┐
                    │  Repositories (domain/)   │
                    │  - SQLAlchemy 2.0 async   │
                    └────────────┬─────────────┘
                                 │
                                 ▼
                    ┌──────────────────────────┐
                    │  Postgres / Redis (db/)   │
                    └──────────────────────────┘

                    Cross-cutting (core/): logging, exceptions, middleware, security
                    AI layer (agents/):    Anthropic SDK, tool registry, orchestrator
                    Async (workers/):      background jobs
```

## The dependency rule

**`api → domain → db`. Never the reverse.**

- `api/` knows about HTTP types (FastAPI requests/responses) and Pydantic schemas. It does not know about SQL.
- `domain/` knows about business rules and ORM models. It does not know HTTP existed.
- `db/` is just session plumbing. It does not know what a User is.
- `core/` is leaf-only — anything in `core/` may be imported by anyone, but `core/` imports nothing from the layers above.

A linter could enforce this — for now, code review does. Layer violations are a blocking review comment.

## Why three layers?

The point isn't dogma; it's testability. With this shape:

- Service code is unit-testable with a mocked repo (no DB).
- Repository code is integration-testable with a real DB (no HTTP).
- API code is integration-testable with the full stack (catches wiring bugs).

If you find yourself wanting to test the same thing at multiple layers, the responsibility is in the wrong place.

## Bounded contexts

Each context (`domain/users/`, `domain/billing/`, …) owns:

- Its database tables.
- Its service interface.
- Its router.

Cross-context calls go through service interfaces, not direct DB access. If two contexts share a table, that's a smell — extract the shared concept or split it.

## The agent layer

`src/app/agents/` is intentionally separate from `domain/`. Reason: agents are not bounded contexts; they are *capabilities* that operate over multiple contexts.

The orchestrator does not import from `domain/` directly. Instead, it accepts injected services or wraps them as tools (`tools.py`). This keeps the agent loop testable without spinning up the full domain layer.

See [`docs/agents.md`](agents.md) for the full design.

## Migrations

Alembic, async-aware (`alembic/env.py` uses the same async engine as runtime).

Every migration is reviewed against the safety rules in `.claude/skills/db-migrations/SKILL.md` — locks, batched backfills, multi-step renames.

## Observability

Three signals:
1. **Logs** — structlog, JSON in production, contextvars carry `request_id`.
2. **Traces** — OpenTelemetry, FastAPI auto-instrumentation + manual spans on service methods.
3. **Metrics** — exposed via OTel, scraped by Prometheus / Cloud Monitoring.

The middleware stamps `request_id` on every request and propagates it to logs and traces.

## Configuration

`pydantic-settings` reads from `.env` and process environment. Settings split by section (`DatabaseSettings`, `AnthropicSettings`, …) and composed onto a single `Settings` object cached with `lru_cache`.

Secrets are typed as `SecretStr` so `repr()` won't leak them in logs.

## Trade-offs and non-goals

- **No GraphQL.** REST + OpenAPI; if a use case needs GraphQL, build it next to the v1 router, don't replace.
- **No microservices.** This is a monolith. Split out services only when bounded contexts demand independent deploy cadences.
- **No ORM-free.** SQLAlchemy 2.0 is the only path to the DB. Raw SQL is allowed via `text()` with bound params for queries the ORM can't express well.
- **No CQRS.** If you need read replicas or separate command/query schemas, add them — but only when measured contention demands it.
