import asyncio
from datetime import UTC, datetime

import httpx
import pytest

from app import nasa_client
from app.nasa_client import NasaApiError, NasaClient, parse_item

ITEM = {
    "href": "https://images-assets.nasa.gov/image/PIA06909/collection.json",
    "data": [
        {
            "center": "JPL",
            "date_created": "2004-10-06T18:03:38Z",
            "description": "Kepler supernova remnant",
            "keywords": ["Hubble Space Telescope", "supernova"],
            "media_type": "image",
            "nasa_id": "PIA06909",
            "title": "Kepler Supernova Remnant",
        }
    ],
    "links": [
        {"href": "https://images-assets.nasa.gov/image/PIA06909/PIA06909~medium.jpg", "rel": "alternate", "render": "image"},
        {"href": "https://images-assets.nasa.gov/image/PIA06909/PIA06909~thumb.jpg", "rel": "preview", "render": "image"},
    ],
}


def test_parse_item() -> None:
    image = parse_item(ITEM)

    assert image is not None
    assert image.nasa_id == "PIA06909"
    assert image.title == "Kepler Supernova Remnant"
    assert image.center == "JPL"
    assert image.keywords == ["Hubble Space Telescope", "supernova"]
    assert image.date_created == datetime(2004, 10, 6, 18, 3, 38, tzinfo=UTC)
    assert image.thumb_url.endswith("~thumb.jpg")
    assert image.image_url.endswith("~medium.jpg")


def test_parse_item_skips_items_without_id() -> None:
    assert parse_item({"data": [{"title": "bez id"}]}) is None


def _patch_transport(monkeypatch: pytest.MonkeyPatch, handler) -> None:  # type: ignore[no-untyped-def]
    real_client = httpx.AsyncClient

    def fake_client(**kwargs):  # type: ignore[no-untyped-def]
        return real_client(transport=httpx.MockTransport(handler), **kwargs)

    monkeypatch.setattr(nasa_client.httpx, "AsyncClient", fake_client)


def test_search_images_calls_nasa(monkeypatch: pytest.MonkeyPatch) -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"collection": {"items": [ITEM]}})

    _patch_transport(monkeypatch, handler)
    images = asyncio.run(NasaClient("https://images-api.nasa.gov").search_images("supernova"))

    assert [img.nasa_id for img in images] == ["PIA06909"]
    assert requests[0].url.params["q"] == "supernova"
    assert requests[0].url.params["media_type"] == "image"


def test_search_images_raises_on_server_error(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_transport(monkeypatch, lambda request: httpx.Response(500))

    with pytest.raises(NasaApiError):
        asyncio.run(NasaClient("https://images-api.nasa.gov").search_images("supernova"))


def test_search_images_raises_on_unexpected_payload(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_transport(monkeypatch, lambda request: httpx.Response(200, json=["nie", "to"]))

    with pytest.raises(NasaApiError):
        asyncio.run(NasaClient("https://images-api.nasa.gov").search_images("supernova"))
