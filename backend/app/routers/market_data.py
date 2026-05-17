"""
Market data router — handles historical price and returns data endpoints.

Full implementation is delivered in Task 2.1 (Historical Price Fetching).
"""

from fastapi import APIRouter

router = APIRouter(prefix="/market-data", tags=["Market Data"])


@router.get("/prices")
async def get_prices():
    """Fetch historical prices for one or more tickers. (stub)"""
    return {"message": "not yet implemented"}


@router.get("/returns")
async def get_returns():
    """Fetch daily returns for one or more tickers. (stub)"""
    return {"message": "not yet implemented"}
