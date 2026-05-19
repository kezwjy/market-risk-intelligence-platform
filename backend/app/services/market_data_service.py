"""
Market Data Service

Responsible for fetching and caching historical market data:
- retrieving OHLCV price data from yfinance for one or more tickers
- supporting configurable date ranges
- falling back to local CSV files when the yfinance API is unavailable
- normalising and aligning data across multiple assets
- computing daily returns from raw price series

This service is consumed by the market data router and by the analytics
modules that require price history as input.
"""

from __future__ import annotations

import os
from datetime import date, datetime
from typing import Dict, List, Optional, Tuple

import pandas as pd

from app.models.market_data import PricePoint, PriceDataResponse
from app.utils.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _today_str() -> str:
    """Return today's date as an ISO 8601 string."""
    return date.today().isoformat()


def _parse_date(date_str: str) -> str:
    """Validate and normalise a date string to YYYY-MM-DD format."""
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date().isoformat()
    except ValueError as exc:
        raise ValueError(
            f"Invalid date format '{date_str}'. Expected YYYY-MM-DD."
        ) from exc


def _df_to_price_points(df: pd.DataFrame) -> List[PricePoint]:
    """Convert a yfinance OHLCV DataFrame (single ticker) to a list of PricePoint."""
    price_points: List[PricePoint] = []

    # Normalise column names to lowercase
    df = df.copy()
    df.columns = [c.lower() for c in df.columns]

    for idx, row in df.iterrows():
        date_str = idx.strftime("%Y-%m-%d") if hasattr(idx, "strftime") else str(idx)

        close_val = row.get("close")
        if close_val is None or pd.isna(close_val):
            continue  # skip rows with no close price

        price_points.append(
            PricePoint(
                date=date_str,
                open=float(row["open"]) if "open" in row and not pd.isna(row["open"]) else None,
                high=float(row["high"]) if "high" in row and not pd.isna(row["high"]) else None,
                low=float(row["low"]) if "low" in row and not pd.isna(row["low"]) else None,
                close=float(close_val),
                volume=float(row["volume"]) if "volume" in row and not pd.isna(row["volume"]) else None,
                adj_close=(
                    float(row["adj close"])
                    if "adj close" in row and not pd.isna(row["adj close"])
                    else None
                ),
            )
        )

    return price_points


# ---------------------------------------------------------------------------
# CSV fallback loader
# ---------------------------------------------------------------------------


def _load_csv_fallback(ticker: str, start: str, end: str) -> Optional[List[PricePoint]]:
    """
    Attempt to load price data from a local CSV file.

    Expected file location: {settings.csv_fallback_path}/{ticker}.csv
    Expected CSV columns (case-insensitive): Date, Open, High, Low, Close, Volume, Adj Close

    Returns a list of PricePoint on success, or None if the file does not exist
    or cannot be parsed.
    """
    csv_path = os.path.join(settings.csv_fallback_path, f"{ticker.upper()}.csv")

    if not os.path.isfile(csv_path):
        logger.debug("CSV fallback not found for %s at %s", ticker, csv_path)
        return None

    try:
        df = pd.read_csv(csv_path, parse_dates=["Date"])
        df = df.rename(columns={c: c.lower() for c in df.columns})

        if "date" not in df.columns:
            logger.warning("CSV fallback for %s has no 'Date' column", ticker)
            return None

        df = df.set_index("date").sort_index()

        # Filter by date range
        start_dt = pd.Timestamp(start)
        end_dt = pd.Timestamp(end)
        df = df.loc[start_dt:end_dt]

        if df.empty:
            logger.warning("CSV fallback for %s has no data in range %s – %s", ticker, start, end)
            return None

        price_points = _df_to_price_points(df)
        logger.info("Loaded %d rows from CSV fallback for %s", len(price_points), ticker)
        return price_points

    except Exception as exc:  # noqa: BLE001
        logger.error("Failed to read CSV fallback for %s: %s", ticker, exc)
        return None


# ---------------------------------------------------------------------------
# yfinance fetcher
# ---------------------------------------------------------------------------


