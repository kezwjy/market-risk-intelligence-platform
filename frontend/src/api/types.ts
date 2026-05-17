// ─── Portfolio ────────────────────────────────────────────────────────────────

export interface Asset {
  ticker: string
  weight: number // 0–1
  name?: string
}

export interface Portfolio {
  id: string
  name: string
  assets: Asset[]
  createdAt?: string
  updatedAt?: string
}

export interface PortfolioWeights {
  [ticker: string]: number
}

// ─── Risk Metrics ─────────────────────────────────────────────────────────────

export interface RiskMetrics {
  volatility: number          // annualized volatility (decimal, e.g. 0.18 = 18%)
  beta: number                // beta vs benchmark (SPY)
  var95: number               // 95% historical VaR (decimal, negative = loss)
  cvar95: number              // 95% Expected Shortfall / CVaR (decimal)
  maxDrawdown: number         // maximum drawdown (decimal, negative)
  sharpeRatio: number         // annualized Sharpe ratio
  cumulativeReturn: number    // total cumulative return (decimal)
  annualizedReturn: number    // annualized return (decimal)
}

// ─── Stress Testing ───────────────────────────────────────────────────────────

export interface StressScenario {
  id: string
  name: string
  description: string
  shocks: Record<string, number> // ticker -> shock magnitude (decimal)
}

export interface StressResult {
  scenarioId: string
  scenarioName: string
  portfolioImpact: number           // total portfolio PnL impact (decimal)
  portfolioImpactPct: number        // percentage loss
  assetImpacts: AssetImpact[]
}

export interface AssetImpact {
  ticker: string
  shock: number           // applied shock (decimal)
  weightedImpact: number  // weight * shock
}

// ─── Market Regime ────────────────────────────────────────────────────────────

export type RegimeLabel =
  | 'Risk-On'
  | 'Risk-Off'
  | 'High Volatility'
  | 'Inflationary'
  | 'Defensive'

export interface MarketRegime {
  regime: RegimeLabel
  confidence: number        // 0–1
  signals: RegimeSignal[]
  detectedAt?: string
}

export interface RegimeSignal {
  name: string              // e.g. "VIX", "SPY Volatility"
  value: number
  interpretation: string    // e.g. "elevated", "normal"
}

// ─── Commentary ───────────────────────────────────────────────────────────────

export interface Commentary {
  summary: string
  insights: string[]
  riskLevel: 'Low' | 'Moderate' | 'High' | 'Very High'
  generatedAt?: string
}

// ─── API Response Wrappers ────────────────────────────────────────────────────

export interface ApiResponse<T> {
  data: T
  message?: string
}

export interface ApiError {
  detail: string
  status?: number
}

// ─── Historical Data ──────────────────────────────────────────────────────────

export interface PricePoint {
  date: string
  price: number
}

export interface HistoricalPrices {
  ticker: string
  prices: PricePoint[]
}

export interface ReturnPoint {
  date: string
  portfolioReturn: number
  benchmarkReturn?: number
  cumulativePortfolio: number
  cumulativeBenchmark?: number
}

// ─── Correlation ──────────────────────────────────────────────────────────────

export interface CorrelationMatrix {
  tickers: string[]
  matrix: number[][]  // NxN correlation values
}
