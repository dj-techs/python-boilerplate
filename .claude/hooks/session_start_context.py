#!/usr/bin/env python3
"""SessionStart hook — surface useful context at the top of every session.

Prints a short status block to stdout (which Claude Code attaches to the
session). Goal: give the model immediate awareness of the working state
without forcing the user to ask.

Kept intentionally small — under ~30 lines of output. Anything bigger
belongs in CLAUDE.md.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def run(cmd: list[str], cwd: Path) -> str:
    try:
        out = subprocess.run(
            cmd, cwd=cwd, capture_output=True, text=True, timeout=5, check=False
        )
        return out.stdout.strip()
    except (subprocess.TimeoutExpired, OSError):
        return ""


def main() -> int:
    repo = Path(__file__).resolve().parents[2]

    branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], repo) or "(no git)"
    status = run(["git", "status", "--porcelain"], repo)
    changed = len(status.splitlines()) if status else 0
    last_commit = run(["git", "log", "-1", "--pretty=%s (%cr)"], repo) or "(no commits)"

    has_env = (repo / ".env").exists()
    has_venv = (repo / ".venv").exists()

    lines = [
        "# Session context",
        f"- Branch: `{branch}`",
        f"- Uncommitted changes: {changed} file(s)",
        f"- Last commit: {last_commit}",
        f"- `.env` present: {'yes' if has_env else 'no — copy .env.example'}",
        f"- `.venv` present: {'yes' if has_venv else 'no — run `make dev`'}",
    ]
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
