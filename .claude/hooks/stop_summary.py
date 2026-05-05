#!/usr/bin/env python3
"""Stop hook — write a one-line summary of the session to .claude/logs/.

Helpful for: rebuilding context after `/clear`, scanning what you worked
on yesterday, post-incident review. Logs are gitignored.

Format: appends a JSON line to .claude/logs/session-summaries.ndjson.
"""

from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
from pathlib import Path


def run(cmd: list[str], cwd: Path) -> str:
    try:
        return subprocess.run(
            cmd, cwd=cwd, capture_output=True, text=True, timeout=5, check=False
        ).stdout.strip()
    except (subprocess.TimeoutExpired, OSError):
        return ""


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        payload = {}

    repo = Path(__file__).resolve().parents[2]
    log_dir = repo / ".claude" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], repo) or ""
    status = run(["git", "status", "--porcelain"], repo)
    changed_files = [line[3:] for line in status.splitlines()] if status else []

    record = {
        "ts": dt.datetime.now(dt.timezone.utc).isoformat(),
        "branch": branch,
        "changed_files": changed_files[:20],  # cap
        "session_id": payload.get("session_id", ""),
        "stop_reason": payload.get("stop_reason", ""),
    }

    with (log_dir / "session-summaries.ndjson").open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
