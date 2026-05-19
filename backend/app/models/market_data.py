"""
Pydantic models for market data.

Defines the request/response schemas used by the market data router and
market data service. These models enforce type safety and validation at the
API boundary.
"""

from __future__ import annotations

from typing import Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class PriceDataRequest(BaseModel):
    """Request body for fetching historical price data."""

    tickers: List[str] = Field(..., min_length=1, description="List of ticker symbols")
    start_date: str = Field(..., description="Start date in ISO 8601 format (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="End date in ISO 8601 format (YYYY-MM-DD). Defaults to today.")

    @field_validator("tickers")
    @classmethod
    def tickers_must_be_uppercase(cls, tickers: List[str]) -> List[str]:
        return [t.strip().upper() for t in tickers if t.strip()]


class PricePoint(BaseModel):
    """A single OHLCV price observation."""

    date: str
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    close: float
    volume: Optional[float] = None
    adj_close: Optional[float] = None


class TickerPriceData(BaseModel):
    """Historical price series for a single ticker."""

    ticker: str
    prices: List[PricePoint]
    currency: Optional[str] = None


class PriceDataResponse(BaseModel):
    """Response containing price data for one or more tickers."""

    data: Dict[str, List[PricePoint]]
    start_date: str
    end_date: str
    tickers_requested: List[str]
    tickers_returned: List[str]
    tickers_failed: List[str] = Field(
        default_factory=list,
        description="Tickers for which no data could be retrieved from any source.",
    )
    ticker_errors: Dict[str, str] = Field(
        default_factory=dict,
        description=(
            "Per-ticker error messages for failed tickers. "
            "Keys are ticker symbols; values describe why data could not be fetched "
            "(e.g. 'invalid or delisted symbol', 'no data in requested date range', "
            "'yfinance error: <message>')."
        ),
    )


class ReturnDataResponse(BaseModel):
    """Response containing daily return series for one or more tickers."""

    data: Dict[str, Dict[str, Optional[float]]]  # {ticker: {date: return}}
    start_date: str
    end_date: str
    tickers_requested: List[str]
    tickers_returned: List[str]
