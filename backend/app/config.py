"""Ustawienia aplikacji, czytane z pliku .env (lub zmiennych środowiskowych)."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str = "sqlite+aiosqlite:///./sciencenet.db"
    nasa_api_url: str = "https://images-api.nasa.gov"
    cors_origins: str = "http://localhost:3000"
    # opóźnienie między kolejnymi zdjęciami w strumieniu (ms) – 0 = bez opóźnienia
    stream_delay_ms: int = 0

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
