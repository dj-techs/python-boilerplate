"""Application settings loaded from environment via pydantic-settings.

Conventions:
    - One settings class per concern (App, Database, Redis, Anthropic, …)
      composed onto a single `Settings` object.
    - All env vars are uppercase with the section prefix.
    - Defaults are *only* for non-secret development values. Secrets must
      not have defaults — missing them should raise on startup.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

Environment = Literal["development", "staging", "production"]


class _Base(BaseSettings):
    """Shared config for every settings section."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )


class DatabaseSettings(_Base):
    model_config = SettingsConfigDict(env_prefix="DATABASE_", env_file=".env", extra="ignore")

    url: str = "postgresql+asyncpg://app:app@localhost:5432/app"
    pool_size: int = 10
    max_overflow: int = 20
    echo: bool = False


class RedisSettings(_Base):
    model_config = SettingsConfigDict(env_prefix="REDIS_", env_file=".env", extra="ignore")

    url: str = "redis://localhost:6379/0"


class AnthropicSettings(_Base):
    model_config = SettingsConfigDict(env_prefix="ANTHROPIC_", env_file=".env", extra="ignore")

    api_key: SecretStr | None = None
    model: str = "claude-sonnet-4-6"
    max_tokens: int = 8192


class ObservabilitySettings(_Base):
    model_config = SettingsConfigDict(env_prefix="OTEL_", env_file=".env", extra="ignore")

    service_name: str = "app"
    exporter_otlp_endpoint: str | None = None


class Settings(_Base):
    """Top-level settings — composed from sub-sections."""

    model_config = SettingsConfigDict(env_prefix="APP_", env_file=".env", extra="ignore")

    env: Environment = "development"
    debug: bool = False
    log_level: str = "INFO"
    host: str = "0.0.0.0"  # noqa: S104  # binding to all interfaces is intentional in containers
    port: int = 8000
    workers: int = 1
    secret_key: SecretStr = SecretStr("change-me-in-prod")
    allowed_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    # Sub-sections
    db: DatabaseSettings = Field(default_factory=DatabaseSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    anthropic: AnthropicSettings = Field(default_factory=AnthropicSettings)
    otel: ObservabilitySettings = Field(default_factory=ObservabilitySettings)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the process-wide settings singleton.

    Cached so we don't re-read the env on every dependency injection.
    Tests can clear the cache with `get_settings.cache_clear()`.
    """
    return Settings()


# Module-level alias for convenience. Prefer `get_settings()` in code that
# wants to be testable; reach for `settings` in scripts and entrypoints.
settings = get_settings()
