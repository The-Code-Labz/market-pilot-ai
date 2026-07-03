from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from datetime import datetime
import uuid
from app.models.schemas import TradeRequest, TradeOut, PortfolioOut, PositionSide


class BaseBroker(ABC):
    """Abstract base for any trading platform adapter.

    Implement connect(), place_trade(), get_portfolio(), and get_positions()
    to add a real broker (Alpaca, Interactive Brokers, TD Ameritrade, etc.).
    """

    name: str = "base"

    @abstractmethod
    def connect(self, credentials: Dict) -> bool:
        pass

    @abstractmethod
    def place_trade(self, req: TradeRequest) -> TradeOut:
        pass

    @abstractmethod
    def get_portfolio(self) -> PortfolioOut:
        pass

    @abstractmethod
    def get_positions(self) -> List[Dict]:
        pass

    @abstractmethod
    def close_position(self, symbol: str) -> Optional[TradeOut]:
        pass


class PaperBroker(BaseBroker):
    """Simulated broker for safe strategy testing."""

    name = "paper"

    def __init__(self, initial_balance: float = 100000.0):
        self.cash = initial_balance
        self.positions: Dict[str, Dict] = {}
        self.trades: List[TradeOut] = []
        self.initial_balance = initial_balance

    def connect(self, credentials: Dict) -> bool:
        return True

    def place_trade(self, req: TradeRequest, current_price: float) -> TradeOut:
        cost = req.quantity * current_price
        trade_id = str(uuid.uuid4())
        timestamp = datetime.utcnow()

        if req.side == PositionSide.LONG:
            if cost > self.cash:
                return TradeOut(
                    id=trade_id,
                    symbol=req.symbol,
                    side=req.side,
                    quantity=req.quantity,
                    price=current_price,
                    status="rejected_insufficient_funds",
                    timestamp=timestamp,
                    broker_adapter=self.name,
                    strategy_id=req.strategy_id,
                    pnl=None,
                )
            self.cash -= cost
            pos = self.positions.get(req.symbol)
            if pos:
                total_cost = pos["quantity"] * pos["average_cost"] + cost
                pos["quantity"] += req.quantity
                pos["average_cost"] = total_cost / pos["quantity"]
            else:
                self.positions[req.symbol] = {
                    "symbol": req.symbol,
                    "quantity": req.quantity,
                    "average_cost": current_price,
                    "side": "long",
                }
        elif req.side == PositionSide.SHORT:
            self.cash += cost
            # simplified short tracking
            self.positions[req.symbol] = {
                "symbol": req.symbol,
                "quantity": -req.quantity,
                "average_cost": current_price,
                "side": "short",
            }

        trade = TradeOut(
            id=trade_id,
            symbol=req.symbol,
            side=req.side,
            quantity=req.quantity,
            price=current_price,
            status="filled",
            timestamp=timestamp,
            broker_adapter=self.name,
            strategy_id=req.strategy_id,
            pnl=0.0,
        )
        self.trades.append(trade)
        return trade

    def get_portfolio(self) -> PortfolioOut:
        equity = self.cash + sum(
            p["quantity"] * p["average_cost"] for p in self.positions.values()
        )
        total_pnl = equity - self.initial_balance
        return PortfolioOut(
            cash=self.cash,
            equity=equity,
            positions=list(self.positions.values()),
            day_pnl=0.0,
            total_pnl=total_pnl,
        )

    def get_positions(self) -> List[Dict]:
        return list(self.positions.values())

    def close_position(self, symbol: str, current_price: float) -> Optional[TradeOut]:
        pos = self.positions.get(symbol)
        if not pos:
            return None
        qty = abs(pos["quantity"])
        side = PositionSide.SHORT if pos["side"] == "long" else PositionSide.LONG
        proceeds = qty * current_price
        if pos["side"] == "long":
            pnl = (current_price - pos["average_cost"]) * qty
            self.cash += proceeds
        else:
            pnl = (pos["average_cost"] - current_price) * qty
            self.cash -= proceeds
        del self.positions[symbol]
        trade = TradeOut(
            id=str(uuid.uuid4()),
            symbol=symbol,
            side=side,
            quantity=qty,
            price=current_price,
            status="closed",
            timestamp=datetime.utcnow(),
            broker_adapter=self.name,
            pnl=pnl,
        )
        self.trades.append(trade)
        return trade


class BrokerRegistry:
    def __init__(self):
        self._brokers: Dict[str, BaseBroker] = {}
        self.register(PaperBroker())

    def register(self, broker: BaseBroker):
        self._brokers[broker.name] = broker

    def get(self, name: str) -> BaseBroker:
        if name not in self._brokers:
            raise ValueError(f"Unknown broker adapter: {name}")
        return self._brokers[name]

    def list(self) -> List[str]:
        return list(self._brokers.keys())


brokers = BrokerRegistry()
