import json
from typing import Any, Dict, List
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from app.core.config import settings


def get_price(symbol: str) -> Dict[str, Any]:
    """Return latest price and change for a symbol."""
    if settings.market_data_provider == "stub":
        return {
            "symbol": symbol.upper(),
            "price": 150.0,
            "change_pct": 0.0,
            "volume": 1000000,
            "timestamp": datetime.utcnow().isoformat(),
        }
    ticker = yf.Ticker(symbol)
    hist = ticker.history(period="2d")
    if hist.empty:
        raise ValueError(f"No market data for {symbol}")
    latest = hist.iloc[-1]
    prev = hist.iloc[-2] if len(hist) > 1 else latest
    change_pct = ((latest["Close"] - prev["Close"]) / prev["Close"]) * 100
    return {
        "symbol": symbol.upper(),
        "price": round(float(latest["Close"]), 4),
        "change_pct": round(float(change_pct), 4),
        "volume": int(latest.get("Volume", 0)),
        "timestamp": datetime.utcnow().isoformat(),
    }


def get_bars(symbol: str, period: str = "1mo", interval: str = "1d") -> List[Dict[str, Any]]:
    """Return OHLCV bars for charting and backtests."""
    ticker = yf.Ticker(symbol)
    hist = ticker.history(period=period, interval=interval)
    bars = []
    for date, row in hist.iterrows():
        bars.append({
            "date": date.isoformat() if isinstance(date, pd.Timestamp) else str(date),
            "open": round(float(row["Open"]), 4),
            "high": round(float(row["High"]), 4),
            "low": round(float(row["Low"]), 4),
            "close": round(float(row["Close"]), 4),
            "volume": int(row["Volume"]),
        })
    return bars


def get_sparkline(symbols: List[str]) -> Dict[str, List[float]]:
    result = {}
    for sym in symbols:
        try:
            bars = get_bars(sym, period="5d", interval="1h")
            result[sym] = [b["close"] for b in bars]
        except Exception:
            result[sym] = []
    return result
