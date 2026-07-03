import React, { useEffect, useState } from 'react'
import api from '../services/api.ts'
import { useStore, type Strategy } from '../store/index.ts'

export default function BacktestPage() {
  const [strategies, setStrategies] = useState<Strategy[]>([])
  const [strategyId, setStrategyId] = useState('')
  const [symbol, setSymbol] = useState('AAPL')
  const [start, setStart] = useState('')
  const [end, setEnd] = useState('')
  const [result, setResult] = useState<any | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    api.get('/api/strategies').then((r) => {
      setStrategies(r.data)
      if (r.data.length) setStrategyId(String(r.data[0].id))
    })
    const today = new Date()
    const threeMonthsAgo = new Date()
    threeMonthsAgo.setMonth(today.getMonth() - 3)
    setEnd(today.toISOString().split('T')[0])
    setStart(threeMonthsAgo.toISOString().split('T')[0])
  }, [])

  const run = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    try {
      const r = await api.post('/api/backtest', {
        strategy_id: parseInt(strategyId),
        symbol: symbol.toUpperCase(),
        start_date: start,
        end_date: end,
        initial_capital: 10000,
      })
      setResult(r.data)
    } catch (err: any) {
      alert(err.response?.data?.detail || err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold">Backtest</h1>
        <p className="text-zinc-400">Run a naive momentum backtest on any symbol to sanity-check a strategy.</p>
      </header>

      <form onSubmit={run} className="card space-y-4">
        <div className="grid gap-4 md:grid-cols-4">
          <div>
            <label className="label">Strategy</label>
            <select value={strategyId} onChange={(e) => setStrategyId(e.target.value)} className="input">
              {strategies.map((s) => (
                <option key={s.id} value={s.id}>{s.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">Symbol</label>
            <input value={symbol} onChange={(e) => setSymbol(e.target.value)} className="input" />
          </div>
          <div>
            <label className="label">Start Date</label>
            <input type="date" value={start} onChange={(e) => setStart(e.target.value)} className="input" />
          </div>
          <div>
            <label className="label">End Date</label>
            <input type="date" value={end} onChange={(e) => setEnd(e.target.value)} className="input" />
          </div>
        </div>
        <button type="submit" className="btn-primary" disabled={loading}>
          {loading ? 'Running...' : 'Run Backtest'}
        </button>
      </form>

      {result && (
        <section className="card">
          <h2 className="mb-4 text-lg font-medium">Results: {result.symbol}</h2>
          <div className="mb-6 grid grid-cols-2 gap-4 md:grid-cols-4">
            <Metric label="Total Return" value={`${result.total_return_pct}%`} />
            <Metric label="Trades" value={result.trades} />
            <Metric label="Win Rate" value={`${result.win_rate_pct}%`} />
            <Metric label="Max Drawdown" value={`${result.max_drawdown_pct}%`} />
          </div>
          <div className="h-64 w-full">
            <EquityCurve data={result.equity_curve || []} />
          </div>
        </section>
      )}
    </div>
  )
}

function Metric({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="rounded-lg bg-zinc-950/50 p-3">
      <p className="text-xs text-zinc-500">{label}</p>
      <p className="text-xl font-semibold">{value}</p>
    </div>
  )
}

function EquityCurve({ data }: { data: Array<{ date: string; equity: number }> }) {
  const min = Math.min(...data.map((d) => d.equity))
  const max = Math.max(...data.map((d) => d.equity))
  const range = max - min || 1
  return (
    <svg viewBox="0 0 1000 200" className="h-full w-full overflow-visible">
      <defs>
        <linearGradient id="equityFill" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#3478f6" stopOpacity="0.3" />
          <stop offset="100%" stopColor="#3478f6" stopOpacity="0" />
        </linearGradient>
      </defs>
      <rect width="1000" height="200" fill="#09090b" rx="8" />
      {data.length > 1 && (
        <>
          <path
            d={data
              .map((d, i) => {
                const x = (i / (data.length - 1)) * 1000
                const y = 200 - ((d.equity - min) / range) * 180 - 10
                return `${i === 0 ? 'M' : 'L'} ${x} ${y}`
              })
              .join(' ')}
            fill="none"
            stroke="#3478f6"
            strokeWidth="2"
          />
          <path
            d={data
              .map((d, i) => {
                const x = (i / (data.length - 1)) * 1000
                const y = 200 - ((d.equity - min) / range) * 180 - 10
                return `${i === 0 ? 'M' : 'L'} ${x} ${y}`
              })
              .join(' ') + ` L 1000 200 L 0 200 Z`}
            fill="url(#equityFill)"
          />
        </>
      )}
    </svg>
  )
}
