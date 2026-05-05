#!/usr/bin/env python3
"""PostToolUse hook — auto-format Python files after Write/Edit.

Reads tool input from stdin (JSON). If the file path is a Python file under
src/ or tests/, runs `ruff format` on it. Silent on success; prints to stderr
on failure but exits 0 so it never blocks.

Skipped when:
- File isn't a .py file.
- Path is outside src/ or tests/ (we don't reformat scripts/ or hooks/ to
  avoid touching files the user is iterating on).
- ruff is not installed (e.g., before `make install`).
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        return 0

    tool_input = payload.get("tool_input", {})
    file_path = tool_input.get("file_path", "")
    if not file_path.endswith(".py"):
        return 0

    p = Path(file_path).resolve()
    parts = p.parts
    if not any(seg in parts for seg in ("src", "tests")):
        return 0

    if shutil.which("ruff") is None:
        return 0  # ruff not installed yet — don't fail the tool call

    try:
        subprocess.run(
            ["ruff", "format", "--quiet", str(p)],
            check=False,
            timeout=15,
            capture_output=True,
        )
        subprocess.run(
            ["ruff", "check", "--fix", "--quiet", str(p)],
            check=False,
            timeout=15,
            capture_output=True,
        )
    except (subprocess.TimeoutExpired, OSError) as e:
        print(f"post_tool_use_format: skipped ({e})", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())
