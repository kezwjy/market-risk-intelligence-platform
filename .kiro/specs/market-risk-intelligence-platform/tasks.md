# Implementation Tasks

## Task 1: Initialize Repository
Set up the base project structure, Git repository, and root-level configuration files.

- [x] 1.1 Create `backend/` and `frontend/` directories with placeholder `.gitkeep` files
- [x] 1.2 Initialize a Git repository at the workspace root
- [x] 1.3 Create a professional `README.md` with project overview, tech stack, and setup instructions
- [x] 1.4 Create a comprehensive `.gitignore` covering Python, Node.js, environment files, and IDE files
- [x] 1.5 Create `.env.example` documenting all required environment variables

**Deliverable:** Clean project structure with git initialized.

---

## Task 2: Backend Setup
Set up the FastAPI backend with modular folder structure, routing, and CORS.

**Depends on:** Task 1

- [x] 2.1 Create `backend/app/main.py` with FastAPI app instance and CORS middleware
- [x] 2.2 Create folder structure: `routers/`, `services/`, `analytics/`, `models/`, `utils/`, `tests/`
- [x] 2.3 Add `__init__.py` files to all packages
- [x] 2.4 Create `backend/requirements.txt` with all Python dependencies (fastapi, uvicorn, pandas, numpy, scipy, yfinance, sqlalchemy, pydantic)
- [x] 2.5 Create a health-check endpoint `GET /health` returning `{ "status": "ok" }`

**Deliverable:** Running FastAPI server at `http://localhost:8000`.

---

## Task 3: Frontend Setup
Set up the React + TypeScript frontend with TailwindCSS and routing.

**Depends on:** Task 1

- [x] 3.1 Scaffold a Vite + React + TypeScript project inside `frontend/`
- [x] 3.2 Install and configure TailwindCSS
- [x] 3.3 Install React Router and set up basic routing
- [x] 3.4 Create a dark-mode dashboard shell layout with sidebar and main content area
- [x] 3.5 Create an `api/` folder with an Axios or fetch-based API client pointing to the backend

**Deliverable:** Running frontend app at `http://localhost:5173`.

---

## Task 4: Historical Price Fetching
Build the market data service that fetches historical prices via yfinance with a CSV fallback.

**Depends on:** Task 2

- [x] 4.1 Create `backend/app/services/market_data.py` with a `fetch_prices(tickers, start, end)` function using yfinance
- [x] 4.2 Add support for adjustable date ranges and multiple tickers in a single call
- [x] 4.3 Implement graceful error handling for invalid or delisted tickers
- [x] 4.4 Add CSV fallback loader that reads from `data/fallback/` when yfinance is unavailable
- [x] 4.5 Create `GET /api/v1/market-data/prices` endpoint accepting `tickers`, `start_date`, `end_date` query params

**Deliverable:** API endpoint returning historical OHLCV price data as JSON.

---

## Task 5: Returns Processing
Build the returns processing module used by all downstream analytics.

**Depends on:** Task 4

- [x] 5.1 Create `backend/app/analytics/returns.py` with `calculate_daily_returns(prices_df)` function
- [ ] 5.2 Implement forward-fill and drop-NA strategies for missing value handling
- [ ] 5.3 Implement date-alignment normalization across multiple assets (inner join on dates)
- [ ] 5.4 Add utility to compute log returns as an alternative to simple returns

**Deliverable:** Reusable returns processing functions used by all analytics modules.

---

## Task 6: Portfolio Engine
Build portfolio creation, weight management, and weighted return aggregation.

**Depends on:** Task 5

- [ ] 6.1 Create `backend/app/models/portfolio.py` with SQLAlchemy `Portfolio` and `PortfolioAsset` models
- [ ] 6.2 Create `backend/app/services/portfolio_service.py` with CRUD operations (create, read, update, delete)
- [ ] 6.3 Implement weight validation (weights must sum to 1.0 ± 0.001)
- [ ] 6.4 Implement `calculate_portfolio_returns(asset_returns_df, weights)` for weighted daily returns
- [ ] 6.5 Implement cumulative portfolio performance and benchmark (SPY) comparison
- [ ] 6.6 Seed 2–3 sample portfolios on startup for demo purposes

**Deliverable:** Portfolio creation workflow with weighted return calculation.

---

## Task 7: Volatility Analytics
Implement daily, annualized, and rolling volatility calculations.

**Depends on:** Task 5

