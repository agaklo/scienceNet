"""Klient darmowego API NASA Image and Video Library (https://images-api.nasa.gov)."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import httpx


class NasaApiError(Exception):
    """API NASA nie odpowiedziało lub zwróciło błąd."""


@dataclass
class NasaImage:
    """Jedno zdjęcie z odpowiedzi NASA, już w naszym formacie."""

    nasa_id: str
    title: str
    description: str | None = None
    date_created: datetime | None = None
    center: str | None = None
    keywords: list[str] = field(default_factory=list)
    thumb_url: str | None = None
    image_url: str | None = None


def _parse_date(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def parse_item(item: dict[str, Any]) -> NasaImage | None:
    """Zamienia element `collection.items[]` na NasaImage (None, gdy brakuje danych)."""
    data = (item.get("data") or [{}])[0]
    nasa_id = data.get("nasa_id")
    if not nasa_id or data.get("media_type", "image") != "image":
        return None

    links = [link for link in item.get("links") or [] if link.get("render") == "image"]
    thumb = next((link["href"] for link in links if link.get("rel") == "preview"), None)
    # większa wersja: najlepiej ~medium, potem inne, a w ostateczności miniatura
    medium = next((link["href"] for link in links if "~medium" in link.get("href", "")), None)
    other = next((link["href"] for link in links if link.get("rel") == "alternate"), None)

    keywords = data.get("keywords") or []
    if isinstance(keywords, str):
        keywords = [keywords]

    return NasaImage(
        nasa_id=nasa_id,
        title=(data.get("title") or nasa_id)[:500],
        description=data.get("description"),
        date_created=_parse_date(data.get("date_created")),
        center=data.get("center"),
        keywords=[str(k) for k in keywords],
        thumb_url=thumb,
        image_url=medium or other or thumb,
    )


class NasaClient:
    def __init__(self, base_url: str, timeout: float = 15.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    async def search_images(self, query: str) -> list[NasaImage]:
        """Pierwsza strona wyników (do 100 zdjęć) dla podanej frazy."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/search", params={"q": query, "media_type": "image"}
                )
                response.raise_for_status()
                payload = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise NasaApiError(f"Błąd API NASA: {exc}") from exc

        collection = payload.get("collection") if isinstance(payload, dict) else None
        items = collection.get("items") if isinstance(collection, dict) else None
        if not isinstance(items, list):
            raise NasaApiError("Nieoczekiwany format odpowiedzi API NASA")
        return [image for image in map(parse_item, items) if image is not None]
