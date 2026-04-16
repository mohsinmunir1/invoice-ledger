from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class Settings(BaseSettings):
    db_path: Path = Path(__file__).resolve().parent.parent.parent / "data" / "warehouse.duckdb"
    cors_origins: list[str] = ["http://localhost:5173"]
    api_v1_prefix: str = "/api/v1"

    model_config = ConfigDict(env_prefix="INVOICE_LEDGER_")


@lru_cache
def get_settings() -> Settings:
    return Settings()
