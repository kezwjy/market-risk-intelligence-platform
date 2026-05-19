"""
Market Regime Detection

Rule-based classifier that maps current macro-market indicator values to one of
five regime labels:

    - Risk-On        : low fear, low volatility, stable/falling dollar
    - Risk-Off       : elevated fear, rising dollar, broad de-risking
    - High Volatility: extreme fear / VIX spike
    - Inflationary   : rising oil, falling dollar, rising yields
    - Defensive      : moderate stress, mixed signals (default / catch-all)

Public API
----------
classify_regime(market_indicators: dict) -> dict
    Accepts a flat dict of indicator values and returns:
        {
            "regime":     str,
            "confidence": float,   # 0.0 – 1.0
            "signals":    list[str],
        }

fetch_market_indicators() -> dict
    Fetches the latest 30 days of data from yfinance and computes the
    current indicator snapshot used by the /regime/current endpoint.
    Returns a default "unavailable" dict on any yfinance failure.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any

import numpy as np

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Thresholds
# ---------------------------------------------------------------------------

VIX_LOW = 15.0          # below → calm / Risk-On territory
VIX_HIGH = 25.0         # above → Risk-Off territory
VIX_EXTREME = 30.0      # above → High Volatility regime

SPY_VOL_LOW = 0.12      # annualised; below → low volatility
SPY_VOL_HIGH = 0.20     # annualised; above → elevated volatility

DXY_RISING_THRESHOLD = 0.01    # +1 % over 30 days → DXY rising
DXY_FALLING_THRESHOLD = -0.01  # -1 % over 30 days → DXY falling

YIELD_RISING_THRESHOLD = 0.20  # +20 bps over 30 days → yields rising

OIL_RISING_THRESHOLD = 0.05    # +5 % over 30 days → oil rising significantly

# ---------------------------------------------------------------------------
# Regime classification
# ---------------------------------------------------------------------------


def classify_regime(market_indicators: dict[str, Any]) -> dict[str, Any]:
    """
    Classify the current market regime from a snapshot of indicator values.

    Parameters
    ----------
    market_indicators : dict
        Expected keys (all optional — missing keys are treated as neutral):
            vix          : float  – latest VIX level
            spy_vol      : float  – 30-day annualised SPY volatility (e.g. 0.15)
            dxy_change   : float  – 30-day % change in DXY (e.g. 0.02 = +2 %)
            yield_change : float  – 30-day change in 10Y yield in percentage
                                    points (e.g. 0.25 = +25 bps)
            oil_change   : float  – 30-day % change in crude oil (e.g. 0.06 = +6 %)

    Returns
    -------
    dict with keys:
        regime     : str
        confidence : float  (0.0 – 1.0)
        signals    : list[str]
    """
    vix: float | None = market_indicators.get("vix")
    spy_vol: float | None = market_indicators.get("spy_vol")
    dxy_change: float | None = market_indicators.get("dxy_change")
    yield_change: float | None = market_indicators.get("yield_change")
    oil_change: float | None = market_indicators.get("oil_change")

    signals: list[str] = []
    votes: dict[str, int] = {
        "Risk-On": 0,
        "Risk-Off": 0,
        "High Volatility": 0,
        "Inflationary": 0,
        "Defensive": 0,
    }

    # ---- VIX signals -------------------------------------------------------
    if vix is not None:
        if vix > VIX_EXTREME:
            votes["High Volatility"] += 3
            signals.append(f"VIX extremely elevated ({vix:.1f} > {VIX_EXTREME})")
        elif vix > VIX_HIGH:
            votes["Risk-Off"] += 2
            signals.append(f"VIX elevated ({vix:.1f} > {VIX_HIGH})")
        elif vix < VIX_LOW:
            votes["Risk-On"] += 2
            signals.append(f"VIX low ({vix:.1f} < {VIX_LOW})")
        else:
            votes["Defensive"] += 1
            signals.append(f"VIX moderate ({vix:.1f})")

    # ---- SPY volatility signals --------------------------------------------
    if spy_vol is not None:
        if spy_vol > SPY_VOL_HIGH:
            votes["Risk-Off"] += 1
            votes["High Volatility"] += 1
            signals.append(
                f"SPY 30-day vol elevated ({spy_vol:.1%} > {SPY_VOL_HIGH:.0%})"
            )
        elif spy_vol < SPY_VOL_LOW:
            votes["Risk-On"] += 1
            signals.append(
                f"SPY 30-day vol low ({spy_vol:.1%} < {SPY_VOL_LOW:.0%})"
            )
        else:
            votes["Defensive"] += 1
            signals.append(f"SPY 30-day vol moderate ({spy_vol:.1%})")

    # ---- DXY signals -------------------------------------------------------
    if dxy_change is not None:
        if dxy_change > DXY_RISING_THRESHOLD:
            votes["Risk-Off"] += 1
            votes["Defensive"] += 1
            signals.append(f"DXY rising ({dxy_change:+.1%} over 30 days)")
        elif dxy_change < DXY_FALLING_THRESHOLD:
            votes["Risk-On"] += 1
            votes["Inflationary"] += 1
            signals.append(f"DXY falling ({dxy_change:+.1%} over 30 days)")
        else:
            signals.append(f"DXY stable ({dxy_change:+.1%} over 30 days)")

    # ---- Yield signals -----------------------------------------------------
    if yield_change is not None:
        if yield_change > YIELD_RISING_THRESHOLD:
            votes["Inflationary"] += 2
            signals.append(
                f"10Y yield rising sharply ({yield_change:+.2f} pp over 30 days)"
            )
        elif yield_change < -YIELD_RISING_THRESHOLD:
            votes["Risk-Off"] += 1
            signals.append(
                f"10Y yield falling ({yield_change:+.2f} pp over 30 days — flight to safety)"
            )
        else:
            signals.append(f"10Y yield stable ({yield_change:+.2f} pp over 30 days)")

    # ---- Oil signals -------------------------------------------------------
    if oil_change is not None:
        if oil_change > OIL_RISING_THRESHOLD:
            votes["Inflationary"] += 2
            signals.append(f"Oil rising significantly ({oil_change:+.1%} over 30 days)")
        elif oil_change < -OIL_RISING_THRESHOLD:
            votes["Risk-Off"] += 1
            signals.append(f"Oil falling ({oil_change:+.1%} over 30 days)")
        else:
            signals.append(f"Oil price stable ({oil_change:+.1%} over 30 days)")

    # ---- Determine winner --------------------------------------------------
    if not any(v > 0 for v in votes.values()):
        # No indicators available — fall back to Defensive with low confidence
        return {
            "regime": "Defensive",
            "confidence": 0.1,
            "signals": ["No indicator data available — defaulting to Defensive"],
        }

    total_votes = sum(votes.values())
    winner = max(votes, key=lambda k: votes[k])
    confidence = round(votes[winner] / total_votes, 2) if total_votes > 0 else 0.1

    # Clamp confidence to a reasonable range so it never reads 1.0 from a
    # single indicator and never reads 0.0 when we do have data.
    confidence = float(np.clip(confidence, 0.15, 0.95))

    return {
        "regime": winner,
        "confidence": confidence,
        "signals": signals,
    }


# ---------------------------------------------------------------------------
# Market indicator fetcher
# ---------------------------------------------------------------------------


def fetch_market_indicators() -> dict[str, Any]:
    """
    Fetch the latest 30 days of market data via yfinance and compute the
    indicator snapshot required by ``classify_regime``.

    Returns
    -------
    dict with keys:
        vix, spy_vol, dxy_change, yield_change, oil_change
        (plus raw_values for transparency in the API response)

    On any failure the function returns a dict with ``data_available=False``
    and all indicator values set to None so the caller can fall back gracefully.
    """
    try:
        import yfinance as yf  # lazy import — keeps module importable without yfinance
    except ImportError:
        logger.warning("yfinance not installed — cannot fetch market indicators")
        return _unavailable_indicators("yfinance not installed")

    end_date = datetime.utcnow()
    # Fetch 45 calendar days to ensure we always have ≥ 30 trading days
    start_date = end_date - timedelta(days=45)
    start_str = start_date.strftime("%Y-%m-%d")
    end_str = end_date.strftime("%Y-%m-%d")

    tickers = {
        "vix": "^VIX",
        "spy": "SPY",
        "dxy": "DX-Y.NYB",
        "tnx": "^TNX",
        "oil": "CL=F",
    }

    try:
        import pandas as pd

        data: dict[str, pd.Series] = {}
        for key, ticker in tickers.items():
            try:
                df = yf.download(
                    ticker,
                    start=start_str,
                    end=end_str,
                    progress=False,
                    auto_adjust=True,
                )
                if df.empty:
                    logger.warning("No data returned for ticker %s", ticker)
                    data[key] = pd.Series(dtype=float)
                else:
                    close = df["Close"]
                    # yfinance may return a DataFrame with MultiIndex columns
                    if isinstance(close, pd.DataFrame):
                        close = close.iloc[:, 0]
                    data[key] = close.dropna()
            except Exception as exc:  # noqa: BLE001
                logger.warning("Failed to fetch %s (%s): %s", key, ticker, exc)
                data[key] = pd.Series(dtype=float)

        # ---- Compute indicator values --------------------------------------

        def _latest(series: pd.Series) -> float | None:
            return float(series.iloc[-1]) if len(series) >= 1 else None

        def _pct_change_30d(series: pd.Series) -> float | None:
            """Return (latest - 30d_ago) / 30d_ago, or None if insufficient data."""
            if len(series) < 2:
                return None
            start_val = float(series.iloc[0])
            end_val = float(series.iloc[-1])
            if start_val == 0:
                return None
            return (end_val - start_val) / abs(start_val)

        def _annualised_vol(series: pd.Series, trading_days: int = 252) -> float | None:
            """30-day annualised volatility from daily returns."""
            if len(series) < 5:
                return None
            daily_returns = series.pct_change().dropna()
            if len(daily_returns) < 5:
                return None
            return float(daily_returns.std() * (trading_days ** 0.5))

        def _yield_change_pp(series: pd.Series) -> float | None:
            """Change in yield in percentage points (TNX is quoted as %)."""
            if len(series) < 2:
                return None
            return float(series.iloc[-1]) - float(series.iloc[0])

        vix_latest = _latest(data["vix"])
        spy_vol = _annualised_vol(data["spy"])
        dxy_change = _pct_change_30d(data["dxy"])
        yield_change = _yield_change_pp(data["tnx"])
        oil_change = _pct_change_30d(data["oil"])

        raw_values = {
            "vix": round(vix_latest, 2) if vix_latest is not None else None,
            "spy_annualised_vol": round(spy_vol, 4) if spy_vol is not None else None,
            "dxy_30d_change": round(dxy_change, 4) if dxy_change is not None else None,
            "tnx_30d_change_pp": round(yield_change, 4) if yield_change is not None else None,
            "oil_30d_change": round(oil_change, 4) if oil_change is not None else None,
        }

        return {
            "data_available": True,
            "vix": vix_latest,
            "spy_vol": spy_vol,
            "dxy_change": dxy_change,
            "yield_change": yield_change,
            "oil_change": oil_change,
            "raw_values": raw_values,
        }

    except Exception as exc:  # noqa: BLE001
        logger.error("Unexpected error fetching market indicators: %s", exc, exc_info=True)
        return _unavailable_indicators(str(exc))


def _unavailable_indicators(reason: str) -> dict[str, Any]:
    """Return a sentinel dict used when indicator data cannot be fetched."""
    return {
        "data_available": False,
        "vix": None,
        "spy_vol": None,
        "dxy_change": None,
        "yield_change": None,
        "oil_change": None,
        "raw_values": {},
        "error": reason,
    }
