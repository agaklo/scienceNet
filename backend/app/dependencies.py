"""Zależności FastAPI – w testach można je podmienić (app.dependency_overrides)."""
from functools import lru_cache

from app.config import get_settings
from app.nasa_client import NasaClient
from app.translator import ArgosTranslator, Translator


def get_nasa_client() -> NasaClient:
    return NasaClient(get_settings().nasa_api_url)


@lru_cache
def get_translator() -> Translator:
    # jeden tłumacz na cały proces – model ładuje się raz i zostaje w pamięci
    return ArgosTranslator()
