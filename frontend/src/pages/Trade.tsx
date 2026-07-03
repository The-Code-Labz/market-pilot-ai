import React, { useEffect, useState } from 'react'
import api from '../services/api.ts'

export default function TradePage() {
  const [symbol, setSymbol] = useState('AAPL')
  const [side, setSide] = useState<'long' | 'short'>('long')
  const [quantity, setQuantity] = useState(10)
  const [price, setPrice] = useState<any | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    api.get(`/api/market/price/${symbol}`).then((r) => setPrice(r.data))
  }, [symbol])

  const placeTrade = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    try {
      await api.post('/api/trades', {
        symbol: symbol.toUpperCase(),
        side,
        quantity,
        order_type: 'market',
        broker_adapter: 'paper',
      })
      alert('Paper trade executed.')
      setPrice(null)
      setTimeout(() => {
        api.get(`/api/market/price/${symbol}`).then((r) => setPrice(r.data))
      }, 500)
    } catch (err: any) {
      alert(err.response?.data?.detail || err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold">Trade</h1>
        <p className="text-zinc-400">Place paper trades against live market data.</p>
      </header>

      <div className="grid gap-6 lg:grid-cols-3">
        <form onSubmit={placeTrade} className="card space-y-4 lg:col-span-2">
          <div className="grid gap-4 md:grid-cols-3">
            <div>
              <label className="label">Symbol</label>
              <input value={symbol} onChange={(e) => setSymbol(e.target.value.toUpperCase())} className="input" />
            </div>
            <div>
              <label className="label">Side</label>
              <select value={side} onChange={(e) => setSide(e.target.value as any)} className="input">
                <option value="long">Long</option>
                <option value="short">Short</option>
              </select>
            </div>
            <div>
              <label className="label">Quantity</label>
              <input type="number" min={1} value={quantity} onChange={(e) => setQuantity(parseFloat(e.target.value))} className="input" />
            </div>
          </div>
          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? 'Placing...' : 'Place Paper Trade'}
          </button>
        </form>

        <div className="card">
          <h2 className="mb-3 text-lg font-medium">Live Price</h2>
          {price ? (
            <div className="space-y-2">
              <div className="text-3xl font-semibold">${price.price}</div>
              <div className={`text-sm ${price.change_pct >= 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
                {price.change_pct >= 0 ? '+' : ''}
                {price.change_pct}% today
              </div>
              <div className="pt-2 text-xs text-zinc-500">Volume: {price.volume?.toLocaleString()}</div>
            </div>
          ) : (
            <p className="text-zinc-500">Loading...</p>
          )}
        </div>
      </div>
    </div>
  )
}
