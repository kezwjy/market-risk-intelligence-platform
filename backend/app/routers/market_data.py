"""
Market data router — handles historical price and returns data endpoints.
"""

from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query

from app.models.market_data import PriceDataResponse
from app.services.market_data_service import fetch_prices
from app.utils.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/market-data", tags=["Market Data"])


@router.get(
    "/prices",
    response_model=PriceDataResponse,
    summary="Fetch historical OHLCV prices",
    description=(
        "Returns historical Open/High/Low/Close/Volume data for one or more tickers. "
        "Tickers can be supplied as a comma-separated string or as repeated query "
        "parameters (e.g. `?tickers=AAPL&tickers=SPY` or `?tickers=AAPL,SPY`). "
        "When yfinance is unavailable the service falls back to local CSV files."
    ),
)
async def get_prices(
    tickers: List[str] = Query(
        ...,
        description=(
            "One or more ticker symbols. Accepts repeated params "
            "(`?tickers=AAPL&tickers=SPY`) or a single comma-separated value "
            "(`?tickers=AAPL,SPY`)."
        ),
        examples=["AAPL", "SPY"],
    ),
    start_date: str = Query(
        default=settings.default_start_date,
        description="Start date in YYYY-MM-DD format.",
        examples=["2023-01-01"],
    ),
    end_date: Optional[str] = Query(
        default=None,
        description="End date in YYYY-MM-DD format. Defaults to today.",
        examples=["2024-01-01"],
    ),
) -> PriceDataResponse:
    """
    Fetch historical OHLCV price data for one or more tickers.

    - **tickers**: comma-separated or repeated query param (e.g. `AAPL,SPY`)
    - **start_date**: ISO 8601 date string (YYYY-MM-DD)
    - **end_date**: ISO 8601 date string (YYYY-MM-DD); defaults to today

    Tickers that cannot be resolved (invalid, delisted, or no data in the
    requested range) are silently skipped and can be identified by comparing
    ``tickers_requested`` with ``tickers_returned`` in the response.
    """
    # Support comma-separated tickers passed as a single query param value
    expanded: List[str] = []
    for t in tickers:
        expanded.extend(part.strip() for part in t.split(",") if part.strip())

    if not expanded:
        raise HTTPException(status_code=422, detail="At least one ticker must be provided.")

    try:
        result = fetch_prices(tickers=expanded, start=start_date, end=end_date)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        logger.error("Unexpected error in /prices endpoint: %s", exc)
        raise HTTPException(status_code=500, detail="Internal server error while fetching price data.") from exc

    # If every requested ticker failed, return 404 with a descriptive message
    # rather than a 200 with an empty data payload.
    if result.tickers_failed and not result.tickers_returned:
        failed_list = ", ".join(result.tickers_failed)
        detail: dict = {
            "error": "No data could be retrieved for any of the requested tickers.",
            "tickers_failed": result.tickers_failed,
            "ticker_errors": result.ticker_errors,
            "detail": (
                f"All requested tickers failed: {failed_list}. "
                "Verify that the symbols are valid and listed on a supported exchange, "
                "and that the requested date range contains trading data."
            ),
        }
        raise HTTPException(status_code=404, detail=detail)

    return result


@router.get("/returns")
async def get_returns() -> dict:
    """Fetch daily returns for one or more tickers. (stub — implemented in Task 5)"""
    return {"message": "not yet implemented"}
