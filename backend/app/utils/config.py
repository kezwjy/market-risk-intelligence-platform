"""
Application configuration loaded from environment variables / .env file.

Uses pydantic-settings to validate and parse all settings at startup.
"""

from __future__ import annotations

from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central settings object — all values sourced from .env or environment."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # -------------------------------------------------------------------------
    # Application
    # -------------------------------------------------------------------------
    environment: str = "development"
    app_name: str = "Market Risk Intelligence Platform"
    api_version: str = "v1"
    secret_key: str = "change-me"

    # -------------------------------------------------------------------------
    # Server
    # -------------------------------------------------------------------------
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    frontend_host: str = "localhost"
    frontend_port: int = 5173

    # -------------------------------------------------------------------------
    # CORS
    # -------------------------------------------------------------------------
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origins_list(self) -> List[str]:
        """Return CORS origins as a list, stripping whitespace."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    # -------------------------------------------------------------------------
    # Database
    # -------------------------------------------------------------------------
    database_url: str = "sqlite:///./market_risk.db"
    db_pool_size: int = 5
    db_max_overflow: int = 10

    # -------------------------------------------------------------------------
    # Market Data
    # -------------------------------------------------------------------------
    default_start_date: str = "2020-01-01"
    default_end_date: str = ""
    benchmark_ticker: str = "SPY"
    yfinance_timeout: int = 30
    enable_csv_fallback: bool = True
    csv_fallback_path: str = "data/fallback"

    # -------------------------------------------------------------------------
    # Risk Analytics
    # -------------------------------------------------------------------------
    var_confidence_level: float = 0.95
    rolling_window_days: int = 30
    trading_days_per_year: int = 252

    # -------------------------------------------------------------------------
    # Logging
    # -------------------------------------------------------------------------
    log_level: str = "INFO"
    log_format: str = "text"
    log_file: str = ""

    @field_validator("var_confidence_level")
    @classmethod
    def validate_confidence_level(cls, v: float) -> float:
        if not 0.0 < v < 1.0:
            raise ValueError("VAR_CONFIDENCE_LEVEL must be between 0 and 1 (exclusive)")
        return v

    @field_validator("trading_days_per_year")
    @classmethod
    def validate_trading_days(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("TRADING_DAYS_PER_YEAR must be a positive integer")
        return v


# Singleton — import this everywhere instead of instantiating Settings directly.
settings = Settings()
