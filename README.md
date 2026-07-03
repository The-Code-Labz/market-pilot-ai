# Market Pilot AI

A day-trading learning bot that ingests YouTube trading education, lets you build strategies, backtest them, and trade across any platform via a pluggable broker adapter system.

> **Status:** MVP. Paper trading by default. Real broker adapters are intentionally stubbed behind a clean interface — add your broker by implementing `BaseBroker`.

---

## 🚀 Goal

Give traders a self-hosted workspace where they can:

1. Learn from YouTube trading transcripts.
2. Capture strategy rules and lessons.
3. Backtest simple momentum logic on historical market data.
4. Paper-trade against live prices.
5. Later: connect real brokers by writing an adapter.

---

## 🛠️ Tech Stack

| Layer | Tech |
|-------|------|
| Backend | Python 3.11, FastAPI, SQLAlchemy (SQLite), yfinance |
| Frontend | React 18, Vite, TypeScript, Tailwind CSS, Zustand |
| Transcripts | `youtube-transcript-api` |
| Deployment | Docker + Docker Compose, or bare-metal `start.sh` |

---

## 📦 Quick Start (Local)

```bash
git clone https://github.com/The-Code-Labz/market-pilot-ai.git
cd market-pilot-ai
cp .env.example .env
./start.sh
```

Then open:
- Frontend: http://localhost:5173
- API docs: http://localhost:8000/docs

---

## 🐳 Quick Start (Docker)

```bash
cp .env.example .env
docker compose up --build
```

- API: http://localhost:8000
- Frontend: http://localhost:5173

---

## 🧠 What It Does Today

### YouTube Transcript Ingestion
Paste a YouTube URL (or video ID) on the **Transcripts** page. The bot:
- Pulls the English transcript.
- Generates a lightweight extractive summary.
- Extracts keyword takeaways (price action, support/resistance, risk management, etc.).
- Tags discovered tickers automatically.

### Strategy Builder
Create strategies with:
- Name + description
- Entry / exit rules
- Risk per trade (%)
- Target symbols
- Broker adapter (paper for now)

### Backtest
Run a naive 3-bar momentum backtest on any yfinance symbol and date range. This is intentionally simple — a placeholder for future strategy-engine improvements.

### Paper Trading
- Live price lookup via `yfinance`
- Long/short market orders
- Open positions + PnL tracking
- Per-adapter portfolio state

---

## 🔌 Broker Adapter Architecture

Real brokers plug in via `backend/app/brokers/base.py`:

```python
class BaseBroker(ABC):
    name: str = "my_broker"

    @abstractmethod
    def connect(self, credentials: dict) -> bool: ...

    @abstractmethod
    def place_trade(self, req: TradeRequest) -> TradeOut: ...

    @abstractmethod
    def get_portfolio(self) -> PortfolioOut: ...
```

Implement your adapter, register it in `BrokerRegistry`, and set `broker_adapter` on a strategy. The frontend and backtest engine stay unchanged.

Supported out of the box:
- `paper` — simulated trading with $100k starting balance

Planned adapters:
- Alpaca
- Interactive Brokers
- Webull / TD Ameritrade / others

---

## ⚠️ Disclaimers

- **This is educational software, not financial advice.**
- All trades default to **paper** (simulated). No real money is moved unless you explicitly write and enable a live broker adapter.
- Backtests are naive momentum placeholders — do not deploy them with real capital without rigorous validation.

---

## 🗺️ Roadmap

- [ ] LLM-powered transcript lesson extraction
- [ ] Real broker adapters (Alpaca, IBKR)
- [ ] Strategy engine with technical indicators (RSI, MACD, VWAP)
- [ ] Live WebSocket price streaming
- [ ] Automated strategy execution scheduler
- [ ] Risk management: stop-loss, take-profit, position sizing
- [ ] Trade journal + performance analytics

---

## 🤝 Contributing

This is a NeuroClaw internal product, but PRs are welcome. Keep the MVP focused: schema-first, adapter-driven, no real trades by default.

---

## 📄 License

MIT — see [LICENSE](./LICENSE).
