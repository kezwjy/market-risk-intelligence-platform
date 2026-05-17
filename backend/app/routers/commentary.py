"""
Commentary router — exposes the AI risk commentary generation endpoint.

Full implementation is delivered in Task 8.4 (Commentary API).
"""

from fastapi import APIRouter

router = APIRouter(prefix="/commentary", tags=["Commentary"])


@router.post("/generate")
async def generate_commentary():
    """Generate plain-English risk commentary for a portfolio. (stub)"""
    return {"message": "not yet implemented"}
