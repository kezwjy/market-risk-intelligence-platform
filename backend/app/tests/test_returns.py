"""
Unit tests for backend/app/analytics/returns.py

Tests cover:
- basic simple daily return calculation
- single-column (single asset) DataFrame
- multi-column (multi-asset) DataFrame
- first row is always NaN
- correct decimal values
- empty DataFrame raises ValueError
- non-DataFrame input raises TypeError
- single-row DataFrame (all NaN result)
"""

from __future__ import annotations

import math

import pandas as pd
import pytest

from app.analytics.returns import calculate_daily_returns


# ---------------------------------------------------------------------------
# Happy-path tests
# ---------------------------------------------------------------------------


def test_returns_first_row_is_nan() -> None:
    """The first row of returns must always be NaN (no prior price)."""
    prices = pd.DataFrame({"AAPL": [100.0, 110.0, 105.0]})
    returns = calculate_daily_returns(prices)
    assert math.isnan(returns["AAPL"].iloc[0])


def test_simple_return_calculation_single_asset() -> None:
    """r_t = (P_t - P_{t-1}) / P_{t-1} for a single asset."""
    prices = pd.DataFrame({"AAPL": [100.0, 110.0, 99.0]})
    returns = calculate_daily_returns(prices)

    # Day 1: (110 - 100) / 100 = 0.10
    assert pytest.approx(returns["AAPL"].iloc[1], rel=1e-9) == 0.10
    # Day 2: (99 - 110) / 110 ≈ -0.1
    assert pytest.approx(returns["AAPL"].iloc[2], rel=1e-9) == (99 - 110) / 110


def test_simple_return_calculation_multi_asset() -> None:
    """Returns are computed independently for each column."""
    prices = pd.DataFrame(
        {
            "AAPL": [100.0, 105.0],
            "SPY": [400.0, 396.0],
        }
    )
    returns = calculate_daily_returns(prices)

    assert pytest.approx(returns["AAPL"].iloc[1], rel=1e-9) == 0.05
    assert pytest.approx(returns["SPY"].iloc[1], rel=1e-9) == (396 - 400) / 400


def test_output_shape_matches_input() -> None:
    """Output DataFrame must have the same shape as the input."""
    prices = pd.DataFrame({"A": [1.0, 2.0, 3.0], "B": [10.0, 20.0, 30.0]})
    returns = calculate_daily_returns(prices)
    assert returns.shape == prices.shape


def test_output_columns_match_input() -> None:
    """Output columns must be identical to input columns."""
    prices = pd.DataFrame({"MSFT": [200.0, 210.0], "XOM": [50.0, 48.0]})
    returns = calculate_daily_returns(prices)
    assert list(returns.columns) == list(prices.columns)


def test_output_index_matches_input() -> None:
    """Output index must be identical to input index."""
    idx = pd.date_range("2024-01-01", periods=3, freq="B")
    prices = pd.DataFrame({"SPY": [450.0, 455.0, 452.0]}, index=idx)
    returns = calculate_daily_returns(prices)
    assert list(returns.index) == list(prices.index)


def test_single_row_returns_all_nan() -> None:
    """A single-row prices DataFrame should produce a single-row all-NaN result."""
    prices = pd.DataFrame({"AAPL": [150.0]})
    returns = calculate_daily_returns(prices)
    assert returns.shape == (1, 1)
    assert math.isnan(returns["AAPL"].iloc[0])


def test_flat_price_series_returns_zero() -> None:
    """Constant prices should produce zero returns (after the first NaN row)."""
    prices = pd.DataFrame({"FLAT": [100.0, 100.0, 100.0]})
    returns = calculate_daily_returns(prices)
    assert returns["FLAT"].iloc[1] == pytest.approx(0.0)
    assert returns["FLAT"].iloc[2] == pytest.approx(0.0)


# ---------------------------------------------------------------------------
# Error-handling tests
# ---------------------------------------------------------------------------


def test_raises_value_error_for_empty_dataframe() -> None:
    """An empty DataFrame should raise ValueError."""
    with pytest.raises(ValueError, match="must not be empty"):
        calculate_daily_returns(pd.DataFrame())


def test_raises_type_error_for_non_dataframe() -> None:
    """Passing a non-DataFrame should raise TypeError."""
    with pytest.raises(TypeError, match="pandas DataFrame"):
        calculate_daily_returns([100.0, 110.0, 105.0])  # type: ignore[arg-type]


def test_raises_type_error_for_series() -> None:
    """Passing a Series (not a DataFrame) should raise TypeError."""
    series = pd.Series([100.0, 110.0, 105.0])
    with pytest.raises(TypeError, match="pandas DataFrame"):
        calculate_daily_returns(series)  # type: ignore[arg-type]
