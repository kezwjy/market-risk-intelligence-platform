# AI-Powered Market & Risk Intelligence Platform

A web-based financial analytics platform for portfolio risk analysis, market exposure assessment, and stress scenario simulation — built with the tools and methodologies used by investment firms, risk teams, and portfolio managers.

---

## Overview

This platform enables users to:

- Build and manage equity/ETF portfolios
- Analyze risk metrics (volatility, beta, VaR, CVaR, drawdown)
- Run predefined stress scenarios (equity crash, oil shock, rate hike, risk-off)
- Detect market regimes (Risk-On, Risk-Off, High Volatility, Inflationary, Defensive)
- Receive AI-generated plain-English risk commentary

---

## Tech Stack

### Backend
| Technology | Purpose |
|---|---|
| Python 3.11+ | Core language |
| FastAPI | REST API framework |
| pandas | Data manipulation |
| numpy | Numerical computing |
| scipy | Statistical functions |
| yfinance | Historical market data |
| SQLite | Local data persistence (MVP) |

### Frontend
| Technology | Purpose |
|---|---|
| React 18 | UI framework |
| TypeScript | Type safety |
| TailwindCSS | Styling |
| Recharts / Plotly | Interactive charts |
| React Router | Client-side routing |

---

## Project Structure

```
MarketRisk/
├── backend/
│   └── app/
│       ├── main.py           # FastAPI entry point
│       ├── routers/          # API route handlers
│       ├── services/         # Business logic
│       ├── analytics/        # Financial calculations
│       ├── models/           # Data models
│       ├── utils/            # Shared utilities
│       └── tests/            # Unit tests
├── frontend/
│   └── src/
│       ├── components/       # Reusable UI components
│       ├── pages/            # Dashboard pages
│       ├── hooks/            # Custom React hooks
│       └── api/              # API client layer
├── .env.example              # Environment variable template
├── .gitignore
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- Git

### Backend Setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.  
Interactive docs: `http://localhost:8000/docs`

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The dashboard will be available at `http://localhost:5173`.

### Environment Variables

Copy `.env.example` to `.env` and fill in the required values:

```bash
cp .env.example .env
```

---

## Features

### Portfolio Management
Create portfolios with custom asset weights across stocks and ETFs (SPY, QQQ, AAPL, MSFT, XOM, JPM, etc.).

### Risk Metrics
- Cumulative & annualized return
- Annualized volatility
- Sharpe ratio
- Beta vs benchmark (SPY)
- Correlation matrix
- Historical VaR (95%)
- Expected Shortfall / CVaR
- Maximum Drawdown

### Stress Testing
Simulate predefined macro scenarios and estimate portfolio PnL impact:
- Equity Market Crash
- Oil Price Shock
- Interest Rate Hike
- Risk-Off Macro Shock

### Market Regime Detection
Rule-based classification of current market conditions using VIX, SPY volatility, DXY, bond yields, and oil prices.

### AI Risk Commentary
Automated plain-English explanations of portfolio risk, concentration, drawdowns, and stress test outcomes.

---

## Running Tests

```bash
cd backend
pytest app/tests/ -v
```

---

## Target Users

- Finance students & learners
- Investment & risk analysts
- Trading interns
- Portfolio management practitioners

---

## Roadmap

- [ ] PostgreSQL migration
- [ ] Live market data streaming
- [ ] News sentiment analysis
- [ ] Monte Carlo simulation
- [ ] Portfolio optimization
- [ ] Options risk analytics
- [ ] AWS deployment
- [ ] Authentication system
- [ ] AI chatbot assistant

---

## License

MIT
