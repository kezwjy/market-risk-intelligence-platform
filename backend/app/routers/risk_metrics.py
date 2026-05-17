"""
Risk metrics router — exposes volatility, beta, VaR, CVaR, drawdown, and
correlation endpoints.

Full implementation is delivered in Task 8.2 (Risk Metrics API).
"""

from fastapi import APIRouter

router = APIRouter(prefix="/risk-metrics", tags=["Risk Metrics"])


@router.get("/volatility")
async def get_volatility():
    """Return annualized volatility for a portfolio. (stub)"""
    return {"message": "not yet implemented"}


@router.get("/beta")
async def get_beta():
    """Return portfolio beta vs benchmark. (stub)"""
    return {"message": "not yet implemented"}


@router.get("/var")
async def get_var():
    """Return historical Value-at-Risk. (stub)"""
    return {"message": "not yet implemented"}


@router.get("/cvar")
async def get_cvar():
    """Return Expected Shortfall / CVaR. (stub)"""
    return {"message": "not yet implemented"}


@router.get("/drawdown")
async def get_drawdown():
    """Return maximum drawdown metrics. (stub)"""
    return {"message": "not yet implemented"}


@router.get("/correlation")
async def get_correlation():
    """Return asset correlation matrix. (stub)"""
    return {"message": "not yet implemented"}
