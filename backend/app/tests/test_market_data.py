"""
Unit tests for the market data service and /api/v1/market-data/prices endpoint.

Tests use monkeypatching to avoid real network calls to yfinance.
"""

from __future__ import annotations

import os
import tempfile
from typing import List, Optional
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.market_data import PriceDataResponse
from app.services import market_data_service as svc


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def _make_ohlcv_df(dates: List[str]) -> pd.DataFrame:
    """Build a minimal OHLCV DataFrame that mimics yfinance output."""
    idx = pd.DatetimeIndex(dates)
    return pd.DataFrame(
        {
            "Open": [100.0] * len(dates),
            "High": [105.0] * len(dates),
            "Low": [95.0] * len(dates),
            "Close": [102.0] * len(dates),
            "Volume": [1_000_000] * len(dates),
            "Adj Close": [101.5] * len(dates),
        },
        index=idx,
    )


# ---------------------------------------------------------------------------
# _df_to_price_points
# ---------------------------------------------------------------------------


class TestDfToPricePoints:
    def test_converts_rows_correctly(self) -> None:
        df = _make_ohlcv_df(["2023-01-03", "2023-01-04"])
        points = svc._df_to_price_points(df)
        assert len(points) == 2
        assert points[0].date == "2023-01-03"
        assert points[0].close == 102.0
        assert points[0].open == 100.0
        assert points[0].high == 105.0
        assert points[0].low == 95.0
        assert points[0].volume == 1_000_000.0

    def test_skips_rows_with_nan_close(self) -> None:
        df = _make_ohlcv_df(["2023-01-03", "2023-01-04"])
        df.loc[df.index[0], "Close"] = float("nan")
        points = svc._df_to_price_points(df)
        assert len(points) == 1
        assert points[0].date == "2023-01-04"

    def test_handles_missing_optional_columns(self) -> None:
        idx = pd.DatetimeIndex(["2023-01-03"])
        df = pd.DataFrame({"Close": [50.0]}, index=idx)
        points = svc._df_to_price_points(df)
        assert len(points) == 1
        assert points[0].close == 50.0
        assert points[0].open is None
        assert points[0].volume is None


# ---------------------------------------------------------------------------
# _load_csv_fallback
# ---------------------------------------------------------------------------


class TestLoadCsvFallback:
    def test_returns_none_when_file_missing(self) -> None:
        result = svc._load_csv_fallback("NONEXISTENT", "2023-01-01", "2023-12-31")
        assert result is None

    def test_loads_valid_csv(self, tmp_path) -> None:
        csv_content = (
            "Date,Open,High,Low,Close,Volume,Adj Close\n"
            "2023-01-03,130.0,131.0,129.0,130.5,1000000,130.0\n"
            "2023-01-04,131.0,132.0,130.0,131.5,900000,131.0\n"
        )
        csv_file = tmp_path / "AAPL.csv"
        csv_file.write_text(csv_content)

        with patch.object(svc.settings, "csv_fallback_path", str(tmp_path)):
            result = svc._load_csv_fallback("AAPL", "2023-01-01", "2023-12-31")

        assert result is not None
        assert len(result) == 2
        assert result[0].date == "2023-01-03"
        assert result[0].close == 130.5

    def test_filters_by_date_range(self, tmp_path) -> None:
        csv_content = (
            "Date,Open,High,Low,Close,Volume\n"
            "2023-01-03,100.0,101.0,99.0,100.5,500000\n"
            "2023-06-01,110.0,111.0,109.0,110.5,600000\n"
            "2023-12-29,120.0,121.0,119.0,120.5,700000\n"
        )
        csv_file = tmp_path / "SPY.csv"
        csv_file.write_text(csv_content)

        with patch.object(svc.settings, "csv_fallback_path", str(tmp_path)):
            result = svc._load_csv_fallback("SPY", "2023-01-01", "2023-06-30")

        assert result is not None
        assert len(result) == 2  # only Jan and Jun rows

    def test_returns_none_for_empty_range(self, tmp_path) -> None:
        csv_content = (
            "Date,Open,High,Low,Close,Volume\n"
            "2022-01-03,100.0,101.0,99.0,100.5,500000\n"
        )
        csv_file = tmp_path / "XOM.csv"
        csv_file.write_text(csv_content)

        with patch.object(svc.settings, "csv_fallback_path", str(tmp_path)):
            result = svc._load_csv_fallback("XOM", "2023-01-01", "2023-12-31")

        assert result is None


