---
description: Run lint + typecheck + the full test suite, then summarize failures.
allowed-tools: Bash(make:*), Bash(uv:*), Bash(ruff:*), Bash(mypy:*), Bash(pytest:*), Read
---

Run the full quality gate and report results to the user. **Do not modify any code** — your job here is to report, not fix.

Run these in order, capturing exit codes and key output:

1. `make lint` — ruff
2. `make typecheck` — mypy strict
3. `make test` — pytest with coverage

For each step:
- If it passes, note the duration and any warnings.
- If it fails, capture the **first 5 failures** with file:line and a 1-line cause. Don't dump the full traceback.

### Output

```
## Quality gate

| Step       | Status | Duration | Notes |
| ---------- | ------ | -------- | ----- |
| Lint       | ✓ / ✗  |          |       |
| Typecheck  | ✓ / ✗  |          |       |
| Tests      | ✓ / ✗  |          | n passed, n failed, X% coverage |

## Failures
<grouped by step, file:line + 1-line cause>

## Recommendation
<next step: which failure to fix first, or "ship it">
```

If the user follows up with "fix it", THEN start editing — but only after they ask.
