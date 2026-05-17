"""
Market regime router — exposes the regime classification endpoint.

Full implementation is delivered in Task 6.1 (Regime Classification Engine).
"""

from fastapi import APIRouter

router = APIRouter(prefix="/regime", tags=["Market Regime"])


@router.get("/current")
async def get_current_regime():
    """Return the current market regime classification. (stub)"""
    return {"message": "not yet implemented"}
