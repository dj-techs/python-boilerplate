---
description: Scaffold a new domain module following the canonical users/ pattern.
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(make:*)
argument-hint: "<module-name>"
---

Scaffold a new domain module named **${1}**.

If `$1` is missing or contains non-snake_case characters, stop and ask the user for a valid module name. Module names must be lowercase, singular nouns: `user`, `billing`, `subscription` — not `Users` or `billings`.

### Steps

1. **Read the canonical example** at `src/app/domain/users/` so the new module matches its shape exactly. Pay attention to: imports, class naming, repository pattern, service signatures, error handling.

2. **Generate** these files (mirroring the users module):
   - `src/app/domain/${1}/__init__.py`
   - `src/app/domain/${1}/models.py` — SQLAlchemy ORM model + Pydantic schemas
   - `src/app/domain/${1}/repository.py` — DB access; methods take a session
   - `src/app/domain/${1}/service.py` — business logic; takes a repository
   - `src/app/api/v1/${1}.py` — FastAPI router with CRUD endpoints
   - `tests/unit/domain/${1}/test_service.py` — service unit tests with mocked repo
   - `tests/integration/api/test_${1}_api.py` — API integration tests

3. **Wire up the router** in `src/app/api/v1/router.py` — add `from . import ${1}` and `router.include_router(${1}.router)`.

4. **Tell the user** what to do next:
   - Edit `models.py` to define their fields.
   - Run `make migrate` (autogenerate Alembic revision) and **inspect the generated SQL before applying**.
   - Implement service methods.
   - Add an ADR in `docs/adr/` if the new context introduces architectural decisions.

### Constraints

- Don't invent new patterns. Mirror `users/` exactly. If something feels missing, the user will tell you.
- Don't add fields beyond `id`, `created_at`, `updated_at` to the model — let the user define the domain.
- Don't run `make migrate` yourself; the user must review the generated migration.
