import json
from typing import Dict, List
from datetime import datetime
from sqlalchemy.orm import Session
from app.db.database import Transcript, Strategy, Trade, Position, Lesson
from app.models.schemas import (
    TranscriptIn,
    TranscriptOut,
    StrategyIn,
    StrategyOut,
    BacktestRequest,
    BacktestResult,
)
from app.transcripts.youtube import extract_video_id, fetch_transcript, simple_summarize, extract_tickers
from app.services.market_data import get_bars


def _list_from_json(text: str) -> List[str]:
    try:
        return json.loads(text or "[]")
    except Exception:
        return []


def create_transcript(db: Session, data: TranscriptIn) -> TranscriptOut:
    video_id = extract_video_id(data.video_url)
    text, lang = fetch_transcript(video_id)
    summary, takeaways = simple_summarize(text)
    tags = list(set(data.tags + extract_tickers(text) + [lang or "en"]))
    db_item = Transcript(
        video_id=video_id,
        title=None,
        source_name=data.source_name,
        transcript_text=text,
        summary=summary,
        key_takeaways=json.dumps(takeaways),
        tags=json.dumps(tags),
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return _transcript_to_schema(db_item)


def list_transcripts(db: Session) -> List[TranscriptOut]:
    return [_transcript_to_schema(t) for t in db.query(Transcript).order_by(Transcript.created_at.desc()).all()]


def _transcript_to_schema(t: Transcript) -> TranscriptOut:
    return TranscriptOut(
        id=t.id,
        video_id=t.video_id,
        title=t.title,
        source_name=t.source_name,
        transcript_text=t.transcript_text,
        summary=t.summary,
        key_takeaways=_list_from_json(t.key_takeaways),
        tags=_list_from_json(t.tags),
        created_at=t.created_at,
    )


def create_strategy(db: Session, data: StrategyIn) -> StrategyOut:
    db_item = Strategy(
        name=data.name,
        description=data.description,
        entry_rules=json.dumps(data.entry_rules),
        exit_rules=json.dumps(data.exit_rules),
        risk_per_trade_pct=data.risk_per_trade_pct,
        max_positions=data.max_positions,
        timeframes=json.dumps(data.timeframes),
        symbols=json.dumps(data.symbols),
        auto_trade=data.auto_trade,
        broker_adapter=data.broker_adapter,
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return _strategy_to_schema(db_item)


def list_strategies(db: Session) -> List[StrategyOut]:
    return [_strategy_to_schema(s) for s in db.query(Strategy).order_by(Strategy.created_at.desc()).all()]


def get_strategy(db: Session, strategy_id: int) -> StrategyOut:
    s = db.query(Strategy).filter(Strategy.id == strategy_id).first()
    if not s:
        raise ValueError("Strategy not found")
    return _strategy_to_schema(s)


def _strategy_to_schema(s: Strategy) -> StrategyOut:
    return StrategyOut(
        id=s.id,
        name=s.name,
        description=s.description,
        entry_rules=_list_from_json(s.entry_rules),
        exit_rules=_list_from_json(s.exit_rules),
        risk_per_trade_pct=s.risk_per_trade_pct,
        max_positions=s.max_positions,
        timeframes=_list_from_json(s.timeframes),
        symbols=_list_from_json(s.symbols),
        auto_trade=s.auto_trade,
        broker_adapter=s.broker_adapter,
        created_at=s.created_at,
        updated_at=s.updated_at,
    )


def run_backtest(db: Session, req: BacktestRequest) -> BacktestResult:
    strategy = get_strategy(db, req.strategy_id)
    bars = get_bars(req.symbol, period="6mo", interval="1d")
    # slice by date
    start_idx = None
    end_idx = None
    for i, b in enumerate(bars):
        d = b["date"][:10]
        if start_idx is None and d >= req.start_date:
            start_idx = i
        if d <= req.end_date:
            end_idx = i
    if start_idx is None:
        start_idx = 0
    if end_idx is None:
        end_idx = len(bars) - 1
    sliced = bars[start_idx:end_idx + 1]

    cash = req.initial_capital
    position = 0.0
    equity_curve = []
    trades = 0
    wins = 0
    peak = cash
    max_dd = 0.0

    # Naive momentum strategy placeholder: price up 2 days in a row = buy, down 2 days = sell
    for i, bar in enumerate(sliced):
        price = bar["close"]
        equity = cash + position * price
        peak = max(peak, equity)
        dd = (peak - equity) / peak
        max_dd = max(max_dd, dd)
        equity_curve.append({"date": bar["date"], "equity": round(equity, 2)})

        if i < 2:
            continue

        up_trend = sliced[i-2]["close"] < sliced[i-1]["close"] < price
        down_trend = sliced[i-2]["close"] > sliced[i-1]["close"] > price

        risk_cash = req.initial_capital * (strategy.risk_per_trade_pct / 100)
        qty = risk_cash / price if price > 0 else 0

        if up_trend and position == 0:
            position = qty
            cash -= qty * price
            trades += 1
        elif down_trend and position > 0:
            proceeds = position * price
            pnl = proceeds - (position * sliced[i-1]["close"])
            if pnl > 0:
                wins += 1
            cash += proceeds
            position = 0
            trades += 1

    final_equity = cash + (position * sliced[-1]["close"] if sliced else cash)
    total_return = ((final_equity - req.initial_capital) / req.initial_capital) * 100
    win_rate = (wins / max(1, trades)) * 100

    return BacktestResult(
        strategy_id=strategy.id,
        symbol=req.symbol,
        total_return_pct=round(total_return, 2),
        trades=trades,
        win_rate_pct=round(win_rate, 2),
        max_drawdown_pct=round(max_dd * 100, 2),
        equity_curve=equity_curve,
    )


def record_lesson(db: Session, transcript_id: int | None, strategy_id: int | None, lesson: str, category: str = "general"):
    item = Lesson(transcript_id=transcript_id, strategy_id=strategy_id, lesson=lesson, category=category)
    db.add(item)
    db.commit()
