# Deployment runbook

## Targets

| Env          | URL                                   | Branch / tag   | Auto-deploy? |
| ------------ | ------------------------------------- | -------------- | ------------ |
| Development  | http://localhost:8000                  | (any)          | local only   |
| Staging      | https://staging.app.example.com        | `main`         | yes (on push)|
| Production   | https://app.example.com                | `release-*` tag| no — manual  |

Replace the URLs and rules with your team's reality before you ship.

---

## Prerequisites

Before any deploy:

- [ ] CI green on the commit you're deploying.
- [ ] Migrations reviewed (`/deploy` slash command runs the checks).
- [ ] On-call engineer notified (production only).
- [ ] Deploy window respects change-freeze policy.

---

## Procedure

### Staging (auto on push to `main`)

No manual steps. The CI pipeline:
1. Runs `make lint && make typecheck && make test`.
2. Builds and pushes the image to the registry.
3. Runs migrations (`alembic upgrade head`).
4. Updates the staging deployment to the new image.
5. Runs a smoke test against staging.

If any step fails, the deploy halts. Check the Actions tab.

### Production

Tag-based, manual.

```bash
# 1. Pre-flight checks (won't deploy — just reports)
/deploy production

# 2. Cut a release tag from main
git checkout main && git pull
git tag -a release-$(date +%Y%m%d-%H%M) -m "Release $(date +%Y-%m-%d)"
git push origin --tags

# 3. Watch the GitHub Actions deploy workflow
gh run watch
```

The workflow:
1. Re-runs the full test suite against the tagged commit.
2. Builds the production image.
3. Runs migrations against the production DB.
4. Performs a blue-green swap.
5. Smoke-tests the new instance before marking it healthy.

---

## Rollback

If something goes wrong post-deploy:

```bash
# 1. Identify the previous good tag
git tag --sort=-creatordate | head -5

# 2. Trigger the rollback workflow
gh workflow run rollback.yml -f tag=release-YYYYMMDD-HHMM
```

Rollback steps:
1. Swap traffic back to the previous deployment.
2. Mark the bad release as failed in tracking.
3. Run a smoke test on the rolled-back instance.

**Migrations:** rollback does NOT auto-revert migrations. If a migration is the problem, manually:

```bash
alembic downgrade -1   # roll back one revision
```

Most migrations should be backwards-compatible enough that rolling back the app without rolling back the DB is safe. If a migration is destructive (drops a column the previous app version reads), that's a deploy-process bug — block the merge next time.

---

## Common issues

### Migration timeout
Production DB has 50M+ rows. A naive `ALTER TABLE` will lock for minutes. See `.claude/skills/db-migrations/SKILL.md` for the multi-step pattern.

### Image too large
Image should be under 300MB. Check what's leaking from the builder stage into runtime — usually `uv` cache or build tools. The `.dockerignore` and multi-stage layout block most of this.

### Healthcheck failing
The app reports healthy at `/healthz`. The load balancer hits `/readyz` for routing. If `/readyz` fails:
- Check DB connection (logs will show `readyz.db_failed`).
- Check Redis connection.
- Check that `DATABASE_URL` and `REDIS_URL` env vars are set for the new pod/container.

---

## Required env vars

Set in your secret manager / orchestrator. See `.env.example` for the full list. The non-optional ones in production:

- `APP_ENV=production`
- `APP_SECRET_KEY` — at least 64 random bytes
- `DATABASE_URL`
- `REDIS_URL`
- `ANTHROPIC_API_KEY` (only if `FEATURE_AGENTS_ENABLED=true`)
- `OTEL_EXPORTER_OTLP_ENDPOINT`

Missing required vars → app fails on startup (Pydantic raises). That's by design.

---

## Observability

After every deploy, glance at:

- **Error rate** — should be flat or lower. Spike = roll back.
- **p95 latency** — should not jump more than 20%.
- **DB pool saturation** — if pool checkouts queue, app is stuck.
- **Cost dashboard** — agent token spend; new deploys can leak through bad caching.

Dashboards: link to your team's Grafana / Datadog here.
