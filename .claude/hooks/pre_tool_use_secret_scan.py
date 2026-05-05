#!/usr/bin/env python3
"""PreToolUse hook — block writes that contain obvious secrets.

Runs before every Write/Edit. Reads the tool input from stdin (JSON), scans
the new content for high-confidence secret patterns, and exits non-zero with
a message if anything matches. Exit 0 = allow, non-zero = block.

Patterns are intentionally narrow to keep false-positive rate low — the
authoritative scanner is `gitleaks` in pre-commit. This hook catches the
obvious cases at write-time so you get instant feedback.
"""

from __future__ import annotations

import json
import re
import sys

# (name, regex). Keep these specific — false positives erode trust in the hook.
PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("AWS access key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("AWS secret key", re.compile(r"(?i)aws_secret_access_key\s*[=:]\s*['\"]?[A-Za-z0-9/+=]{40}['\"]?")),
    ("Anthropic API key", re.compile(r"sk-ant-[a-zA-Z0-9_-]{20,}")),
    ("OpenAI API key", re.compile(r"sk-(?:proj-)?[a-zA-Z0-9_-]{32,}")),
    ("GitHub token", re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}")),
    ("Google API key", re.compile(r"AIza[0-9A-Za-z_-]{35}")),
    ("Slack token", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
    ("Stripe key", re.compile(r"sk_(?:live|test)_[A-Za-z0-9]{24,}")),
    ("Private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("JWT", re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("Generic password assignment", re.compile(r"(?i)(?:password|passwd|pwd)\s*=\s*['\"][^'\"]{8,}['\"]")),
]


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        return 0  # don't block on malformed input — let the tool run

    tool_input = payload.get("tool_input", {})
    # Write tool: content is in `content`. Edit tool: in `new_string`.
    content = tool_input.get("content") or tool_input.get("new_string") or ""
    file_path = tool_input.get("file_path", "<unknown>")

    # Skip files where placeholder secret-like strings are expected:
    #   - .env.example  (template)
    #   - tests/        (fixtures use kwargs like password="...")
    # The authoritative scanner for real secrets is gitleaks in pre-commit.
    norm = file_path.replace("\\", "/")
    if norm.endswith(".env.example") or "/tests/" in norm:
        return 0

    findings: list[str] = []
    for name, pattern in PATTERNS:
        if pattern.search(content):
            findings.append(name)

    if findings:
        print(
            f"BLOCKED: secret pattern detected in {file_path}: "
            f"{', '.join(findings)}. "
            f"If this is a false positive, edit "
            f".claude/hooks/pre_tool_use_secret_scan.py.",
            file=sys.stderr,
        )
        return 2  # non-zero exit blocks the tool call

    return 0


if __name__ == "__main__":
    sys.exit(main())