- [ ] 7.1 Create `backend/app/analytics/volatility.py`
- [ ] 7.2 Implement `daily_volatility(returns)` using standard deviation
- [ ] 7.3 Implement `annualized_volatility(returns, trading_days=252)`
- [ ] 7.4 Implement `rolling_volatility(returns, window=30)` returning a time series

**Deliverable:** Volatility analytics module.

---

## Task 8: Beta Analytics
Implement beta calculation against the SPY benchmark.

**Depends on:** Task 5

- [ ] 8.1 Create `backend/app/analytics/beta.py`
- [ ] 8.2 Implement `calculate_beta(portfolio_returns, benchmark_returns)` using covariance/variance
- [ ] 8.3 Implement `rolling_beta(portfolio_returns, benchmark_returns, window=60)`

**Deliverable:** Beta analytics module.

---

## Task 9: VaR and Expected Shortfall
Implement historical Value-at-Risk and Expected Shortfall at 95% confidence.

**Depends on:** Task 5

- [ ] 9.1 Create `backend/app/analytics/var.py`
- [ ] 9.2 Implement `historical_var(returns, confidence=0.95)` using the percentile method
- [ ] 9.3 Implement `expected_shortfall(returns, confidence=0.95)` as the mean of losses beyond VaR
- [ ] 9.4 Ensure both functions work at portfolio level (single return series input)

**Deliverable:** VaR and Expected Shortfall modules.

---

## Task 10: Maximum Drawdown
Implement drawdown analytics including running drawdown series and worst peak-to-trough.

**Depends on:** Task 5

- [ ] 10.1 Create `backend/app/analytics/drawdown.py`
- [ ] 10.2 Implement `calculate_drawdown_series(cumulative_returns)` returning a time series of drawdowns
- [ ] 10.3 Implement `max_drawdown(cumulative_returns)` returning the worst peak-to-trough percentage

**Deliverable:** Drawdown analytics module.

---

## Task 11: Correlation Matrix
Implement asset correlation matrix calculation.

**Depends on:** Task 5

- [ ] 11.1 Create `backend/app/analytics/correlation.py`
- [ ] 11.2 Implement `correlation_matrix(returns_df)` returning a DataFrame of pairwise correlations
- [ ] 11.3 Ensure output is serializable to JSON (convert to dict of dicts)

**Deliverable:** Correlation analytics module.

---

## Task 12: Stress Testing Engine
Build the stress testing framework and implement all four predefined scenarios.

**Depends on:** Task 6

- [ ] 12.1 Create `backend/app/analytics/stress.py` with a scenario configuration system
- [ ] 12.2 Define scenario schema: `{ name, description, shocks: { ticker_or_sector: pct_change } }`
- [ ] 12.3 Implement `apply_scenario(portfolio, scenario)` returning PnL impact and per-asset breakdown
- [ ] 12.4 Implement **Equity Market Crash** scenario (SPY -20%, QQQ -25%, Financials -18%)
- [ ] 12.5 Implement **Oil Shock** scenario (Energy +12%, Airlines -8%, Broad market -3%)
- [ ] 12.6 Implement **Rate Hike** scenario (Long-duration -10%, Growth equities -8%, Banks +3%)
- [ ] 12.7 Implement **Risk-Off Macro** scenario (Equities -15%, USD +5%, Gold +7%)

**Deliverable:** Stress testing framework with four scenarios.

---

## Task 13: Market Regime Detection
Build the rule-based market regime classifier.

**Depends on:** Task 4

- [ ] 13.1 Create `backend/app/analytics/regime.py`
- [ ] 13.2 Define regime rules using thresholds on VIX, SPY volatility, DXY, bond yields, and oil prices
- [ ] 13.3 Implement `classify_regime(market_indicators)` returning one of: Risk-On, Risk-Off, High Volatility, Inflationary, Defensive
- [ ] 13.4 Add a `GET /api/v1/regime/current` endpoint that fetches latest indicator values and returns the regime

**Deliverable:** Rule-based regime classifier with API endpoint.

---

## Task 14: AI Risk Commentary Engine
Build the rule-based plain-English commentary generator.

**Depends on:** Task 7, Task 8, Task 9, Task 10, Task 12

- [ ] 14.1 Create `backend/app/services/commentary.py`
- [ ] 14.2 Implement commentary rules for elevated volatility (e.g., vol > 20% → specific message)
- [ ] 14.3 Implement commentary rules for high beta (beta > 1.3), low beta (beta < 0.5)
- [ ] 14.4 Implement commentary rules for concentration risk (single asset weight > 40%)
- [ ] 14.5 Implement commentary rules for drawdown severity (drawdown > 10%, > 20%)
- [ ] 14.6 Implement commentary summarizing stress test outcomes (worst scenario, most impacted asset)
- [ ] 14.7 Return output as `{ "summary": "...", "insights": ["...", "..."] }`

