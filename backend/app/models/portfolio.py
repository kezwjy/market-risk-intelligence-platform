"""
Pydantic models for portfolio data.

Defines the request/response schemas used by the portfolio router and
portfolio service. These models enforce type safety and validation at the
API boundary.
"""

from __future__ import annotations

from typing import Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class PortfolioAsset(BaseModel):
    """A single asset within a portfolio."""

    ticker: str = Field(..., description="Asset ticker symbol (e.g. 'AAPL', 'SPY')")
    weight: float = Field(..., ge=0.0, le=1.0, description="Portfolio weight between 0 and 1")

    @field_validator("ticker")
    @classmethod
    def ticker_must_be_uppercase(cls, v: str) -> str:
        return v.strip().upper()


class PortfolioCreate(BaseModel):
    """Request body for creating a new portfolio."""

    name: str = Field(..., min_length=1, max_length=100, description="Human-readable portfolio name")
    assets: List[PortfolioAsset] = Field(..., min_length=1, description="List of assets with weights")
    description: Optional[str] = Field(None, max_length=500)

    @field_validator("assets")
    @classmethod
    def weights_must_sum_to_one(cls, assets: List[PortfolioAsset]) -> List[PortfolioAsset]:
        total = sum(a.weight for a in assets)
        if abs(total - 1.0) > 1e-6:
            raise ValueError(f"Asset weights must sum to 1.0, got {total:.6f}")
        return assets


class PortfolioUpdate(BaseModel):
    """Request body for updating an existing portfolio."""

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    assets: Optional[List[PortfolioAsset]] = None
    description: Optional[str] = Field(None, max_length=500)

    @field_validator("assets")
    @classmethod
    def weights_must_sum_to_one(cls, assets: Optional[List[PortfolioAsset]]) -> Optional[List[PortfolioAsset]]:
        if assets is None:
            return assets
        total = sum(a.weight for a in assets)
        if abs(total - 1.0) > 1e-6:
            raise ValueError(f"Asset weights must sum to 1.0, got {total:.6f}")
        return assets


class PortfolioResponse(BaseModel):
    """Response schema for a portfolio."""

    id: str
    name: str
    description: Optional[str] = None
    assets: List[PortfolioAsset]
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
