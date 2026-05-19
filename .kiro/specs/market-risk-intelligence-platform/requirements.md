# AI-Powered Market & Risk Intelligence Platform

## Project Goal
Build a web-based financial analytics platform that helps users analyze portfolio risk, market exposure, and stress scenarios using real financial data and quantitative risk metrics.

The platform should simulate the type of analytics tools used by investment firms, risk teams, trading desks, and portfolio managers.

The system should prioritize:
- clean architecture
- readable analytics
- strong visualizations
- practical financial insights
- professional dashboard UX

---

# Core Features

## 1. Portfolio Management
Users should be able to:
- create a portfolio
- add/remove assets
- assign weights
- rebalance weights
- save portfolios locally

Supported assets for MVP:
- stocks
- ETFs

Example tickers:
- SPY
- QQQ
- AAPL
- MSFT
- XOM
- JPM

---

## 2. Historical Market Data
The system should:
- fetch historical price data
- support adjustable date ranges
- calculate daily returns
- handle missing values safely

Data sources:
- yfinance API
- mock CSV fallback if API unavailable

---

## 3. Risk Metrics Engine
The platform should calculate:

### Portfolio Metrics
- cumulative return
- annualized return
- annualized volatility
- Sharpe ratio
- beta vs benchmark
- correlation matrix
- concentration exposure

### Tail Risk Metrics
- Historical VaR (95%)
- Expected Shortfall / CVaR
- Maximum Drawdown

All formulas should be modular and documented.

---

## 4. Stress Testing Engine
The platform should simulate predefined stress scenarios.

Required scenarios:
- Equity market crash
- Oil shock
- Interest rate hike
- Risk-off macro shock

Stress tests should estimate:
- portfolio PnL impact
- percentage loss
- most impacted assets

---

## 5. Market Regime Detection
The system should classify market conditions into regimes such as:
- Risk-On
- Risk-Off
- High Volatility
- Inflationary
- Defensive

Regime classification can initially use simple rule-based logic.

Inputs may include:
- VIX
- SPY volatility
- bond yields
- DXY
- oil prices

---

## 6. AI Risk Commentary
The system should generate plain-English explanations of portfolio risk.

Examples:
- explain elevated volatility
- explain concentration risk
- explain high beta
- explain drawdown severity
- summarize stress test outcomes

Commentary should sound professional and understandable to non-technical users.

Initial implementation should use rule-based generation instead of external LLM APIs.

---

# Frontend Requirements

## Dashboard UI
The frontend should include:
- portfolio table
- risk metric cards
- portfolio performance chart
- drawdown chart
- correlation heatmap
- stress test panel
- AI commentary panel

Design goals:
- modern finance dashboard aesthetic
- responsive layout
- dark mode preferred
- interactive charts

---

# Backend Requirements

## Backend Framework
Use:
- Python
- FastAPI

Architecture should separate:
- routers
- services
- analytics logic
- models
- utilities

---

# Database Requirements

For MVP:
- SQLite acceptable

Future-ready for:
- PostgreSQL migration

---

# Technical Stack

## Backend
- FastAPI
- pandas
- numpy
- scipy

## Frontend
- React
- TypeScript
- TailwindCSS
- Recharts or Plotly

---

# Non-Functional Requirements

The project should:
- have clean modular structure
- include unit tests for financial calculations
- include error handling
- avoid hardcoded assumptions
- prioritize readability over overengineering

---

# Future Improvements (Phase 2)
Potential future features:
- live streaming market data
- news sentiment analysis
- earnings transcript summarization
- portfolio optimization
- Monte Carlo simulation
- options risk analytics
- AI chatbot assistant
- AWS deployment
- authentication system

---

# Target Users
This platform is intended for:
- finance students
- investment analysts
- risk analysts
- trading interns
- portfolio management learners

---

# Success Criteria
The MVP is successful if a user can:
1. Create a portfolio
2. Analyze risk metrics
3. Run stress scenarios
4. View charts and dashboards
5. Receive understandable AI-generated risk commentary