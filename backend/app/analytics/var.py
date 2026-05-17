"""
Value-at-Risk (VaR) Analytics

Provides functions for computing historical Value-at-Risk:
- historical simulation VaR at a configurable confidence level (default 95%)
- portfolio-level VaR from weighted return series
- per-asset VaR contribution

The historical simulation approach uses the empirical distribution of past
returns without assuming a parametric distribution.

Full implementation is delivered in Task 4.3 (VaR Calculation).
"""
