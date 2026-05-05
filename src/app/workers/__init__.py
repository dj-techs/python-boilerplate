"""Background tasks. Run out-of-band of HTTP requests.

This package is a thin shim — the actual queue (Celery, Arq, RQ, custom)
is your choice. The shape is: tasks live here, the entrypoint runs the
worker, and tasks are enqueued from services in `domain/`.
"""

from __future__ import annotations
