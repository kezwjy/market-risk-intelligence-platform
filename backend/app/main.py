"""
FastAPI application entry point.

Configures:
- CORS middleware (origins loaded from settings)
- All API routers under the /api/v1 prefix
- A /health liveness endpoint
- Startup / shutdown logging via the lifespan context manager
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import (
    commentary,
    market_data,
    portfolio,
    regime,
    risk_metrics,
    stress_testing,
)
from app.utils.config import settings
from app.utils.logger import configure_root_logger, get_logger

# ---------------------------------------------------------------------------
# Logging — configure once before anything else runs
# ---------------------------------------------------------------------------
configure_root_logger(
    log_level=settings.log_level,
    log_format=settings.log_format,
    log_file=settings.log_file or None,
)

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Lifespan — startup / shutdown hooks
# ---------------------------------------------------------------------------


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:  # noqa: ARG001
    """Log startup and shutdown events."""
    logger.info(
        "Starting %s (env=%s, version=1.0.0)",
        settings.app_name,
        settings.environment,
    )
    yield
    logger.info("Shutting down %s", settings.app_name)


# ---------------------------------------------------------------------------
# Application factory
# ---------------------------------------------------------------------------

app = FastAPI(
    title=settings.app_name,
    description=(
        "AI-Powered Market & Risk Intelligence Platform — "
        "portfolio risk analytics, stress testing, regime detection, "
        "and plain-English risk commentary."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# CORS middleware
# ---------------------------------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------

API_PREFIX = f"/api/{settings.api_version}"

app.include_router(portfolio.router, prefix=API_PREFIX)
app.include_router(market_data.router, prefix=API_PREFIX)
app.include_router(risk_metrics.router, prefix=API_PREFIX)
app.include_router(stress_testing.router, prefix=API_PREFIX)
app.include_router(commentary.router, prefix=API_PREFIX)
app.include_router(regime.router, prefix=API_PREFIX)

# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------


@app.get("/health", tags=["Health"])
async def health_check() -> dict:
    """Liveness probe — returns service status and version."""
    return {"status": "ok", "version": "1.0.0"}
