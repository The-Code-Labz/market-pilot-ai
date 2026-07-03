import { create } from 'zustand'

export interface Strategy {
  id: number
  name: string
  description: string
  entry_rules: string[]
  exit_rules: string[]
  risk_per_trade_pct: number
  max_positions: number
  timeframes: string[]
  symbols: string[]
  auto_trade: boolean
  broker_adapter: string
}

export interface Transcript {
  id: number
  video_id: string
  title: string | null
  source_name: string | null
  summary: string | null
  key_takeaways: string[]
  tags: string[]
  created_at: string
}

interface AppState {
  broker: string
  setBroker: (b: string) => void
  refreshTick: number
  refresh: () => void
}

export const useStore = create<AppState>((set) => ({
  broker: 'paper',
  setBroker: (b) => set({ broker: b }),
  refreshTick: 0,
  refresh: () => set((s) => ({ refreshTick: s.refreshTick + 1 })),
}))
