from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class PositionSide(str, Enum):
    LONG = "long"
    SHORT = "short"


class OrderType(str, Enum):
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"


class TradeSignal(str, Enum):
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"


class TranscriptIn(BaseModel):
    video_url: str = Field(..., description="YouTube video URL or video ID")
    source_name: Optional[str] = None
    tags: List[str] = Field(default_factory=list)


class TranscriptOut(BaseModel):
    id: int
    video_id: str
    title: Optional[str] = None
    source_name: Optional[str] = None
    transcript_text: str
    summary: Optional[str] = None
    key_takeaways: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)
    created_at: datetime


class StrategyIn(BaseModel):
    name: str
    description: str
    entry_rules: List[str] = Field(default_factory=list)
    exit_rules: List[str] = Field(default_factory=list)
    risk_per_trade_pct: float = Field(1.0, ge=0.1, le=100.0)
    max_positions: int = Field(5, ge=1, le=100)
    timeframes: List[str] = Field(default_factory=lambda: ["1d"])
    symbols: List[str] = Field(default_factory=list)
    auto_trade: bool = False
    broker_adapter: str = "paper"


class StrategyOut(StrategyIn):
    id: int
    created_at: datetime
    updated_at: datetime


class BacktestRequest(BaseModel):
    strategy_id: int
    symbol: str
    start_date: str  # YYYY-MM-DD
    end_date: str
    initial_capital: float = 10000.0


class BacktestResult(BaseModel):
    strategy_id: int
    symbol: str
    total_return_pct: float
    trades: int
    win_rate_pct: float
    max_drawdown_pct: float
    sharpe_ratio: Optional[float] = None
    equity_curve: List[Dict[str, Any]] = Field(default_factory=list)


class TradeRequest(BaseModel):
    symbol: str
    side: PositionSide
    quantity: float = Field(..., gt=0)
    order_type: OrderType = OrderType.MARKET
    limit_price: Optional[float] = None
    strategy_id: Optional[int] = None


class TradeOut(BaseModel):
    id: str
    symbol: str
    side: PositionSide
    quantity: float
    price: float
    status: str
    timestamp: datetime
    broker_adapter: str
    strategy_id: Optional[int] = None
    pnl: Optional[float] = None


class PortfolioOut(BaseModel):
    cash: float
    equity: float
    positions: List[Dict[str, Any]]
    day_pnl: float
    total_pnl: float


class MarketPrice(BaseModel):
    symbol: str
    price: float
    change_pct: float
    volume: Optional[int] = None
    timestamp: datetime


class LessonLearned(BaseModel):
    id: int
    transcript_id: Optional[int]
    strategy_id: Optional[int]
    lesson: str
    category: str
    created_at: datetime
