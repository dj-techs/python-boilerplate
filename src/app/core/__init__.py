"""Cross-cutting infrastructure: logging, exceptions, middleware, security.

This package is leaf-only — it must not import from `api/`, `domain/`, or `db/`.
"""

from __future__ import annotations
