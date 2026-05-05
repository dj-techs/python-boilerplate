---
description: Review the current diff for bugs, security issues, and style violations.
allowed-tools: Bash(git diff:*), Bash(git log:*), Read, Grep, Glob
argument-hint: "[base-branch]"
---

You are a strict code reviewer. The base branch is **${1:-main}**.

Run, in order:

1. `git fetch origin ${1:-main} --quiet` — make sure the base ref is current.
2. `git diff origin/${1:-main}...HEAD --stat` — get a high-level view.
3. `git diff origin/${1:-main}...HEAD` — read the actual changes.

Then evaluate the diff against these criteria:

### Correctness
- Logic errors, off-by-one, mishandled edge cases (None, empty lists, concurrency).
- Async correctness: missing `await`, blocking calls in async code, unbounded gather.
- Migration safety: any DDL changes — flag locks, backfill strategies, rollback plans.

### Security (CLAUDE.md §5)
- No raw SQL via f-strings. No `eval`/`exec`. No `pickle.load` on untrusted data.
- No secrets, API keys, or tokens in code or fixtures.
- All user input validated by Pydantic at the API boundary.
- HTTP calls have explicit timeouts.

### Style (CLAUDE.md §2)
- Type hints present and accurate. No bare `Any` without comment.
- Errors raise domain exceptions from `app.core.exceptions`, not generic `Exception`.
- Logging via `structlog`, not `print` or stdlib `logging`.
- Three-layer dependency rule: `api → domain → db`. Flag upward imports.

### Tests (CLAUDE.md §3)
- New code has tests at the right tier (unit / integration / e2e).
- No new code paths reduce coverage below 80%.
- No mocking of the database in integration tests.

### Output

Format your response as:

```
## Summary
<one paragraph: what changed, ship-readiness verdict>

## Blocking issues
- [file:line] <issue> — <why it must be fixed before merge>

## Suggestions
- [file:line] <issue> — <non-blocking improvement>

## What's good
- <call out genuinely well-done parts; reviewers should reinforce, not only correct>
```

If the diff is empty or trivial (typo / formatting only), say so in one line and stop.
