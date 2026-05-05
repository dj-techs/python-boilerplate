---
description: Run pre-deploy checks (migrations, env vars, smoke test). Does NOT actually deploy.
allowed-tools: Bash(make:*), Bash(uv:*), Bash(alembic:*), Bash(docker:*), Bash(git status), Bash(git log:*), Read
argument-hint: "[env]"
---

Run pre-deploy validation for environment **${1:-staging}**. **Do not push or deploy** — this command only verifies readiness and reports.

### Checks

1. **Clean tree** — `git status --porcelain`. If output is non-empty, stop and tell the user to commit or stash.
2. **On a tagged or merged commit** — confirm we're on `main` or a release tag. Anything else, warn the user.
3. **Migrations align** — `uv run alembic check`. If pending migrations exist, list them.
4. **Env vars present** — read `.env.example`, verify each non-comment KEY exists in the target env (look at `${1}.env` if it exists, else just list what must be set).
5. **Image builds** — `docker build -t app:preflight .` (only if `--build` was passed; otherwise skip).
6. **Smoke test** — `make test-unit` to confirm the unit tier is green at this commit.

### Output

```
## Pre-deploy report — ${1:-staging}

| Check             | Status | Notes |
| ----------------- | ------ | ----- |
| Clean working tree |       |       |
| On main/tag        |       |       |
| Migrations aligned |       |       |
| Env vars complete  |       |       |
| Unit tests green   |       |       |

## Blockers
<must-fix before deploy>

## Migrations to apply
<list, in order>

## Recommendation
<go / no-go / fix X first>
```

If the user follows up with "deploy", **do not deploy yourself** — show them the exact command(s) to run and ask for confirmation.
