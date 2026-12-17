"""Settings. Everything about Core comes from the shared ``CORE_*`` names (see security.core_auth
and services.core_client); nothing here has a pretend mode or a default secret."""

import os
import re
from collections.abc import Mapping
from urllib.parse import urlsplit

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    environment: str = "development"
    database_url: str = "postgresql+asyncpg://localhost:5432/tajrobe"
    public_url: str = Field(default="http://localhost:3360", validation_alias="TAJROBE_WEB_URL")
    api_public_url: str = Field(default="http://localhost:9360", validation_alias="TAJROBE_API_URL")
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3360"])
    mcp_allowed_hosts: list[str] = Field(
        default_factory=lambda: ["localhost:*", "127.0.0.1:*", "tajrobe-api:*"]
    )
    kafka_bootstrap: str | None = None
    calendar_feed_secret: str = ""  # without it, subscription links are not offered

    # An https Jitsi server, for example https://meet.example.org. Without it mentors give their own link.
    jitsi_base_url: str = Field(default="", validation_alias="TAJROBE_JITSI_BASE_URL")

    commission_percent: int = Field(default=15, ge=0, le=100)
    payment_window_minutes: int = Field(default=30, ge=5)

    @field_validator("jitsi_base_url")
    @classmethod
    def _jitsi(cls, value: str) -> str:
        if value and not re.fullmatch(
            r"https://[a-z0-9.-]+(?::\d+)?(?:/[\w-]+)*/?", value, re.IGNORECASE
        ):
            raise ValueError(
                "TAJROBE_JITSI_BASE_URL must be an https address, optionally with a path"
            )
        return value.rstrip("/")


def unsafe_for_production(s: Settings, env: Mapping[str, str]) -> list[str]:
    """What is wrong with these settings for a real deployment. Names only, never a value."""
    problems = [
        f"{name} must be an https address"
        for name, value in {
            "TAJROBE_WEB_URL": s.public_url,
            "TAJROBE_API_URL": s.api_public_url,
            "CORE_ISSUER": env.get("CORE_ISSUER", ""),
        }.items()
        if not value.startswith("https://")
    ]
    if not s.cors_origins or any(not o.startswith("https://") for o in s.cors_origins):
        problems.append("CORS_ORIGINS must list https addresses")
    if not env.get("CORE_API_URL"):
        problems.append("CORE_API_URL is required")
    secret = env.get("CORE_CLIENT_SECRET", "")
    if len(secret) < 24 or "dev-secret" in secret:
        problems.append("CORE_CLIENT_SECRET must be a real secret of at least 24 characters")
    if s.calendar_feed_secret and len(s.calendar_feed_secret) < 32:
        problems.append("CALENDAR_FEED_SECRET must have at least 32 characters")
    if not s.kafka_bootstrap:
        problems.append("KAFKA_BOOTSTRAP is required: payments and data requests arrive as events")
    database = urlsplit(s.database_url)
    if not database.password or database.password in ("tajrobe", "postgres", "password"):
        problems.append("DATABASE_URL needs its own password")
    return problems


settings = Settings()
if settings.environment == "production" and (wrong := unsafe_for_production(settings, os.environ)):
    raise SystemExit("Tajrobe does not start: " + "; ".join(wrong))