# ---------------------------------------------------------------------------
# fetch_prices — unit tests with mocked yfinance
# ---------------------------------------------------------------------------


class TestFetchPrices:
    def _mock_yf_ticker(self, df: Optional[pd.DataFrame]):
        """Return a mock yfinance Ticker whose .history() returns df."""
        mock_ticker = MagicMock()
        mock_ticker.history.return_value = df if df is not None else pd.DataFrame()
        return mock_ticker

    def test_returns_data_for_valid_ticker(self) -> None:
        df = _make_ohlcv_df(["2023-01-03", "2023-01-04", "2023-01-05"])
        mock_ticker = self._mock_yf_ticker(df)

        with patch("yfinance.Ticker", return_value=mock_ticker):
            result = svc.fetch_prices(["AAPL"], "2023-01-01", "2023-01-31")

        assert isinstance(result, PriceDataResponse)
        assert "AAPL" in result.data
        assert len(result.data["AAPL"]) == 3
        assert result.tickers_returned == ["AAPL"]
        assert result.tickers_requested == ["AAPL"]

    def test_failed_ticker_not_in_returned(self) -> None:
        with patch("yfinance.Ticker") as mock_yf:
            mock_ticker = MagicMock()
            mock_ticker.history.return_value = pd.DataFrame()
            mock_yf.return_value = mock_ticker

            with patch.object(svc.settings, "enable_csv_fallback", False):
                result = svc.fetch_prices(["INVALID_XYZ"], "2023-01-01", "2023-01-31")

        assert "INVALID_XYZ" not in result.data
        assert "INVALID_XYZ" not in result.tickers_returned
        assert "INVALID_XYZ" in result.tickers_requested

    def test_failed_ticker_appears_in_tickers_failed(self) -> None:
        """Invalid/delisted tickers must be recorded in tickers_failed."""
        with patch("yfinance.Ticker") as mock_yf:
            mock_ticker = MagicMock()
            mock_ticker.history.return_value = pd.DataFrame()
            mock_yf.return_value = mock_ticker

            with patch.object(svc.settings, "enable_csv_fallback", False):
                result = svc.fetch_prices(["INVALID_XYZ"], "2023-01-01", "2023-01-31")

        assert "INVALID_XYZ" in result.tickers_failed

    def test_exception_in_yfinance_does_not_propagate(self) -> None:
        """A yfinance exception for one ticker must not raise to the caller."""
        with patch("yfinance.Ticker") as mock_yf:
            mock_ticker = MagicMock()
            mock_ticker.history.side_effect = RuntimeError("network error")
            mock_yf.return_value = mock_ticker

            with patch.object(svc.settings, "enable_csv_fallback", False):
                # Should not raise
                result = svc.fetch_prices(["BADTICKER"], "2023-01-01", "2023-01-31")

        assert "BADTICKER" in result.tickers_failed
        assert "BADTICKER" not in result.tickers_returned

    def test_valid_ticker_not_in_tickers_failed(self) -> None:
        """Successfully fetched tickers must not appear in tickers_failed."""
        df = _make_ohlcv_df(["2023-01-03", "2023-01-04"])
        mock_ticker = self._mock_yf_ticker(df)

        with patch("yfinance.Ticker", return_value=mock_ticker):
            result = svc.fetch_prices(["AAPL"], "2023-01-01", "2023-01-31")

        assert "AAPL" not in result.tickers_failed
        assert "AAPL" in result.tickers_returned

    def test_multiple_tickers_partial_failure(self) -> None:
        good_df = _make_ohlcv_df(["2023-01-03"])
        empty_df = pd.DataFrame()

        def side_effect(ticker):
            mock = MagicMock()
            mock.history.return_value = good_df if ticker == "SPY" else empty_df
            return mock

        with patch("yfinance.Ticker", side_effect=side_effect):
            with patch.object(svc.settings, "enable_csv_fallback", False):
                result = svc.fetch_prices(["SPY", "BADTICKER"], "2023-01-01", "2023-01-31")

        assert "SPY" in result.tickers_returned
        assert "BADTICKER" not in result.tickers_returned
        assert set(result.tickers_requested) == {"SPY", "BADTICKER"}

    def test_tickers_normalised_to_uppercase(self) -> None:
        df = _make_ohlcv_df(["2023-01-03"])
        mock_ticker = self._mock_yf_ticker(df)

        with patch("yfinance.Ticker", return_value=mock_ticker):
            result = svc.fetch_prices(["aapl", " spy "], "2023-01-01", "2023-01-31")

        assert "AAPL" in result.tickers_requested
        assert "SPY" in result.tickers_requested

    def test_falls_back_to_csv_when_yfinance_fails(self, tmp_path) -> None:
        csv_content = (
            "Date,Open,High,Low,Close,Volume\n"
            "2023-01-03,100.0,101.0,99.0,100.5,500000\n"
        )
        (tmp_path / "MSFT.csv").write_text(csv_content)

        with patch("yfinance.Ticker") as mock_yf:
            mock_ticker = MagicMock()
            mock_ticker.history.return_value = pd.DataFrame()
            mock_yf.return_value = mock_ticker

            with patch.object(svc.settings, "enable_csv_fallback", True):
                with patch.object(svc.settings, "csv_fallback_path", str(tmp_path)):
                    result = svc.fetch_prices(["MSFT"], "2023-01-01", "2023-01-31")

        assert "MSFT" in result.tickers_returned
        assert len(result.data["MSFT"]) == 1

    def test_raises_on_empty_tickers_list(self) -> None:
        with pytest.raises(ValueError, match="At least one ticker"):
            svc.fetch_prices([], "2023-01-01", "2023-01-31")

    def test_raises_on_invalid_date_format(self) -> None:
        with pytest.raises(ValueError, match="Invalid date format"):
            svc.fetch_prices(["AAPL"], "01-01-2023")

    def test_end_date_defaults_to_today(self) -> None:
        df = _make_ohlcv_df(["2023-01-03"])
        mock_ticker = MagicMock()
        mock_ticker.history.return_value = df

        with patch("yfinance.Ticker", return_value=mock_ticker):
            result = svc.fetch_prices(["AAPL"], "2023-01-01")

        from datetime import date
        assert result.end_date == date.today().isoformat()


