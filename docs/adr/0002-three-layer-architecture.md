# 2. Three-layer architecture (api / domain / db)

Date: 2026-04-30
Status: Accepted

## Context

A growing FastAPI service can degrade quickly into "everything imports
everything." Once it does, testing requires spinning up the whole stack,
and changes ripple unpredictably.

We need a discipline that:
- Keeps business logic testable without HTTP or a database.
- Keeps the database layer swappable (or at least mockable for unit
  tests).
- Doesn't introduce so much abstraction that simple changes become a
  multi-file dance.

## Decision

Three layers, with a strict dependency direction:

```
api → domain → db        core (leaf-only)
```

- **api/** — FastAPI routers, request/response Pydantic schemas, auth
  deps, middleware. Knows HTTP. Does not know SQL.
- **domain/** — Business logic, ORM models, repositories. Organized by
  bounded context (`users/`, `billing/`, …). Knows about the database
  via SQLAlchemy. Does not know HTTP exists.
- **db/** — Session factory, base model, naming conventions. Just
  plumbing.
- **core/** — Cross-cutting infra (logging, exceptions, security,
  middleware). Imported by anyone; imports nothing from above.

Each domain context has the same shape:
```
domain/<context>/
  models.py       # SQLAlchemy ORM + Pydantic I/O schemas
  repository.py   # DB access; methods take a session
  service.py      # business logic; takes a repo
```

## Consequences

**Easier:**
- Unit-test a service with a mocked repo (no DB).
- Integration-test a repo with a real DB (no HTTP).
- Onboarding: every module looks the same.
- Code review: layer violations are mechanically detectable.

**Harder:**
- Trivial endpoints (e.g., proxying a value through to a single ORM
  query) need 3 files. Accepted as a tax for consistency.
- Tempting cross-context shortcuts (`from app.domain.users import ...`
  inside `domain/billing/service.py`) require explicit thought.

**Impossible:**
- Business logic in routers. We catch it in review.

## Alternatives considered

- **Two layers (api + db).** Tried in a previous service. Business logic
  ended up in routers, then routers imported each other, then the
  service was un-testable. Three layers, with the discipline, is worth
  the file count.
- **Hexagonal / ports-and-adapters.** Tempting for the testability
  argument, but the indirection (interfaces, adapters, DI containers) is
  more than we need at this scale.
- **DDD aggregates with a unit-of-work.** Overkill for our domain. We
  may revisit if cross-aggregate transactions become a real pain point.
