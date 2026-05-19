# AI-Powered Market & Risk Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18.3-61DAFB?style=flat&logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5.4-3178C6?style=flat&logo=typescript&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/TailwindCSS-3.4-06B6D4?style=flat&logo=tailwindcss&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-MVP-003B57?style=flat&logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)

A web-based financial analytics platform for portfolio risk analysis, market exposure assessment, and stress scenario simulation — built with the tools and methodologies used by investment firms, risk teams, and portfolio managers.

---

## Overview

This platform gives finance professionals and learners a hands-on environment to:

- **Build and manage** equity/ETF portfolios with custom asset weights
- **Analyze risk metrics** — volatility, beta, VaR, CVaR, drawdown, correlation
- **Run stress scenarios** — equity crash, oil shock, rate hike, risk-off macro
- **Detect market regimes** — Risk-On, Risk-Off, High Volatility, Inflationary, Defensive
- **Receive AI-generated commentary** — plain-English explanations of portfolio risk

The goal is to simulate the kind of analytics tooling used at investment firms and trading desks, in a clean, accessible web interface.

---

## Target Users

| User | Use Case |
|---|---|
| Finance students | Learn quantitative risk concepts hands-on |
| Investment analysts | Quickly assess portfolio risk exposure |
| Risk analysts | Run stress scenarios and review tail risk metrics |
| Trading interns | Explore market regime signals and beta dynamics |
| Portfolio management learners | Practice portfolio construction and rebalancing |

---

## Tech Stack

### Backend

| Technology | Version | Purpose |
|---|---|---|
| Python | 3.11+ | Core language |
| FastAPI | 0.111.0 | REST API framework |
| pandas | 2.2.2 | Data manipulation and time series |
| numpy | 1.26.4 | Numerical computing |
| scipy | 1.13.0 | Statistical functions |
| yfinance | 0.2.40 | Historical market data |
| SQLAlchemy | 2.0.30 | ORM and database abstraction |
| SQLite | — | Local data persistence (MVP) |
| Pydantic | 2.7.1 | Request/response validation |
| uvicorn | 0.29.0 | ASGI server |

### Frontend

| Technology | Version | Purpose |
|---|---|---|
| React | 18.3.1 | UI framework |
| TypeScript | 5.4.5 | Type safety |
| TailwindCSS | 3.4.4 | Utility-first styling |
| Recharts | 2.12.7 | Interactive financial charts |
| React Router | 6.23.1 | Client-side routing |
| Axios | 1.7.2 | HTTP client |
| Vite | 5.2.13 | Build tool and dev server |

---

## Architecture

```
MarketRisk/
├── backend/
│   └── app/
│       ├── main.py           # FastAPI app entry point, CORS, global handlers
│       ├── routers/          # API route handlers (one file per domain)
│       │   ├── portfolio.py
│       │   ├── market_data.py
│       │   ├── risk_metrics.py
│       │   ├── stress_testing.py
│       │   ├── regime.py
│       │   └── commentary.py
│       ├── services/         # Business logic and orchestration
│       │   ├── portfolio_service.py
│       │   └── market_data_service.py
│       ├── analytics/        # Pure financial calculation modules
│       │   ├── volatility.py
│       │   ├── beta.py
│       │   ├── var.py
│       │   ├── drawdown.py
│       │   └── correlation.py
│       ├── models/           # SQLAlchemy ORM models
│       │   ├── portfolio.py
│       │   └── market_data.py
│       ├── utils/            # Shared utilities (config, logging)
│       │   ├── config.py
│       │   └── logger.py
│       └── tests/            # pytest unit tests
├── frontend/
│   └── src/
│       ├── api/              # Axios client and TypeScript types
│       ├── pages/            # Top-level dashboard pages
│       │   ├── Dashboard.tsx
│       │   ├── Portfolio.tsx
│       │   ├── RiskMetrics.tsx
│       │   ├── StressTesting.tsx
│       │   ├── MarketRegime.tsx
│       │   └── Commentary.tsx
│       ├── App.tsx           # Root component and routing
│       └── main.tsx          # Entry point
├── .env.example              # Environment variable template
├── .gitignore
└── README.md
```

**Design principles:**
- Routers handle HTTP concerns only — no business logic
- Services orchestrate data fetching and analytics calls
- Analytics modules are pure functions — no I/O, fully testable
- Frontend API layer is isolated from UI components

---

## Features

### Portfolio Management
Create portfolios with custom asset weights across stocks and ETFs. Supported tickers include SPY, QQQ, AAPL, MSFT, XOM, JPM, and more. Weights are validated to sum to 100% before saving. Sample portfolios are seeded on startup for immediate exploration.

