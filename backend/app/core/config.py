from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "SignalDecay"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    DATABASE_URL: str = "sqlite:///./signaldecay.db"
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000,http://localhost:3003,http://127.0.0.1:3003"

    # External Data Source API Keys (optional for public endpoints)
    FRED_API_KEY: str = ""
    WORLD_BANK_BASE_URL: str = "https://api.worldbank.org/v2"
    FRED_BASE_URL: str = "https://api.stlouisfed.org/fred"
    GDELT_BASE_URL: str = "https://api.gdeltproject.org/api/v2/doc/doc"
    OWID_BASE_URL: str = "https://ourworldindata.org/grapher"

    # Ingestion settings
    HTTP_TIMEOUT_SECONDS: float = 15.0
    HTTP_MAX_RETRIES: int = 3
    CACHE_TTL_SECONDS: int = 3600

    # Analytics defaults
    DEFAULT_ZSCORE_WINDOW: int = 12
    DEFAULT_ZSCORE_THRESHOLD: float = 2.5
    DEFAULT_CUSUM_THRESHOLD: float = 4.0
    DEFAULT_ISOLATION_CONTAMINATION: float = 0.08

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
