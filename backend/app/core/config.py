from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    app_name: str = "Market Pilot AI"
    debug: bool = False
    database_url: str = "sqlite:///./market_pilot.db"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    market_data_provider: str = "yfinance"  # yfinance | alpha_vantage | stub
    default_broker: str = "paper"
    paper_initial_balance: float = 100000.0
    # optional: Alpha Vantage API key
    alpha_vantage_api_key: Optional[str] = None

    class Config:
        env_file = ".env"


settings = Settings()
