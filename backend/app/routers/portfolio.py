"""
Portfolio router — handles portfolio CRUD and management endpoints.

Full implementation is delivered in Task 8.1 (Portfolio API).
"""

from fastapi import APIRouter

router = APIRouter(prefix="/portfolio", tags=["Portfolio"])


@router.get("/")
async def list_portfolios():
    """List all saved portfolios. (stub)"""
    return {"message": "not yet implemented"}


@router.post("/")
async def create_portfolio():
    """Create a new portfolio. (stub)"""
    return {"message": "not yet implemented"}


@router.get("/{portfolio_id}")
async def get_portfolio(portfolio_id: str):
    """Retrieve a portfolio by ID. (stub)"""
    return {"message": "not yet implemented"}


@router.put("/{portfolio_id}")
async def update_portfolio(portfolio_id: str):
    """Update an existing portfolio. (stub)"""
    return {"message": "not yet implemented"}


@router.delete("/{portfolio_id}")
async def delete_portfolio(portfolio_id: str):
    """Delete a portfolio by ID. (stub)"""
    return {"message": "not yet implemented"}
