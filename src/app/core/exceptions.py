"""Domain exceptions and the FastAPI handler that translates them to HTTP.

Convention (CLAUDE.md §2):
    - Service / repository code raises a domain exception from this module.
    - Routers DO NOT translate them — the registered handler does that
      uniformly across the API.
    - Never raise `HTTPException` from `domain/` — keeps the layer pure.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from fastapi.responses import JSONResponse
from starlette import status

if TYPE_CHECKING:
    from fastapi import FastAPI, Request


class AppError(Exception):
    """Base for all domain exceptions. Maps to HTTP 500 by default."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "internal_error"
    title: str = "Internal server error"

    def __init__(self, detail: str | None = None, **extras: Any) -> None:
        super().__init__(detail or self.title)
        self.detail = detail or self.title
        self.extras = extras


class NotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "not_found"
    title = "Resource not found"


class ConflictError(AppError):
    status_code = status.HTTP_409_CONFLICT
    error_code = "conflict"
    title = "Conflict"


class ValidationError(AppError):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    error_code = "validation_error"
    title = "Validation failed"


class UnauthorizedError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "unauthorized"
    title = "Authentication required"


class ForbiddenError(AppError):
    status_code = status.HTTP_403_FORBIDDEN
    error_code = "forbidden"
    title = "Forbidden"


class RateLimitError(AppError):
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    error_code = "rate_limited"
    title = "Rate limit exceeded"


class DependencyError(AppError):
    """An upstream dependency (DB, Redis, external API) is unavailable."""

    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    error_code = "dependency_unavailable"
    title = "Service temporarily unavailable"


def _problem_response(request: Request, exc: AppError) -> JSONResponse:
    """Build an RFC 7807-style problem-details response."""
    body: dict[str, Any] = {
        "type": f"https://app.example.com/errors/{exc.error_code}",
        "title": exc.title,
        "status": exc.status_code,
        "detail": exc.detail,
        "instance": str(request.url.path),
    }
    request_id = request.headers.get("x-request-id") or getattr(
        request.state, "request_id", None
    )
    if request_id:
        body["request_id"] = request_id
    if exc.extras:
        body["extras"] = exc.extras
    return JSONResponse(status_code=exc.status_code, content=body)


def register_exception_handlers(app: FastAPI) -> None:
    """Wire up handlers on the FastAPI app. Call once at startup."""

    @app.exception_handler(AppError)
    async def _handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        return _problem_response(request, exc)
