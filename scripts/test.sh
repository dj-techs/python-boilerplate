#!/usr/bin/env bash
# Run the full test suite. Used by CI.
set -euo pipefail
cd "$(dirname "$0")/.."

TIER="${1:-all}"

case "$TIER" in
  unit)        uv run pytest -m unit ;;
  integration) uv run pytest -m integration ;;
  e2e)         RUN_E2E=1 uv run pytest -m e2e ;;
  all)         uv run pytest ;;
  *) echo "Usage: $0 [unit|integration|e2e|all]"; exit 2 ;;
esac