### Risk Metrics Engine
A full suite of quantitative risk metrics calculated from historical price data:

| Metric | Description |
|---|---|
| Cumulative Return | Total portfolio growth over the selected period |
| Annualized Volatility | Standard deviation of returns scaled to 252 trading days |
| Beta | Sensitivity to SPY benchmark movements |
| Sharpe Ratio | Risk-adjusted return (return per unit of volatility) |
| Historical VaR (95%) | Maximum expected daily loss at 95% confidence |
| Expected Shortfall | Average loss in the worst 5% of trading days |
| Maximum Drawdown | Worst peak-to-trough decline in portfolio value |
| Correlation Matrix | Pairwise asset correlations across the portfolio |

### Stress Testing
Simulate predefined macro scenarios and estimate portfolio PnL impact with per-asset breakdowns:

| Scenario | Description |
|---|---|
| Equity Market Crash | SPY -20%, QQQ -25%, Financials -18% |
| Oil Price Shock | Energy +12%, Airlines -8%, Broad market -3% |
| Interest Rate Hike | Long-duration bonds -10%, Growth equities -8%, Banks +3% |
| Risk-Off Macro Shock | Equities -15%, USD +5%, Gold +7% |

### Market Regime Detection
Rule-based classification of current market conditions using VIX, SPY volatility, DXY, bond yields, and oil prices. Returns one of five regimes: **Risk-On**, **Risk-Off**, **High Volatility**, **Inflationary**, or **Defensive**.

### AI Risk Commentary
Automated plain-English risk analysis generated from rule-based logic. Covers:
- Elevated volatility explanations
- High/low beta interpretation
- Concentration risk warnings
- Drawdown severity assessment
- Stress test outcome summaries

Output format: `{ "summary": "...", "insights": ["...", "..."] }`

---

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- Git

### 1. Clone the Repository

```bash
git clone <repository-url>
cd MarketRisk
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
# Edit .env with your preferred settings
```

### 3. Backend Setup

```bash
cd backend

# Create and activate a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the development server
uvicorn app.main:app --reload
```

The API will be available at **http://localhost:8000**  
Interactive API docs (Swagger UI): **http://localhost:8000/docs**  
Alternative docs (ReDoc): **http://localhost:8000/redoc**

### 4. Frontend Setup

Open a new terminal:

```bash
cd frontend
npm install
npm run dev
```

The dashboard will be available at **http://localhost:5173**

---

## API Reference

Base URL: `http://localhost:8000/api/v1`

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `GET` | `/portfolios` | List all portfolios |
| `POST` | `/portfolios` | Create a new portfolio |
| `GET` | `/portfolios/{id}` | Get portfolio by ID |
| `PUT` | `/portfolios/{id}` | Update portfolio |
| `DELETE` | `/portfolios/{id}` | Delete portfolio |
| `GET` | `/market-data/prices` | Fetch historical prices |
| `GET` | `/analytics/{id}/summary` | All risk metrics in one call |
| `GET` | `/analytics/{id}/volatility` | Volatility metrics |
| `GET` | `/analytics/{id}/beta` | Beta vs SPY |
| `GET` | `/analytics/{id}/var` | Value-at-Risk |
| `GET` | `/analytics/{id}/drawdown` | Drawdown series |
| `GET` | `/analytics/{id}/correlation` | Correlation matrix |
| `GET` | `/stress/scenarios` | List available scenarios |
| `POST` | `/stress/{id}/run` | Run a stress scenario |
| `GET` | `/regime/current` | Current market regime |
| `POST` | `/commentary/{id}` | Generate risk commentary |

---

## Running Tests

```bash
cd backend

# Run all tests
pytest app/tests/ -v

# Run a specific test file
pytest app/tests/test_volatility.py -v

# Run with coverage report
pytest app/tests/ --cov=app --cov-report=term-missing
```

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | SQLAlchemy database connection string | `sqlite:///./market_risk.db` |
| `ALLOWED_ORIGINS` | CORS allowed origins (comma-separated) | `http://localhost:5173` |
| `LOG_LEVEL` | Logging verbosity | `INFO` |

See `.env.example` for the full list.

---

## Roadmap

- [ ] PostgreSQL migration for production deployments
- [ ] Live market data streaming via WebSockets
- [ ] Monte Carlo simulation for portfolio risk
- [ ] Portfolio optimization (mean-variance, risk parity)
- [ ] News sentiment analysis integration
- [ ] Options risk analytics (Greeks)
- [ ] AI chatbot assistant for interactive risk Q&A
- [ ] AWS deployment with Docker
- [ ] Authentication and multi-user support

---

## License

MIT — see [LICENSE](LICENSE) for details.
