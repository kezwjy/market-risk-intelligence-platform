import { BrowserRouter, NavLink, Outlet, Route, Routes } from 'react-router-dom'
import clsx from 'clsx'
import Dashboard from './pages/Dashboard'
import Portfolio from './pages/Portfolio'
import RiskMetrics from './pages/RiskMetrics'
import StressTesting from './pages/StressTesting'
import MarketRegime from './pages/MarketRegime'
import Commentary from './pages/Commentary'

// ─── Nav items ────────────────────────────────────────────────────────────────

interface NavItem {
  label: string
  to: string
  icon: string
}

const NAV_ITEMS: NavItem[] = [
  { label: 'Dashboard',      to: '/',               icon: '▦' },
  { label: 'Portfolio',      to: '/portfolio',      icon: '◈' },
  { label: 'Risk Metrics',   to: '/risk-metrics',   icon: '◉' },
  { label: 'Stress Testing', to: '/stress-testing', icon: '⚡' },
  { label: 'Market Regime',  to: '/market-regime',  icon: '◎' },
  { label: 'Commentary',     to: '/commentary',     icon: '✦' },
]

// ─── Sidebar ──────────────────────────────────────────────────────────────────

function Sidebar() {
  return (
    <aside className="flex flex-col w-60 min-h-screen bg-slate-900 border-r border-slate-700/60 shrink-0">
      {/* Logo / brand */}
      <div className="px-5 py-5 border-b border-slate-700/60">
        <div className="flex items-center gap-2">
          <span className="text-emerald-400 text-xl font-bold">◈</span>
          <div>
            <p className="text-slate-100 text-sm font-semibold leading-tight">Market Risk</p>
            <p className="text-slate-500 text-xs">Intelligence Platform</p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-0.5">
        {NAV_ITEMS.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === '/'}
            className={({ isActive }) =>
              clsx(
                'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors',
                isActive
                  ? 'bg-emerald-500/10 text-emerald-400 font-medium'
                  : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800',
              )
            }
          >
            <span className="text-base leading-none">{item.icon}</span>
            {item.label}
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="px-5 py-4 border-t border-slate-700/60">
        <p className="text-slate-600 text-xs">v0.1.0 — MVP</p>
      </div>
    </aside>
  )
}

// ─── Shell layout (sidebar + content) ────────────────────────────────────────

function Shell() {
  return (
    <div className="flex min-h-screen bg-slate-900 text-slate-100">
      <Sidebar />
      <main className="flex-1 overflow-auto">
        <Outlet />
      </main>
    </div>
  )
}

// ─── App ──────────────────────────────────────────────────────────────────────

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Shell />}>
          <Route index element={<Dashboard />} />
          <Route path="portfolio"      element={<Portfolio />} />
          <Route path="risk-metrics"   element={<RiskMetrics />} />
          <Route path="stress-testing" element={<StressTesting />} />
          <Route path="market-regime"  element={<MarketRegime />} />
          <Route path="commentary"     element={<Commentary />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