# ---------------------------------------------------------------------------
# GET /api/v1/market-data/prices — endpoint tests
# ---------------------------------------------------------------------------


class TestGetPricesEndpoint:
    def test_returns_200_with_valid_ticker(self, client: TestClient) -> None:
        df = _make_ohlcv_df(["2023-01-03", "2023-01-04"])
        mock_ticker = MagicMock()
        mock_ticker.history.return_value = df

        with patch("yfinance.Ticker", return_value=mock_ticker):
            response = client.get(
                "/api/v1/market-data/prices",
                params={"tickers": "AAPL", "start_date": "2023-01-01", "end_date": "2023-01-31"},
            )

        assert response.status_code == 200
        body = response.json()
        assert "data" in body
        assert "AAPL" in body["data"]
        assert body["tickers_requested"] == ["AAPL"]
        assert body["tickers_returned"] == ["AAPL"]

    def test_returns_422_when_no_tickers(self, client: TestClient) -> None:
        response = client.get(
            "/api/v1/market-data/prices",
            params={"start_date": "2023-01-01"},
        )
        assert response.status_code == 422

    def test_accepts_comma_separated_tickers(self, client: TestClient) -> None:
        df = _make_ohlcv_df(["2023-01-03"])
        mock_ticker = MagicMock()
        mock_ticker.history.return_value = df

        with patch("yfinance.Ticker", return_value=mock_ticker):
            response = client.get(
                "/api/v1/market-data/prices",
                params={"tickers": "AAPL,SPY", "start_date": "2023-01-01", "end_date": "2023-01-31"},
            )

        assert response.status_code == 200
        body = response.json()
        assert set(body["tickers_requested"]) == {"AAPL", "SPY"}

    def test_accepts_repeated_tickers_param(self, client: TestClient) -> None:
        df = _make_ohlcv_df(["2023-01-03"])
        mock_ticker = MagicMock()
        mock_ticker.history.return_value = df

        with patch("yfinance.Ticker", return_value=mock_ticker):
            response = client.get(
                "/api/v1/market-data/prices?tickers=AAPL&tickers=SPY&start_date=2023-01-01&end_date=2023-01-31"
            )

        assert response.status_code == 200
        body = response.json()
        assert set(body["tickers_requested"]) == {"AAPL", "SPY"}

    def test_failed_tickers_absent_from_returned(self, client: TestClient) -> None:
        """When all tickers fail, the endpoint returns 404 with failure details."""
        with patch("yfinance.Ticker") as mock_yf:
            mock_ticker = MagicMock()
            mock_ticker.history.return_value = pd.DataFrame()
            mock_yf.return_value = mock_ticker

            with patch("app.services.market_data_service.settings") as mock_settings:
                mock_settings.enable_csv_fallback = False
                mock_settings.yfinance_timeout = 30
                mock_settings.csv_fallback_path = "data/fallback"

                response = client.get(
                    "/api/v1/market-data/prices",
                    params={
                        "tickers": "INVALID_TICKER_XYZ",
                        "start_date": "2023-01-01",
                        "end_date": "2023-01-31",
                    },
                )

        # All tickers failed → 404 with structured error detail
        assert response.status_code == 404
        body = response.json()
        detail = body["detail"]
        assert "INVALID_TICKER_XYZ" in detail["tickers_failed"]
        assert "INVALID_TICKER_XYZ" in detail["ticker_errors"]

    def test_response_shape_matches_model(self, client: TestClient) -> None:
        df = _make_ohlcv_df(["2023-01-03"])
        mock_ticker = MagicMock()
        mock_ticker.history.return_value = df

        with patch("yfinance.Ticker", return_value=mock_ticker):
            response = client.get(
                "/api/v1/market-data/prices",
                params={"tickers": "AAPL", "start_date": "2023-01-01", "end_date": "2023-01-31"},
            )

        body = response.json()
        assert "data" in body
        assert "start_date" in body
        assert "end_date" in body
        assert "tickers_requested" in body
        assert "tickers_returned" in body
        assert "tickers_failed" in body
        assert "ticker_errors" in body

        price_point = body["data"]["AAPL"][0]
        assert "date" in price_point
        assert "close" in price_point

    def test_returns_404_when_all_tickers_invalid(self, client: TestClient) -> None:
        """When every requested ticker fails, the endpoint must return 404."""
        with patch("yfinance.Ticker") as mock_yf:
            mock_ticker = MagicMock()
            mock_ticker.history.return_value = pd.DataFrame()
            mock_yf.return_value = mock_ticker

            with patch("app.services.market_data_service.settings") as mock_settings:
                mock_settings.enable_csv_fallback = False
                mock_settings.yfinance_timeout = 30
                mock_settings.csv_fallback_path = "data/fallback"

                response = client.get(
                    "/api/v1/market-data/prices",
                    params={
                        "tickers": "INVALID_TICKER_XYZ",
                        "start_date": "2023-01-01",
                        "end_date": "2023-01-31",
                    },
                )

        assert response.status_code == 404
        body = response.json()
        # FastAPI wraps HTTPException detail under "detail"
        detail = body["detail"]
        assert "tickers_failed" in detail
        assert "INVALID_TICKER_XYZ" in detail["tickers_failed"]
        assert "ticker_errors" in detail

    def test_returns_200_with_partial_results_when_some_tickers_invalid(self, client: TestClient) -> None:
        """When at least one ticker succeeds, the endpoint returns 200 with partial data."""
        good_df = _make_ohlcv_df(["2023-01-03"])
        empty_df = pd.DataFrame()

        def side_effect(ticker):
            mock = MagicMock()
            mock.history.return_value = good_df if ticker == "SPY" else empty_df
            return mock

        with patch("yfinance.Ticker", side_effect=side_effect):
            with patch("app.services.market_data_service.settings") as mock_settings:
                mock_settings.enable_csv_fallback = False
                mock_settings.yfinance_timeout = 30
                mock_settings.csv_fallback_path = "data/fallback"

                response = client.get(
                    "/api/v1/market-data/prices?tickers=SPY&tickers=INVALID_XYZ&start_date=2023-01-01&end_date=2023-01-31"
                )

        assert response.status_code == 200
        body = response.json()
        assert "SPY" in body["tickers_returned"]
        assert "INVALID_XYZ" in body["tickers_failed"]
        assert "INVALID_XYZ" in body["ticker_errors"]
        assert body["ticker_errors"]["INVALID_XYZ"]  # non-empty error message


