import React, { useEffect, useState } from 'react'
import api from '../services/api.ts'
import { useStore, type Strategy } from '../store/index.ts'

export default function StrategiesPage() {
  const [items, setItems] = useState<Strategy[]>([])
  const [showForm, setShowForm] = useState(false)
  const refreshTick = useStore((s) => s.refreshTick)

  useEffect(() => {
    api.get('/api/strategies').then((r) => setItems(r.data))
  }, [refreshTick])

  return (
    <div className="space-y-6">
      <header className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Strategies</h1>
          <p className="text-zinc-400">Define entry/exit rules, risk limits, and target symbols.</p>
        </div>
        <button onClick={() => setShowForm(!showForm)} className="btn-primary">
          {showForm ? 'Cancel' : 'New Strategy'}
        </button>
      </header>

      {showForm && <StrategyForm onDone={() => { setShowForm(false); useStore.getState().refresh() }} />}

      <div className="grid gap-4 md:grid-cols-2">
        {items.map((s) => (
          <div key={s.id} className="card">
            <div className="mb-2 flex items-center justify-between">
              <h3 className="text-lg font-medium">{s.name}</h3>
              <span className="rounded-full bg-zinc-800 px-2 py-0.5 text-xs text-zinc-300">
                {s.broker_adapter}
              </span>
            </div>
            <p className="mb-3 text-sm text-zinc-400">{s.description}</p>
            <div className="grid grid-cols-2 gap-2 text-sm">
              <div className="rounded bg-zinc-950/50 p-2">
                <span className="text-zinc-500">Risk/trade</span>
                <div className="font-mono">{s.risk_per_trade_pct}%</div>
              </div>
              <div className="rounded bg-zinc-950/50 p-2">
                <span className="text-zinc-500">Max positions</span>
                <div className="font-mono">{s.max_positions}</div>
              </div>
            </div>
            {s.symbols.length > 0 && (
              <div className="mt-3 flex flex-wrap gap-2">
                {s.symbols.map((sym) => (
                  <span key={sym} className="rounded bg-zinc-800 px-2 py-0.5 text-xs font-mono text-zinc-300">
                    {sym}
                  </span>
                ))}
              </div>
            )}
          </div>
        ))}
        {items.length === 0 && <p className="text-zinc-500">No strategies yet.</p>}
      </div>
    </div>
  )
}

function StrategyForm({ onDone }: { onDone: () => void }) {
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [symbols, setSymbols] = useState('')
  const [entry, setEntry] = useState('')
  const [exit, setExit] = useState('')
  const [risk, setRisk] = useState(1)
  const [loading, setLoading] = useState(false)

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    try {
      await api.post('/api/strategies', {
        name,
        description,
        symbols: symbols.split(',').map((s) => s.trim().toUpperCase()).filter(Boolean),
        entry_rules: entry.split('\n').map((s) => s.trim()).filter(Boolean),
        exit_rules: exit.split('\n').map((s) => s.trim()).filter(Boolean),
        risk_per_trade_pct: risk,
        max_positions: 5,
        timeframes: ['1d'],
        auto_trade: false,
        broker_adapter: 'paper',
      })
      onDone()
    } catch (err: any) {
      alert(err.response?.data?.detail || err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={submit} className="card space-y-4">
      <div className="grid gap-4 md:grid-cols-2">
        <div>
          <label className="label">Name</label>
          <input value={name} onChange={(e) => setName(e.target.value)} className="input" required />
        </div>
        <div>
          <label className="label">Symbols (comma separated)</label>
          <input value={symbols} onChange={(e) => setSymbols(e.target.value)} className="input" placeholder="AAPL, SPY, TSLA" />
        </div>
      </div>
      <div>
        <label className="label">Description</label>
        <textarea value={description} onChange={(e) => setDescription(e.target.value)} className="input h-20" required />
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        <div>
          <label className="label">Entry Rules (one per line)</label>
          <textarea value={entry} onChange={(e) => setEntry(e.target.value)} className="input h-24" />
        </div>
        <div>
          <label className="label">Exit Rules (one per line)</label>
          <textarea value={exit} onChange={(e) => setExit(e.target.value)} className="input h-24" />
        </div>
      </div>
      <div className="grid gap-4 md:grid-cols-3">
        <div>
          <label className="label">Risk per trade (%)</label>
          <input type="number" min={0.1} max={100} step={0.1} value={risk} onChange={(e) => setRisk(parseFloat(e.target.value))} className="input" />
        </div>
      </div>
      <button type="submit" className="btn-primary" disabled={loading}>
        {loading ? 'Saving...' : 'Save Strategy'}
      </button>
    </form>
  )
}
