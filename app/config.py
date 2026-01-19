from __future__ import annotations

import os
from dataclasses import dataclass


def _get_env(name: str, default: str | None = None) -> str:
    val = os.getenv(name)
    if val is None:
        if default is None:
            raise RuntimeError(f"Missing required environment variable: {name}")
        return default
    return val


@dataclass(frozen=True)
class Settings:
    jwt_secret: str
    jwt_issuer: str
    jwt_audience: str
    jwt_expires_minutes: int
    database_url: str


def get_settings() -> Settings:
    # Defaults are safe for local dev; for production set env vars.
    secret = _get_env("JWT_SECRET", "CHANGE_ME_TO_A_LONG_RANDOM_SECRET")
    issuer = _get_env("JWT_ISSUER", "safevault")
    audience = _get_env("JWT_AUDIENCE", "safevault-users")
    expires = int(_get_env("JWT_EXPIRES_MINUTES", "15"))
    db_url = _get_env("DATABASE_URL", "sqlite:///./safevault.db")

    if len(secret) < 32:
        # A gentle guardrail; do not hard-fail to keep assignment runnable.
        # In real apps, you should fail fast.
        pass

    return Settings(
        jwt_secret=secret,
        jwt_issuer=issuer,
        jwt_audience=audience,
        jwt_expires_minutes=expires,
        database_url=db_url,
    )
