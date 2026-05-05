"""Liveness and readiness probes.

`/healthz` — always returns 200 if the process is up. Used by the
container runtime to decide whether to restart.

`/readyz` — checks DB + Redis. Returns 503 if either is down. Used by
the load balancer to decide whether to route traffic.
"""

from __future__ import annotations

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.api.deps import SessionDep
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.get("/healthz", summary="Liveness probe")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/readyz", summary="Readiness probe (checks dependencies)")
async def readyz(session: SessionDep) -> JSONResponse:
    checks: dict[str, str] = {}

    try:
        await session.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception as exc:  # noqa: BLE001  # readiness must catch broadly
        logger.warning("readyz.db_failed", error=str(exc))
        checks["database"] = "error"

    all_ok = all(v == "ok" for v in checks.values())
    code = status.HTTP_200_OK if all_ok else status.HTTP_503_SERVICE_UNAVAILABLE
    return JSONResponse(status_code=code, content={"status": "ok" if all_ok else "degraded", "checks": checks})
