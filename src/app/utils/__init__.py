"""Pure helpers. No I/O. No logging. No config reads.

If a function in here grows an I/O dependency, it belongs in `core/` or
the relevant `domain/` package — not here.
"""

from __future__ import annotations
