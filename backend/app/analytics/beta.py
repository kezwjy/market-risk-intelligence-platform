"""
Beta Analytics

Provides functions for computing portfolio beta relative to a benchmark:
- covariance-based beta calculation against SPY (or any benchmark ticker)
- rolling beta over a configurable window
- interpretation helpers (e.g. high-beta / low-beta classification)

Inputs are aligned pandas Series of daily returns for the portfolio and the
benchmark. The benchmark ticker is configurable via settings.

Full implementation is delivered in Task 4.2 (Beta Calculation).
"""
