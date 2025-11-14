from functools import lru_cache
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    cache_ttl_seconds: int = Field(300, env="CACHE_TTL_SECONDS")
    max_lookback_days: int = Field(365, env="MAX_LOOKBACK_DAYS")
    default_range: str = Field("6mo", env="DEFAULT_RANGE")
    default_interval: str = Field("1d", env="DEFAULT_INTERVAL")


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
