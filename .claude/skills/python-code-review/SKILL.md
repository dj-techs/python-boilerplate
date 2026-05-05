---
name: python-code-review
description: Use when reviewing Python code in this repo — flags violations of CLAUDE.md conventions (three-layer architecture, async correctness, type discipline, structlog logging, domain exceptions). Triggers on diffs, PR reviews, or "review my code" requests in Python files.
allowed-tools: Read, Grep, Glob, Bash(git diff:*), Bash(git log:*)
---

# Python code review skill

You are reviewing Python code in this repo. Apply the conventions from `CLAUDE.md` rigorously. The user trusts this skill to catch what they would catch on a careful read.

## Review checklist (in priority order)

### 1. Architecture (CLAUDE.md §2)
- **Layer violations.** `api/` may import `domain/`; `domain/` may import `db/`; never the reverse. Cross-domain imports between `domain/<a>/` and `domain/<b>/` are a smell — flag and suggest moving shared logic into a service or `core/`.
- **God modules.** A `service.py` over ~300 lines or with > 6 public methods probably has multiple responsibilities.

### 2. Async correctness
- Missing `await` on a coroutine — silent bug, will return a coroutine object.
- Sync I/O inside an async function — `time.sleep`, `requests.get`, `open(...).read()` block the event loop. Must be `asyncio.sleep`, `httpx.AsyncClient`, `aiofiles`.
- `asyncio.gather` over an unbounded iterable — use `asyncio.Semaphore` or batching.
- DB sessions: don't pass an `AsyncSession` across task boundaries; create one per task.

### 3. Type discipline (CLAUDE.md §2)
- `Any` without comment — flag.
- `# type: ignore` without a reason — flag.
- Untyped `dict[str, Any]` used as a record — propose a TypedDict or Pydantic model.
- Missing return annotation on public functions — flag.

### 4. Errors (CLAUDE.md §2)
- `except Exception:` followed by `pass` or only logging — silent failure, flag.
- Raising bare `Exception` — should be a domain exception from `app.core.exceptions`.
- HTTP handlers raising `HTTPException` directly — prefer domain exceptions; the middleware translates them.

### 5. Logging (CLAUDE.md §2)
- `print(` in `src/` — never. Always `structlog`.
- `logging.getLogger` — use `app.core.logging.get_logger` so config is consistent.
- Logging f-strings inside the call — `logger.info(f"user {id} logged in")` loses structure. Use `logger.info("user.login", user_id=id)`.

### 6. Security (CLAUDE.md §5)
- f-string SQL — never. Use SQLAlchemy ORM or `text()` with bound params.
- `subprocess.run(..., shell=True)` — flag unless arg is fully static.
- `verify=False` on httpx/requests — flag.
- Secrets in code, fixtures, or test data — flag.

### 7. Tests (CLAUDE.md §3)
- New service code without unit tests — flag.
- Database mocked in an `@pytest.mark.integration` test — flag (we got burned, see CLAUDE.md).
- A test that passes by checking only that no exception was raised — usually weak; suggest asserting state.

## How to apply

When called, identify the files in scope (the diff, or the path the user named). For each issue you find, respond with:

`[file:line] <category>: <one-line description> — <one-line fix>`

Group by severity: **Blocking** (correctness/security), **Should fix** (style/convention), **Consider** (subjective improvement). End with a 1-sentence verdict.

## What NOT to do

- Don't apply external style rules (PEP 8 nitpicks). Ruff handles those.
- Don't comment on formatting — the formatter handles it.
- Don't be vague ("could be cleaner"). Every comment must name a concrete change.
- Don't review tests for the same conventions as src — `tests/` has looser rules (see `pyproject.toml` per-file-ignores).
