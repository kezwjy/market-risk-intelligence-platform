"""
Returns Processing Module

Provides functions for computing daily returns from raw price data:
- simple daily percentage returns (pct_change)
- missing-value handling (forward-fill and drop-NA strategies)
- utilities consumed by all downstream analytics modules (volatility, beta,
  VaR, drawdown, correlation, etc.)

All functions accept and return pandas objects so they compose naturally with
the rest of the analytics pipeline.
"""

from __future__ import annotations

from typing import Literal

import pandas as pd


def fill_missing_prices(
    prices_df: pd.DataFrame,
    strategy: Literal["ffill", "drop"] = "ffill",
) -> pd.DataFrame:
    """
    Handle missing (NaN) values in a prices DataFrame using the chosen strategy.

    Two strategies are supported:

    * ``"ffill"`` — **forward-fill**: each NaN is replaced with the most recent
      non-NaN value in the same column.  Leading NaNs (at the very start of a
      series) remain NaN because there is no prior value to propagate.
    * ``"drop"`` — **drop rows**: any row that contains at least one NaN across
      *any* column is removed entirely.  The resulting DataFrame may therefore
      have fewer rows than the input.

    Parameters
    ----------
    prices_df:
        A ``pd.DataFrame`` whose columns are asset identifiers and whose values
        are numeric closing prices.  May contain ``NaN`` entries representing
        missing observations.
    strategy:
        One of ``"ffill"`` or ``"drop"``.  Defaults to ``"ffill"``.

    Returns
    -------
    pd.DataFrame
        A new DataFrame with missing values handled according to *strategy*.
        The original *prices_df* is never modified in-place.

    Raises
    ------
    TypeError
        If *prices_df* is not a ``pd.DataFrame``.
    ValueError
        If *prices_df* is empty (no rows or no columns), or if *strategy* is
        not one of the recognised values.

    Examples
    --------
    >>> import pandas as pd
    >>> prices = pd.DataFrame({"AAPL": [150.0, None, 155.0], "SPY": [400.0, 402.0, None]})
    >>> fill_missing_prices(prices, strategy="ffill")
        AAPL    SPY
    0  150.0  400.0
    1  150.0  402.0
    2  155.0  402.0

    >>> fill_missing_prices(prices, strategy="drop")
        AAPL    SPY
    0  150.0  400.0
    """
    if not isinstance(prices_df, pd.DataFrame):
        raise TypeError(
            f"prices_df must be a pandas DataFrame, got {type(prices_df).__name__}."
        )

    if prices_df.empty:
        raise ValueError("prices_df must not be empty.")

    _VALID_STRATEGIES = {"ffill", "drop"}
    if strategy not in _VALID_STRATEGIES:
        raise ValueError(
            f"Unknown strategy {strategy!r}. "
            f"Valid strategies are: {sorted(_VALID_STRATEGIES)}."
        )

    if strategy == "ffill":
        return prices_df.ffill()

    # strategy == "drop"
    return prices_df.dropna()


def calculate_daily_returns(prices_df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute simple daily percentage returns from a prices DataFrame.

    Each column in *prices_df* is treated as a separate asset's price series.
    The function applies ``pct_change()`` column-wise, which yields:

        r_t = (P_t - P_{t-1}) / P_{t-1}

    The first row of the result will always be ``NaN`` because there is no
    prior price to compare against.

    Parameters
    ----------
    prices_df:
        A ``pd.DataFrame`` whose columns are asset identifiers (e.g. ticker
        symbols) and whose index is a ``DatetimeIndex`` (or any ordered index)
        of trading dates.  Values should be numeric closing prices.

    Returns
    -------
    pd.DataFrame
        A DataFrame with the same shape, columns, and index as *prices_df*
        containing simple daily returns as decimals (e.g. 0.01 for +1 %).
        The first row contains ``NaN`` for every column.

    Raises
    ------
    TypeError
        If *prices_df* is not a ``pd.DataFrame``.
    ValueError
        If *prices_df* is empty (no rows or no columns).

    Examples
    --------
    >>> import pandas as pd
    >>> prices = pd.DataFrame({"AAPL": [150.0, 153.0, 151.5]})
    >>> calculate_daily_returns(prices)
          AAPL
    0      NaN
    1  0.020000
    2 -0.009804
    """
    if not isinstance(prices_df, pd.DataFrame):
        raise TypeError(
            f"prices_df must be a pandas DataFrame, got {type(prices_df).__name__}."
        )

    if prices_df.empty:
        raise ValueError("prices_df must not be empty.")

    returns_df = prices_df.pct_change()
    return returns_df
