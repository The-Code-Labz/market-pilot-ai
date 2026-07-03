import React, { useEffect, useState } from 'react'
import api from '../services/api.ts'

interface Portfolio {
  cash: number
  equity: number
  day_pnl: number
  total_pnl: number
  positions: Array<{ symbol: string; quantity: number; average_cost: number; side: string }>
}

export default function Dashboard() {
  const [portfolio, setPortfolio] = useState<Portfolio | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/api/portfolio/paper').then((r) => {
      setPortfolio(r.data)
      setLoading(false)
    })
  }, [])

  if (loading) return <div className="text-zinc-500">Loading dashboard...</div>

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold">Dashboard</h1>
        <p className="text-zinc-400">Live overview of your paper trading account.</p>
      </header>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Metric label="Cash" value={`$${portfolio!.cash.toLocaleString(undefined, { maximumFractionDigits: 2 })}`} />
        <Metric label="Equity" value={`$${portfolio!.equity.toLocaleString(undefined, { maximumFractionDigits: 2 })}`} />
        <Metric
          label="Total PnL"
          value={`$${portfolio!.total_pnl.toLocaleString(undefined, { maximumFractionDigits: 2 })}`}
          tone={portfolio!.total_pnl >= 0 ? 'positive' : 'negative'}
        />
        <Metric label="Open Positions" value={portfolio!.positions.length.toString()} />
      </div>

      <section className="card">
        <h2 className="mb-4 text-lg font-medium">Open Positions</h2>
        {portfolio!.positions.length === 0 ? (
          <p className="text-zinc-500">No open positions. Use the Trade tab to place paper trades.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-zinc-500">
                <tr className="border-b border-zinc-800">
                  <th className="py-2">Symbol</th>
                  <th className="py-2">Side</th>
                  <th className="py-2">Quantity</th>
                  <th className="py-2">Avg Cost</th>
                </tr>
              </thead>
              <tbody>
                {portfolio!.positions.map((p) => (
                  <tr key={p.symbol} className="border-b border-zinc-800/50">
                    <td className="py-2 font-mono">{p.symbol}</td>
                    <td className="py-2 capitalize">{p.side}</td>
                    <td className="py-2">{p.quantity}</td>
                    <td className="py-2">${p.average_cost.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  )
}

function Metric({ label, value, tone }: { label: string; value: string; tone?: 'positive' | 'negative' }) {
  const color = tone === 'positive' ? 'text-emerald-400' : tone === 'negative' ? 'text-rose-400' : 'text-zinc-100'
  return (
    <div className="card">
      <p className="text-xs font-medium uppercase tracking-wider text-zinc-500">{label}</p>
      <p className={`mt-1 text-2xl font-semibold ${color}`}>{value}</p>
    </div>
  )
}
