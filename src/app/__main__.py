"""CLI entrypoint: `python -m app` or `app` (after pip install)."""

from __future__ import annotations

import uvicorn

from app.config import settings


def main() -> None:
    """Launch the API with uvicorn, reading host/port/workers from settings."""
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        workers=settings.workers,
        reload=settings.env == "development",
        log_config=None,  # structlog handles logging — see app.core.logging
        access_log=False,  # we log requests via middleware, not uvicorn
    )


if __name__ == "__main__":
    main()
