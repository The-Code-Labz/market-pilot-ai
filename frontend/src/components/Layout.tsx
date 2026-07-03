import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import { TrendingUp, BookOpen, Lightbulb, Activity, BarChart3 } from 'lucide-react'

const nav = [
  { path: '/', label: 'Dashboard', icon: Activity },
  { path: '/transcripts', label: 'Transcripts', icon: BookOpen },
  { path: '/strategies', label: 'Strategies', icon: Lightbulb },
  { path: '/backtest', label: 'Backtest', icon: BarChart3 },
  { path: '/trade', label: 'Trade', icon: TrendingUp },
]

export default function Layout({ children }: { children?: React.ReactNode }) {
  const { pathname } = useLocation()
  return (
    <div className="flex min-h-screen bg-zinc-950 text-zinc-100">
      <aside className="sticky top-0 flex h-screen w-60 flex-col border-r border-zinc-800 bg-zinc-900/30">
        <div className="flex items-center gap-3 border-b border-zinc-800 px-5 py-4">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600 text-white">
            <TrendingUp size={18} />
          </div>
          <span className="font-semibold tracking-tight">Market Pilot</span>
        </div>
        <nav className="flex-1 space-y-1 p-3">
          {nav.map((item) => {
            const Icon = item.icon
            const active = pathname === item.path
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                  active
                    ? 'bg-brand-600/10 text-brand-400'
                    : 'text-zinc-400 hover:bg-zinc-800 hover:text-zinc-100'
                }`}
              >
                <Icon size={18} />
                {item.label}
              </Link>
            )
          })}
        </nav>
        <div className="border-t border-zinc-800 p-4 text-xs text-zinc-500">
          Paper trading by default.
          <br />
          Connect real brokers via adapters.
        </div>
      </aside>
      <main className="flex-1 overflow-auto p-6">{children}</main>
    </div>
  )
}
