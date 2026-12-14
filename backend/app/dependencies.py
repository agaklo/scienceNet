"""Zależności FastAPI – w testach można je podmienić (app.dependency_overrides)."""
from app.config import get_settings
from app.nasa_client import NasaClient


def get_nasa_client() -> NasaClient:
    return NasaClient(get_settings().nasa_api_url)