# ---------------------------------------------------------------------------
# _fetch_from_yfinance — error reason tests
# ---------------------------------------------------------------------------


class TestFetchFromYfinanceErrorReasons:
    def test_returns_error_reason_for_empty_dataframe(self) -> None:
        """_fetch_from_yfinance must return a non-None error reason when yfinance returns empty data."""
        with patch("yfinance.Ticker") as mock_yf:
            mock_ticker = MagicMock()
            mock_ticker.history.return_value = pd.DataFrame()
            mock_yf.return_value = mock_ticker

            price_points, error_reason = svc._fetch_from_yfinance("INVALID", "2023-01-01", "2023-01-31")

        assert price_points is None
        assert error_reason is not None
        assert "INVALID" in error_reason

    def test_returns_error_reason_for_exception(self) -> None:
        """_fetch_from_yfinance must return a non-None error reason when yfinance raises."""
        with patch("yfinance.Ticker") as mock_yf:
            mock_ticker = MagicMock()
            mock_ticker.history.side_effect = ConnectionError("network timeout")
            mock_yf.return_value = mock_ticker

            price_points, error_reason = svc._fetch_from_yfinance("AAPL", "2023-01-01", "2023-01-31")

        assert price_points is None
        assert error_reason is not None
        assert "network timeout" in error_reason

    def test_returns_none_error_reason_on_success(self) -> None:
        """_fetch_from_yfinance must return None as the error reason on success."""
        df = _make_ohlcv_df(["2023-01-03", "2023-01-04"])
        with patch("yfinance.Ticker") as mock_yf:
            mock_ticker = MagicMock()
            mock_ticker.history.return_value = df
            mock_yf.return_value = mock_ticker

            price_points, error_reason = svc._fetch_from_yfinance("AAPL", "2023-01-01", "2023-01-31")

        assert price_points is not None
        assert error_reason is None


