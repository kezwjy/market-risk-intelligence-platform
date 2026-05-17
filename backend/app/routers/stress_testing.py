"""
Stress testing router — exposes scenario listing and execution endpoints.

Full implementation is delivered in Task 8.3 (Stress Testing API).
"""

from fastapi import APIRouter

router = APIRouter(prefix="/stress-testing", tags=["Stress Testing"])


@router.get("/scenarios")
async def list_scenarios():
    """List all available stress test scenarios. (stub)"""
    return {"message": "not yet implemented"}


@router.post("/scenarios/{scenario_id}/run")
async def run_scenario(scenario_id: str):
    """Execute a stress test scenario against a portfolio. (stub)"""
    return {"message": "not yet implemented"}
