"""
Volatility Analytics

Provides functions for computing portfolio and asset-level volatility:
- daily standard deviation of returns
- annualised volatility (scaled by sqrt of trading days per year)
- rolling volatility over a configurable window

All functions accept a pandas Series or DataFrame of daily returns and return
scalar or Series results suitable for API serialisation.

Full implementation is delivered in Task 4.1 (Volatility Calculation).
"""