**Deliverable:** Commentary generation module.

---

## Task 15: Backend API — Portfolio Routes
Create the full CRUD API for portfolio management.

**Depends on:** Task 6

- [ ] 15.1 Create `backend/app/routers/portfolio.py`
- [ ] 15.2 `POST /api/v1/portfolios` — create a new portfolio
- [ ] 15.3 `GET /api/v1/portfolios/{id}` — retrieve a portfolio by ID
- [ ] 15.4 `PUT /api/v1/portfolios/{id}` — update portfolio assets/weights
- [ ] 15.5 `DELETE /api/v1/portfolios/{id}` — delete a portfolio
- [ ] 15.6 `GET /api/v1/portfolios` — list all portfolios

**Deliverable:** Portfolio CRUD API routes.

---

## Task 16: Backend API — Risk Metrics Routes
Create API endpoints for all risk analytics.

**Depends on:** Task 7, Task 8, Task 9, Task 10, Task 11

- [ ] 16.1 Create `backend/app/routers/analytics.py`
- [ ] 16.2 `GET /api/v1/analytics/{portfolio_id}/volatility`
- [ ] 16.3 `GET /api/v1/analytics/{portfolio_id}/beta`
- [ ] 16.4 `GET /api/v1/analytics/{portfolio_id}/var`
- [ ] 16.5 `GET /api/v1/analytics/{portfolio_id}/expected-shortfall`
- [ ] 16.6 `GET /api/v1/analytics/{portfolio_id}/drawdown`
- [ ] 16.7 `GET /api/v1/analytics/{portfolio_id}/correlation`
- [ ] 16.8 `GET /api/v1/analytics/{portfolio_id}/summary` — returns all metrics in one call

**Deliverable:** Risk analytics API routes.

---

## Task 17: Backend API — Stress Testing Routes
Create API endpoints for stress scenario execution.

**Depends on:** Task 12

- [ ] 17.1 Create `backend/app/routers/stress.py`
- [ ] 17.2 `GET /api/v1/stress/scenarios` — list all available scenarios
- [ ] 17.3 `POST /api/v1/stress/{portfolio_id}/run` — run a named scenario against a portfolio

**Deliverable:** Stress testing API routes.

---

## Task 18: Backend API — Commentary Route
Create the commentary generation endpoint.

**Depends on:** Task 14

- [ ] 18.1 Create `backend/app/routers/commentary.py`
- [ ] 18.2 `POST /api/v1/commentary/{portfolio_id}` — generate and return risk commentary

**Deliverable:** Commentary API route.

---

## Task 19: Frontend — Portfolio Input UI
Build the interactive portfolio creation and editing interface.

**Depends on:** Task 3, Task 15

