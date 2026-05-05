"""FastAPI app factory.

The ASGI entrypoint is the module-level `app` (so uvicorn can find it).
Use `create_app()` in tests to get a fresh instance with overrides.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api.v1.router import router as v1_router
from app.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.core.middleware import RequestContextMiddleware

if TYPE_CHECKING:
    from collections.abc import AsyncIterator

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Startup / shutdown hooks. Wire up DB pools, redis, telemetry here."""
    configure_logging(level=settings.log_level, env=settings.env)
    logger.info("app.startup", version=__version__, env=settings.env)
    try:
        yield
    finally:
        logger.info("app.shutdown")


def create_app() -> FastAPI:
    """Build a FastAPI instance. Tests can call this to get an isolated app."""
    app = FastAPI(
        title="app",
        version=__version__,
        docs_url="/docs" if settings.env != "production" else None,
        redoc_url="/redoc" if settings.env != "production" else None,
        openapi_url="/openapi.json" if settings.env != "production" else None,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestContextMiddleware)

    register_exception_handlers(app)

    app.include_router(v1_router, prefix="/v1")

    return app


app = create_app()
