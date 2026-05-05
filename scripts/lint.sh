#!/usr/bin/env bash
# Run lint + typecheck. Used by CI and pre-push.
set -euo pipefail
cd "$(dirname "$0")/.."

uv run ruff check src tests
uv run ruff format --check src tests
uv run mypy src tests
