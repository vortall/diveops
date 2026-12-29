"""Application configuration, read only from environment variables."""

import os


def normalize_database_url(url: str) -> str:
    """Pin the psycopg2 driver, so the default chosen by SQLAlchemy does not matter."""
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return url


def load_config() -> dict:
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is not set")
    return {
        "APP_ENV": os.environ.get("APP_ENV", "production"),
        "SQLALCHEMY_DATABASE_URI": normalize_database_url(url),
        "SQLALCHEMY_ENGINE_OPTIONS": {
            # Replace connections broken by a database restart.
            "pool_pre_ping": True,
            # Fail fast, so /health returns 503 instead of hanging.
            "connect_args": {"connect_timeout": 3},
        },
    }
