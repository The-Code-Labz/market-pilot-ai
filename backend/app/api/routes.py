from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db, init_db, Trade
from app.models.schemas import (
    TranscriptIn,
    TranscriptOut,
    StrategyIn,
    StrategyOut,
    BacktestRequest,
    BacktestResult,
    TradeRequest,
    TradeOut,
    PortfolioOut,
    MarketPrice,
)
from app.services import crud, market_data
from app.brokers.base import brokers


router = APIRouter()


@router.on_event("startup")
def startup():
    init_db()


@router.get("/health")
def health():
    return {"status": "ok", "brokers": brokers.list()}


@router.post("/transcripts", response_model=TranscriptOut)
def create_transcript(data: TranscriptIn, db: Session = Depends(get_db)):
    try:
        return crud.create_transcript(db, data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/transcripts", response_model=list[TranscriptOut])
def list_transcripts(db: Session = Depends(get_db)):
    return crud.list_transcripts(db)


@router.post("/strategies", response_model=StrategyOut)
def create_strategy(data: StrategyIn, db: Session = Depends(get_db)):
    return crud.create_strategy(db, data)


@router.get("/strategies", response_model=list[StrategyOut])
def list_strategies(db: Session = Depends(get_db)):
    return crud.list_strategies(db)


@router.post("/backtest", response_model=BacktestResult)
def backtest(req: BacktestRequest, db: Session = Depends(get_db)):
    try:
        return crud.run_backtest(db, req)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/market/price/{symbol}", response_model=MarketPrice)
def get_price(symbol: str):
    try:
        data = market_data.get_price(symbol)
        return MarketPrice(**data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/market/bars/{symbol}")
def get_bars(symbol: str, period: str = "1mo", interval: str = "1d"):
    try:
        return market_data.get_bars(symbol, period=period, interval=interval)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/trades", response_model=TradeOut)
def place_trade(req: TradeRequest, db: Session = Depends(get_db)):
    try:
        broker = brokers.get(req.broker_adapter or "paper")
        price_data = market_data.get_price(req.symbol)
        trade = broker.place_trade(req, current_price=price_data["price"])
        # persist
        db_trade = Trade(
            id=trade.id,
            symbol=trade.symbol,
            side=trade.side,
            quantity=trade.quantity,
            price=trade.price,
            status=trade.status,
            timestamp=trade.timestamp,
            broker_adapter=trade.broker_adapter,
            strategy_id=trade.strategy_id,
            pnl=trade.pnl,
        )
        db.add(db_trade)
        db.commit()
        return trade
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/portfolio/{broker_adapter}", response_model=PortfolioOut)
def get_portfolio(broker_adapter: str = "paper"):
    try:
        broker = brokers.get(broker_adapter)
        return broker.get_portfolio()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/positions/{broker_adapter}/{symbol}")
def close_position(broker_adapter: str, symbol: str):
    try:
        broker = brokers.get(broker_adapter)
        price_data = market_data.get_price(symbol)
        trade = broker.close_position(symbol, current_price=price_data["price"])
        if not trade:
            raise HTTPException(status_code=404, detail="No position found")
        return trade
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
