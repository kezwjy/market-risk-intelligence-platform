"""
Market Regime Router

Exposes the regime classification endpoint.

Endpoints
---------
GET /api/v1/regime/current
    Fetches the latest macro-market indicator values via yfinance, runs the
    rule-based classifier, and returns the current market regime together with
    a confidence score and the individual signals that drove the decision.

    Response schema:
        {
            "regime":      str,          # e.g. "Risk-On"
            "confidence":  float,        # 0.0 – 1.0
            "signals":     list[str],    # human-readable signal descriptions
            "detected_at": str,          # ISO-8601 UTC timestamp
            "raw_values":  dict          # raw indicator snapshot (optional)
        }

    On yfinance failure the endpoint returns a 200 response with regime
    "Defensive", confidence 0.1, and a signal explaining the data gap.
"""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter

from app.analytics.regime import classify_regime, fetch_market_indicators

router = APIRouter(prefix="/regime", tags=["Market Regime"])


@router.get("/current")
async def get_current_regime() -> dict:
    """
    Return the current market regime classification.

    Fetches the latest 30 days of indicator data (VIX, SPY volatility, DXY,
    10Y Treasury yield, crude oil) via yfinance, applies the rule-based
    classifier, and returns the result.

    Falls back to a "Defensive" regime with low confidence if market data
    cannot be retrieved.
    """
    # 1. Fetch latest indicator values
    indicators = fetch_market_indicators()

    # 2. Classify regime
    if not indicators.get("data_available", False):
        # Data fetch failed — return safe default
        result = {
            "regime": "Defensive",
            "confidence": 0.1,
            "signals": [
                "Market data unavailable — defaulting to Defensive regime",
                indicators.get("error", "Unknown data fetch error"),
            ],
        }
    else:
        result = classify_regime(
            {
                "vix": indicators["vix"],
                "spy_vol": indicators["spy_vol"],
                "dxy_change": indicators["dxy_change"],
                "yield_change": indicators["yield_change"],
                "oil_change": indicators["oil_change"],
            }
        )

    # 3. Build response
    return {
        "regime": result["regime"],
        "confidence": result["confidence"],
        "signals": result["signals"],
        "detected_at": datetime.now(timezone.utc).isoformat(),
        "raw_values": indicators.get("raw_values", {}),
    }