# ---------------------------------------------------------------------------
# fetch_prices — ticker_errors field tests
# ---------------------------------------------------------------------------


class TestFetchPricesTickerErrors:
    def test_ticker_errors_populated_for_failed_ticker(self) -> None:
        """fetch_prices must populate ticker_errors for each failed ticker."""
        with patch("yfinance.Ticker") as mock_yf:
            mock_ticker = MagicMock()
            mock_ticker.history.return_value = pd.DataFrame()
            mock_yf.return_value = mock_ticker

            with patch.object(svc.settings, "enable_csv_fallback", False):
                result = svc.fetch_prices(["INVALID_XYZ"], "2023-01-01", "2023-01-31")

        assert "INVALID_XYZ" in result.ticker_errors
        assert result.ticker_errors["INVALID_XYZ"]  # non-empty string

    def test_ticker_errors_empty_for_successful_ticker(self) -> None:
        """fetch_prices must not add an entry to ticker_errors for successful tickers."""
        df = _make_ohlcv_df(["2023-01-03"])
        with patch("yfinance.Ticker") as mock_yf:
            mock_ticker = MagicMock()
            mock_ticker.history.return_value = df
            mock_yf.return_value = mock_ticker

            result = svc.fetch_prices(["AAPL"], "2023-01-01", "2023-01-31")

        assert "AAPL" not in result.ticker_errors

    def test_ticker_errors_cleared_when_csv_fallback_succeeds(self, tmp_path) -> None:
        """When CSV fallback succeeds, the ticker must not appear in ticker_errors."""
        csv_content = (
            "Date,Open,High,Low,Close,Volume\n"
            "2023-01-03,100.0,101.0,99.0,100.5,500000\n"
        )
        (tmp_path / "MSFT.csv").write_text(csv_content)

        with patch("yfinance.Ticker") as mock_yf:
            mock_ticker = MagicMock()
            mock_ticker.history.return_value = pd.DataFrame()
            mock_yf.return_value = mock_ticker

            with patch.object(svc.settings, "enable_csv_fallback", True):
                with patch.object(svc.settings, "csv_fallback_path", str(tmp_path)):
                    result = svc.fetch_prices(["MSFT"], "2023-01-01", "2023-01-31")

        assert "MSFT" in result.tickers_returned
        assert "MSFT" not in result.ticker_errors
