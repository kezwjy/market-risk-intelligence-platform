"""
Unit tests for the market regime detection module.

Tests cover:
- classify_regime() with each of the five regime labels
- Edge cases: missing indicators, boundary values, empty dict
- fetch_market_indicators() graceful failure path (no network required)
"""

from __future__ import annotations

import pytest

from app.analytics.regime import classify_regime, _unavailable_indicators


# ---------------------------------------------------------------------------
# classify_regime — happy-path regime detection
# ---------------------------------------------------------------------------


class TestClassifyRegimeRiskOn:
    """VIX low + SPY vol low + DXY falling → Risk-On."""

    def test_returns_risk_on(self):
        result = classify_regime({"vix": 12.0, "spy_vol": 0.10, "dxy_change": -0.02})
        assert result["regime"] == "Risk-On"

    def test_confidence_above_zero(self):
        result = classify_regime({"vix": 12.0, "spy_vol": 0.10, "dxy_change": -0.02})
        assert 0.0 < result["confidence"] <= 1.0

    def test_signals_list_not_empty(self):
        result = classify_regime({"vix": 12.0, "spy_vol": 0.10, "dxy_change": -0.02})
        assert isinstance(result["signals"], list)
        assert len(result["signals"]) > 0


class TestClassifyRegimeRiskOff:
    """VIX high + SPY vol elevated + DXY rising → Risk-Off."""

    def test_returns_risk_off(self):
        result = classify_regime({"vix": 28.0, "spy_vol": 0.25, "dxy_change": 0.03})
        assert result["regime"] == "Risk-Off"

    def test_confidence_reasonable(self):
        result = classify_regime({"vix": 28.0, "spy_vol": 0.25, "dxy_change": 0.03})
        assert result["confidence"] >= 0.15


class TestClassifyRegimeHighVolatility:
    """VIX > 30 → High Volatility (overrides other signals)."""

    def test_returns_high_volatility(self):
        result = classify_regime({"vix": 45.0})
        assert result["regime"] == "High Volatility"

    def test_vix_extreme_signal_present(self):
        result = classify_regime({"vix": 45.0})
        assert any("VIX" in s for s in result["signals"])


class TestClassifyRegimeInflationary:
    """Oil rising + DXY falling + yields rising → Inflationary."""

    def test_returns_inflationary(self):
        result = classify_regime(
            {
                "oil_change": 0.08,
                "dxy_change": -0.02,
                "yield_change": 0.35,
            }
        )
        assert result["regime"] == "Inflationary"

    def test_oil_signal_present(self):
        result = classify_regime({"oil_change": 0.08, "yield_change": 0.35})
        assert any("Oil" in s or "oil" in s for s in result["signals"])


class TestClassifyRegimeDefensive:
    """Moderate VIX (20-25) with mixed signals → Defensive."""

    def test_returns_defensive_on_moderate_vix(self):
        result = classify_regime({"vix": 22.0})
        assert result["regime"] == "Defensive"

    def test_returns_defensive_on_empty_dict(self):
        result = classify_regime({})
        assert result["regime"] == "Defensive"
        assert result["confidence"] == 0.1


# ---------------------------------------------------------------------------
# classify_regime — edge cases
# ---------------------------------------------------------------------------


class TestClassifyRegimeEdgeCases:
    def test_missing_all_indicators_returns_defensive(self):
        result = classify_regime({})
        assert result["regime"] == "Defensive"
        assert result["confidence"] == 0.1

    def test_none_values_treated_as_missing(self):
        result = classify_regime({"vix": None, "spy_vol": None})
        assert result["regime"] == "Defensive"

    def test_vix_exactly_at_low_threshold(self):
        """VIX == 15 is NOT below the threshold — should not trigger Risk-On."""
        result = classify_regime({"vix": 15.0})
        # 15.0 is not < 15.0, so no Risk-On vote from VIX alone
        assert result["regime"] != "Risk-On"

    def test_vix_just_below_low_threshold(self):
        result = classify_regime({"vix": 14.9})
        assert result["regime"] == "Risk-On"

    def test_vix_exactly_at_extreme_threshold(self):
        """VIX == 30 is NOT > 30 — should not trigger High Volatility."""
        result = classify_regime({"vix": 30.0})
        assert result["regime"] != "High Volatility"

    def test_vix_just_above_extreme_threshold(self):
        result = classify_regime({"vix": 30.1})
        assert result["regime"] == "High Volatility"

    def test_confidence_clamped_between_015_and_095(self):
        """Confidence should never be 0 or 1 when data is present."""
        for indicators in [
            {"vix": 10.0},
            {"vix": 50.0},
            {"vix": 28.0, "spy_vol": 0.25, "dxy_change": 0.03},
        ]:
            result = classify_regime(indicators)
            assert 0.15 <= result["confidence"] <= 0.95

    def test_result_has_required_keys(self):
        result = classify_regime({"vix": 20.0})
        assert "regime" in result
        assert "confidence" in result
        assert "signals" in result

    def test_regime_is_valid_label(self):
        valid_regimes = {"Risk-On", "Risk-Off", "High Volatility", "Inflationary", "Defensive"}
        for indicators in [
            {"vix": 10.0},
            {"vix": 28.0},
            {"vix": 45.0},
            {"oil_change": 0.08, "yield_change": 0.35},
            {"vix": 22.0},
            {},
        ]:
            result = classify_regime(indicators)
            assert result["regime"] in valid_regimes


# ---------------------------------------------------------------------------
# _unavailable_indicators helper
# ---------------------------------------------------------------------------


class TestUnavailableIndicators:
    def test_data_available_is_false(self):
        result = _unavailable_indicators("test error")
        assert result["data_available"] is False

    def test_all_indicator_values_are_none(self):
        result = _unavailable_indicators("test error")
        for key in ("vix", "spy_vol", "dxy_change", "yield_change", "oil_change"):
            assert result[key] is None

    def test_error_message_preserved(self):
        result = _unavailable_indicators("connection timeout")
        assert result["error"] == "connection timeout"
