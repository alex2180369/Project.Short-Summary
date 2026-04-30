"""Configuration utilities for environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """Typed project settings loaded from environment variables."""

    app_env: str
    log_level: str


def load_settings() -> Settings:
    """Load and validate project settings from environment variables."""
    load_dotenv()
    app_env: str = os.environ.get("APP_ENV", "development")
    log_level: str = os.environ.get("LOG_LEVEL", "INFO")
    return Settings(app_env=app_env, log_level=log_level)
