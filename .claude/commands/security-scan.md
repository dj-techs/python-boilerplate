---
description: Run security scans (bandit via ruff S, gitleaks, dep audit) and report findings.
allowed-tools: Bash(uv:*), Bash(ruff:*), Bash(gitleaks:*), Bash(pip-audit:*), Read, Grep
---

Run a focused security scan and report findings. **Do not auto-fix.**

### Steps

1. **Static analysis** — `uv run ruff check --select S src tests` (bandit rules).
2. **Secret scan** — `gitleaks detect --no-banner --redact` (works on the working tree).
3. **Dependency audit** — `uv run pip-audit` if available, else `uv pip list --outdated` plus a grep for known-bad versions.
4. **Manual sweep** — `Grep` for these patterns and report any hits in `src/`:
   - `eval\(`, `exec\(`, `pickle\.load`
   - `shell=True`
   - `verify=False` (in requests/httpx)
   - SQL via f-strings — `f".*SELECT|f".*INSERT|f".*UPDATE|f".*DELETE`
   - `subprocess\.(run|call|Popen)` — verify shell=False and arg list usage

### Output

```
## Security scan summary

| Scan        | Findings | Severity |
| ----------- | -------- | -------- |
| Static (S)  |          |          |
| Secrets     |          |          |
| Deps        |          |          |
| Manual      |          |          |

## Critical
<file:line — issue — recommended fix>

## Warnings
<…>

## Notes
<false positives the user should know about>
```
