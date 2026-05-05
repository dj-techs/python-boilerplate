#!/usr/bin/env bash
# First-time setup. Idempotent — safe to re-run.
set -euo pipefail

cd "$(dirname "$0")/.."

# 1. Verify required tools
need() {
  command -v "$1" >/dev/null 2>&1 || { echo "ERROR: '$1' not found. Install it first."; exit 1; }
}
need python
need uv
need docker

# 2. Python version check
PY_VERSION=$(python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
if [[ "$PY_VERSION" < "3.12" ]]; then
  echo "ERROR: Python 3.12+ required, found $PY_VERSION"
  exit 1
fi

# 3. Install deps
echo "==> Installing dependencies with uv..."
uv sync --all-extras

# 4. Bootstrap .env
if [[ ! -f .env ]]; then
  echo "==> Creating .env from .env.example..."
  cp .env.example .env
  echo "    Edit .env to set ANTHROPIC_API_KEY and any other secrets."
fi

# 5. Pre-commit
echo "==> Installing pre-commit hooks..."
uv run pre-commit install

# 6. Claude Code local settings
if [[ ! -f .claude/settings.local.json ]] && [[ -f .claude/settings.local.json.example ]]; then
  echo "==> Creating .claude/settings.local.json from example..."
  cp .claude/settings.local.json.example .claude/settings.local.json
fi

cat <<EOF

Setup complete. Next:
  1. Edit .env (set ANTHROPIC_API_KEY at minimum)
  2. make docker-up     # start postgres + redis
  3. make migrate       # apply migrations
  4. make run           # start the API on :8000

Or just: make dev && make docker-up && make migrate && make run
EOF