- [ ] 19.1 Create `PortfolioEditor` component with a table of ticker + weight rows
- [ ] 19.2 Add "Add Asset" button to append new rows
- [ ] 19.3 Add "Remove" button per row
- [ ] 19.4 Add real-time weight validation (show error if weights don't sum to 100%)
- [ ] 19.5 Wire "Save Portfolio" button to `POST /api/v1/portfolios`
- [ ] 19.6 Add a portfolio selector dropdown to switch between saved portfolios

**Deliverable:** Interactive portfolio table component.

---

## Task 20: Frontend — Risk Metrics Cards
Build the summary metrics dashboard cards.

**Depends on:** Task 3, Task 16

- [ ] 20.1 Create a `MetricCard` reusable component (label, value, unit, color indicator)
- [ ] 20.2 Display cards for: Cumulative Return, Annualized Volatility, Beta, VaR (95%), Expected Shortfall, Max Drawdown
- [ ] 20.3 Color-code values (green for positive return, red for high risk metrics)
- [ ] 20.4 Wire cards to `GET /api/v1/analytics/{portfolio_id}/summary`

**Deliverable:** Dashboard metric cards.

---

## Task 21: Frontend — Performance and Drawdown Charts
Build the portfolio performance and drawdown visualizations.

**Depends on:** Task 3, Task 16

- [ ] 21.1 Create `PerformanceChart` component using Recharts `LineChart`
- [ ] 21.2 Plot portfolio cumulative return vs SPY benchmark overlay
- [ ] 21.3 Create `DrawdownChart` component showing the drawdown time series as an area chart
- [ ] 21.4 Add date range selector (1M, 3M, 6M, 1Y, All)

**Deliverable:** Interactive performance and drawdown charts.

---

## Task 22: Frontend — Correlation Heatmap
Build the correlation matrix heatmap visualization.

**Depends on:** Task 3, Task 16

- [ ] 22.1 Create `CorrelationHeatmap` component
- [ ] 22.2 Render a color-coded grid where cell color maps to correlation value (-1 to +1)
- [ ] 22.3 Show ticker labels on both axes
- [ ] 22.4 Wire to `GET /api/v1/analytics/{portfolio_id}/correlation`

**Deliverable:** Correlation heatmap component.

---

## Task 23: Frontend — Stress Test Dashboard
Build the stress scenario selection and results interface.

**Depends on:** Task 3, Task 17

- [ ] 23.1 Create `StressTestPanel` component
- [ ] 23.2 Fetch and display available scenarios from `GET /api/v1/stress/scenarios`
- [ ] 23.3 Add scenario selection buttons/tabs
- [ ] 23.4 Display results: total portfolio PnL impact (%), per-asset impact table, most impacted asset highlight
- [ ] 23.5 Wire "Run Scenario" to `POST /api/v1/stress/{portfolio_id}/run`

**Deliverable:** Stress testing dashboard.

---

## Task 24: Frontend — Market Regime and AI Commentary Panel
Build the regime signal display and AI commentary section.

**Depends on:** Task 3, Task 13, Task 18

- [ ] 24.1 Create `RegimeBadge` component showing current regime with color coding (green=Risk-On, red=Risk-Off, orange=High Vol, etc.)
- [ ] 24.2 Wire to `GET /api/v1/regime/current`
- [ ] 24.3 Create `CommentaryPanel` component displaying executive summary and bullet insights
- [ ] 24.4 Wire to `POST /api/v1/commentary/{portfolio_id}`
- [ ] 24.5 Add "Refresh Commentary" button

**Deliverable:** Regime badge and AI commentary panel.

---

## Task 25: Unit Tests — Financial Analytics
Add unit tests for all financial calculation modules.

**Depends on:** Task 7, Task 8, Task 9, Task 10, Task 11, Task 12

- [ ] 25.1 Create `backend/app/tests/test_volatility.py` — test daily and annualized vol with known inputs
- [ ] 25.2 Create `backend/app/tests/test_beta.py` — test beta calculation with synthetic correlated series
- [ ] 25.3 Create `backend/app/tests/test_var.py` — test VaR and ES with a known return distribution
- [ ] 25.4 Create `backend/app/tests/test_drawdown.py` — test max drawdown with a known price series
- [ ] 25.5 Create `backend/app/tests/test_stress.py` — test scenario application with a mock portfolio

**Deliverable:** Financial analytics test suite.

---

## Task 26: Error Handling and Validation
Add robust error handling and input validation across the backend.

**Depends on:** Task 15, Task 16, Task 17, Task 18

- [ ] 26.1 Add Pydantic request validation to all POST/PUT endpoints
- [ ] 26.2 Return structured error responses `{ "error": "...", "detail": "..." }` with appropriate HTTP status codes
- [ ] 26.3 Handle invalid ticker symbols gracefully (return 422 with clear message)
- [ ] 26.4 Handle missing or insufficient price data (fewer than 30 data points)
- [ ] 26.5 Add global exception handler in `main.py` for unhandled errors

**Deliverable:** Stable, validated backend responses.

---

## Task 27: UI Polish and Dark Mode
Finalize dashboard aesthetics, responsive layout, and dark mode styling.

**Depends on:** Task 19, Task 20, Task 21, Task 22, Task 23, Task 24

- [ ] 27.1 Apply consistent spacing and typography across all components using TailwindCSS
- [ ] 27.2 Ensure responsive layout works on 1280px, 1440px, and 1920px widths
- [ ] 27.3 Finalize dark mode color palette (background, card, text, accent colors)
- [ ] 27.4 Add loading skeletons for async data fetches
- [ ] 27.5 Add empty state messages when no portfolio is selected

**Deliverable:** Polished, responsive dark-mode dashboard.

---

## Task 28: Documentation
Write the final project documentation.

**Depends on:** Task 27, Task 25

- [ ] 28.1 Update `README.md` with complete setup guide (backend + frontend)
- [ ] 28.2 Add architecture section explaining the module structure
- [ ] 28.3 Add feature overview with descriptions of each analytics module
- [ ] 28.4 Add a "Running Tests" section
- [ ] 28.5 Add placeholder for screenshots

**Deliverable:** Professional README.
