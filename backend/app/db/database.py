from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime
from app.core.config import settings


Base = declarative_base()
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Transcript(Base):
    __tablename__ = "transcripts"
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(String, index=True, nullable=False)
    title = Column(String, nullable=True)
    source_name = Column(String, nullable=True)
    transcript_text = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)
    key_takeaways = Column(Text, default="[]")  # JSON list
    tags = Column(Text, default="[]")  # JSON list
    created_at = Column(DateTime, default=datetime.utcnow)


class Strategy(Base):
    __tablename__ = "strategies"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    entry_rules = Column(Text, default="[]")
    exit_rules = Column(Text, default="[]")
    risk_per_trade_pct = Column(Float, default=1.0)
    max_positions = Column(Integer, default=5)
    timeframes = Column(Text, default='["1d"]')
    symbols = Column(Text, default="[]")
    auto_trade = Column(Boolean, default=False)
    broker_adapter = Column(String, default="paper")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Trade(Base):
    __tablename__ = "trades"
    id = Column(String, primary_key=True, index=True)
    symbol = Column(String, nullable=False, index=True)
    side = Column(String, nullable=False)
    quantity = Column(Float, nullable=False)
    price = Column(Float, nullable=False)
    status = Column(String, default="filled")
    timestamp = Column(DateTime, default=datetime.utcnow)
    broker_adapter = Column(String, default="paper")
    strategy_id = Column(Integer, ForeignKey("strategies.id"), nullable=True)
    pnl = Column(Float, nullable=True)


class Position(Base):
    __tablename__ = "positions"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, nullable=False, index=True)
    quantity = Column(Float, nullable=False)
    average_cost = Column(Float, nullable=False)
    side = Column(String, nullable=False)
    broker_adapter = Column(String, default="paper")
    strategy_id = Column(Integer, ForeignKey("strategies.id"), nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Lesson(Base):
    __tablename__ = "lessons"
    id = Column(Integer, primary_key=True, index=True)
    transcript_id = Column(Integer, ForeignKey("transcripts.id"), nullable=True)
    strategy_id = Column(Integer, ForeignKey("strategies.id"), nullable=True)
    lesson = Column(Text, nullable=False)
    category = Column(String, default="general")
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
