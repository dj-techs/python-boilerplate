# syntax=docker/dockerfile:1.7
# =============================================================================
# Multi-stage Dockerfile for the `app` service.
#
# Stages:
#   builder  — compiles deps with uv into a virtualenv at /opt/venv.
#   runtime  — slim image; copies the venv and application code.
#
# Conventions:
#   - Pin base by digest (replace the placeholder when you adopt this).
#   - Run as non-root (uid 1001).
#   - No build tools in runtime; no app secrets baked into any layer.
# =============================================================================

ARG PYTHON_VERSION=3.12-slim-bookworm

# ----- builder -----
FROM python:${PYTHON_VERSION} AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv

# uv from official image — pinned via tag.
COPY --from=ghcr.io/astral-sh/uv:0.5.8 /uv /uvx /usr/local/bin/

WORKDIR /build

# Resolve dependencies first — caches separately from app code.
COPY pyproject.toml ./
COPY uv.lock* ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev || \
    uv sync --no-install-project --no-dev

# Copy source and install the package itself.
COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev || uv sync --no-dev


# ----- runtime -----
FROM python:${PYTHON_VERSION} AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH=/opt/venv/bin:$PATH \
    APP_ENV=production \
    APP_PORT=8000

# Non-root user (uid 1001).
RUN groupadd --system --gid 1001 app \
 && useradd  --system --uid 1001 --gid app --create-home --shell /usr/sbin/nologin app

# Minimal runtime deps. tini for proper signal handling.
RUN apt-get update \
 && apt-get install -y --no-install-recommends tini ca-certificates \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Bring in the resolved venv and the application code.
COPY --from=builder --chown=app:app /opt/venv /opt/venv
COPY --from=builder --chown=app:app /build/src /app/src
COPY --chown=app:app alembic.ini /app/alembic.ini
COPY --chown=app:app alembic /app/alembic

USER app

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request,sys; \
    sys.exit(0) if urllib.request.urlopen('http://127.0.0.1:8000/v1/healthz', timeout=2).status == 200 else sys.exit(1)"

ENTRYPOINT ["tini", "--"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
