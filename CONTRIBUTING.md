# Contributing

Welcome. This guide is the short version of [`docs/onboarding.md`](docs/onboarding.md) — read that first if you're new to the codebase.

## Workflow

1. Branch off `main`: `git checkout -b feat/<short-description>`.
2. Make your change. Keep PRs small and focused.
3. Run the quality gate locally before pushing:
   ```bash
   make format && make lint && make typecheck && make test
   ```
   Or in Claude Code: `/test-all`.
4. Open a PR. Fill in the template. Link the issue.
5. Address review. Squash-merge.

## Conventions

The full conventions live in [`CLAUDE.md`](CLAUDE.md). Quick highlights:

- **Python 3.12+** with `from __future__ import annotations` at the top of every module.
- **Type hints** mandatory. `mypy --strict` runs in CI.
- **Three-layer architecture**: `api → domain → db`. No upward imports.
- **Errors** raise domain exceptions from `app.core.exceptions`. The middleware translates to HTTP.
- **Logs** via `structlog`. Never `print`, never stdlib `logging`.
- **Conventional Commits** for commit messages: `<type>(<scope>): <summary>`.
- **Branch names**: `<type>/<short-desc>` where type ∈ `{feat, fix, chore, docs, refactor}`.

## Tests

Three tiers — pick the right one:

| Tier         | Mark with                  | Use for                          |
| ------------ | -------------------------- | -------------------------------- |
| `unit`       | `@pytest.mark.unit`        | Pure logic, mocked deps          |
| `integration`| `@pytest.mark.integration` | Real DB; needs `make docker-up`  |
| `e2e`        | `@pytest.mark.e2e`         | Full stack; needs running app    |

Coverage floor is **80%** (enforced by `pytest`). Don't lower it.

**Do not mock the database in integration tests.** See `CLAUDE.md` §3 for the painful incident behind this rule.

## Adding a new domain module

In Claude Code:
```
/bootstrap <module-name>
```

Or follow the manual steps in `CLAUDE.md` §7.

## Migrations

Read [`.claude/skills/db-migrations/SKILL.md`](.claude/skills/db-migrations/SKILL.md) before any DDL change. Production DB safety matters.

After autogenerating a migration, **inspect it** before applying:
```bash
make migrate
```

## Security

- Never commit secrets. The `pre-commit` and the `.claude/hooks/pre_tool_use_secret_scan.py` hooks block this, but they're a safety net — don't rely on them.
- Run `/security-scan` on any change touching auth, payments, or external HTTP.
- Report vulnerabilities privately via `security@example.com` (replace with your org's address) — don't open a public issue.

## Architecture decisions

For non-trivial design choices, add an ADR in `docs/adr/`. Use ADR `0001` as the template. ADRs are immutable once accepted — supersede with a new one rather than editing.

## Working with Claude Code

This repo is configured for an AI-augmented workflow. Personal Claude settings go in `.claude/settings.local.json` (gitignored — copy from `.claude/settings.local.json.example`).

If you find yourself retyping the same prompt twice, it's probably worth a slash command in `.claude/commands/` or a skill in `.claude/skills/`.

## Code of conduct

Be kind. Critique code, not people. If something feels off in a review, ask — don't escalate.
