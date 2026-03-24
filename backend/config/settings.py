from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # App
    app_name: str = "Low Volatility Dividend Strategy"
    app_version: str = "1.1.0"
    debug: bool = True
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # Database
    database_engine: str = Field(default="sqlite", validation_alias="DB_ENGINE")
    sqlite_path: str = Field(default="data/strategy.db", validation_alias="SQLITE_PATH")
    duckdb_path: str = Field(default="data/strategy.duckdb", validation_alias="DUCKDB_PATH")

    # Paths
    base_dir: Path = Path(__file__).parent.parent
    data_dir: Path = base_dir / "data"
    log_dir: Path = base_dir / "data" / "logs"

    # External APIs
    akshare_enabled: bool = True
    yfinance_enabled: bool = True

    # Strategy defaults
    default_initial_cash: float = 1_000_000.0

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)
