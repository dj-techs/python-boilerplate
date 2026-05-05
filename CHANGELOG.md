# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-04-30

### Added
- Initial boilerplate scaffold:
  - Three-layer FastAPI service (`api → domain → db`).
  - Canonical `users` domain module with CRUD, auth helpers, and tests.
  - Async SQLAlchemy 2.0 + Alembic, with naming conventions.
  - Multi-agent orchestrator on the Anthropic SDK with bounded loops,
    JSON-schema-validated tool calls, and prompt caching.
  - structlog + OpenTelemetry observability hooks.
- Claude Code integration:
  - 8 slash commands (`/review`, `/test-all`, `/bootstrap`, `/refactor`,
    `/document`, `/security-scan`, `/deploy`, `/benchmark`).
  - 6 auto-activating skills (Python review, security audit, agent
    design, DB migrations, API design, test writing).
  - 6 sub-agents (code-reviewer, test-writer, security-auditor,
    devops-sre, data-engineer, docs-writer).
  - 4 lifecycle hooks (write-time secret scan, post-write autoformat,
    session-start context stamp, stop-time session summary).
  - Plugin manifest for redistributing the toolkit.
  - MCP servers: filesystem, postgres (read-only), github, fetch, memory.
- DevOps:
  - Multi-stage Dockerfile (non-root, healthchecked, slim runtime).
  - `docker-compose.yml` for local stack (postgres + redis + app).
  - GitHub Actions: CI (lint, typecheck, test, security, build), deploy,
    Claude PR review.
  - Pre-commit hooks (ruff, mypy, gitleaks).
- Documentation:
  - README, CLAUDE.md, onboarding, architecture, agents, deployment,
    api-reference.
  - Three starter ADRs (record decisions, three-layer architecture,
    Claude Code as team tool).

[Unreleased]: https://github.com/your-org/python-boilerplate/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/your-org/python-boilerplate/releases/tag/v0.1.0
