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

Full implementation is delivered in Task 2.1 (Historical Price Fetching) and
Task 2.2 (Returns Processing).
"""