def _fetch_from_yfinance(ticker: str, start: str, end: str) -> Tuple[Optional[List[PricePoint]], Optional[str]]:
    """
    Fetch OHLCV data for a single ticker from yfinance.

    Returns a ``(price_points, error_reason)`` tuple:

    * On success: ``(list_of_price_points, None)``
    * On failure: ``(None, human_readable_error_string)``

    All exceptions are caught so that a single bad ticker never propagates to
    the caller.
    """
    try:
        import yfinance as yf  # local import so the service can be tested without network

        ticker_obj = yf.Ticker(ticker)
        df = ticker_obj.history(
            start=start,
            end=end,
            auto_adjust=False,
            timeout=settings.yfinance_timeout,
        )

        if df is None or df.empty:
            # An empty DataFrame typically means the ticker is invalid or delisted.
            # yfinance does not raise an exception for these cases — it silently
            # returns an empty result.
            reason = (
                f"No data returned by yfinance for '{ticker}' in the range {start} – {end}. "
                "The symbol may be invalid, delisted, or not listed on a supported exchange."
            )
            logger.warning(reason)
            return None, reason

        price_points = _df_to_price_points(df)
        logger.info("Fetched %d rows from yfinance for %s", len(price_points), ticker)
        return price_points, None

    except Exception as exc:  # noqa: BLE001
        # Catch-all so that a network error or unexpected yfinance behaviour for
        # one ticker does not abort the entire multi-ticker request.
        reason = f"yfinance raised an exception for '{ticker}': {exc}"
        logger.error(
            "yfinance fetch raised an exception for ticker '%s': %s",
            ticker,
            exc,
            exc_info=True,
        )
        return None, reason


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def fetch_prices(
    tickers: List[str],
    start: str,
    end: Optional[str] = None,
) -> PriceDataResponse:
    """
    Fetch historical OHLCV price data for one or more tickers.

    Parameters
    ----------
    tickers:
        List of ticker symbols (e.g. ["AAPL", "SPY"]).  Symbols are
        normalised to uppercase before fetching.
    start:
        Start date in YYYY-MM-DD format (inclusive).
    end:
        End date in YYYY-MM-DD format (inclusive).  Defaults to today.

    Returns
    -------
    PriceDataResponse
        Contains per-ticker price lists, the effective date range, and
        lists of successfully returned and failed tickers.

    Notes
    -----
    - Each ticker is fetched independently so that a failure for one does
      not prevent data from being returned for the others.
    - When yfinance fails (network error, invalid ticker, delisted symbol),
      the service attempts to load data from a local CSV file located at
      ``{settings.csv_fallback_path}/{TICKER}.csv``.
    - Tickers for which neither source returns data are recorded in
      ``tickers_failed`` (accessible via the response model's
      ``tickers_requested`` vs ``tickers_returned`` difference).
    """
    # Normalise inputs
    tickers = [t.strip().upper() for t in tickers if t.strip()]
    start = _parse_date(start)
    end = _parse_date(end) if end else _today_str()

    if not tickers:
        raise ValueError("At least one ticker must be provided.")

    data: Dict[str, List[PricePoint]] = {}
    tickers_returned: List[str] = []
    tickers_failed: List[str] = []
    ticker_errors: Dict[str, str] = {}

    for ticker in tickers:
        price_points: Optional[List[PricePoint]] = None
        error_reason: Optional[str] = None

        # --- Primary source: yfinance ---
        price_points, error_reason = _fetch_from_yfinance(ticker, start, end)

        # --- Fallback: local CSV ---
        if price_points is None and settings.enable_csv_fallback:
            logger.info("Falling back to CSV for ticker %s", ticker)
            price_points = _load_csv_fallback(ticker, start, end)
            if price_points is not None:
                # CSV fallback succeeded — clear the yfinance error
                error_reason = None

        if price_points is not None and len(price_points) > 0:
            data[ticker] = price_points
            tickers_returned.append(ticker)
        else:
            logger.warning("No data available for ticker %s — marking as failed", ticker)
            tickers_failed.append(ticker)
            if error_reason:
                ticker_errors[ticker] = error_reason
            else:
                ticker_errors[ticker] = (
                    f"No data available for '{ticker}' in the range {start} – {end} "
                    "from any source (yfinance and CSV fallback both returned empty results)."
                )

    return PriceDataResponse(
        data=data,
        start_date=start,
        end_date=end,
        tickers_requested=tickers,
        tickers_returned=tickers_returned,
        tickers_failed=tickers_failed,
        ticker_errors=ticker_errors,
    )
