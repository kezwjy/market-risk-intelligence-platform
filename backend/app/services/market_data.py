"""
market_data.py — Low-level market data fetching utilities.

Provides ``fetch_prices``, a DataFrame-returning function used by analytics
modules that need raw OHLCV price data without the API response envelope.

For the full service layer (with CSV fallback, response models, and logging)
see :mod:`app.services.market_data_service`.
"""

from __future__ import annotations

from datetime import date
from typing import List, Optional

import pandas as pd

from app.utils.logger import get_logger

logger = get_logger(__name__)


def fetch_prices(
    tickers: List[str],
    start: str,
    end: Optional[str] = None,
) -> pd.DataFrame:
    """
    Fetch historical OHLCV price data for one or more tickers via yfinance.

    Parameters
    ----------
    tickers:
        List of ticker symbols (e.g. ``["AAPL", "SPY"]``).  Symbols are
        normalised to uppercase before fetching.
    start:
        Start date in ``YYYY-MM-DD`` format (inclusive).
    end:
        End date in ``YYYY-MM-DD`` format (inclusive).  Defaults to today
        when omitted.

    Returns
    -------
    pd.DataFrame
        A pandas DataFrame indexed by date (``DatetimeIndex``).

        * **Single ticker** — columns are the standard OHLCV fields:
          ``Open``, ``High``, ``Low``, ``Close``, ``Volume``, ``Adj Close``.
        * **Multiple tickers** — columns are a two-level ``MultiIndex``
          with the price field as the first level and the ticker symbol as
          the second level (the default yfinance layout when
          ``group_by="ticker"`` is *not* set).

        An empty DataFrame is returned when yfinance returns no data for
        all requested tickers.

    Raises
    ------
    ValueError
        If ``tickers`` is empty or a date string is not in ``YYYY-MM-DD``
        format.

    Examples
    --------
    >>> df = fetch_prices(["AAPL"], "2023-01-01", "2023-01-31")
    >>> df["Close"].iloc[0]
    130.28...

    >>> df = fetch_prices(["AAPL", "SPY"], "2023-01-01", "2023-01-31")
    >>> df["Close"]["AAPL"].iloc[0]
    130.28...
    """
    # --- Input validation ---------------------------------------------------
    tickers = [t.strip().upper() for t in tickers if t.strip()]
    if not tickers:
        raise ValueError("At least one ticker must be provided.")

    _validate_date(start)
    if end is None:
        end = date.today().isoformat()
    else:
        _validate_date(end)

    # --- Fetch via yfinance -------------------------------------------------
    try:
        import yfinance as yf  # local import keeps the module testable offline

        logger.info(
            "Fetching prices for %s from %s to %s via yfinance",
            tickers,
            start,
            end,
        )

        if len(tickers) == 1:
            ticker_obj = yf.Ticker(tickers[0])
            df: pd.DataFrame = ticker_obj.history(
                start=start,
                end=end,
                auto_adjust=False,
            )
        else:
            # yf.download returns a MultiIndex DataFrame for multiple tickers
            df = yf.download(
                tickers=tickers,
                start=start,
                end=end,
                auto_adjust=False,
                progress=False,
            )

        if df is None or df.empty:
            logger.warning(
                "yfinance returned no data for tickers %s (%s – %s)",
                tickers,
                start,
                end,
            )
            return pd.DataFrame()

        logger.info(
            "Fetched %d rows for tickers %s",
            len(df),
            tickers,
        )
        return df

    except Exception as exc:  # noqa: BLE001
        logger.error("yfinance fetch failed for %s: %s", tickers, exc)
        return pd.DataFrame()


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _validate_date(date_str: str) -> None:
    """Raise ``ValueError`` if *date_str* is not in ``YYYY-MM-DD`` format."""
    from datetime import datetime

    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(
            f"Invalid date format '{date_str}'. Expected YYYY-MM-DD."
        ) from exc
