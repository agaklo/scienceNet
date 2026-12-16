import logging

import pytest
from fastapi.testclient import TestClient

from tests.conftest import FakeNasaClient, nasa_image


def test_first_search_asks_nasa_and_saves(client: TestClient, fake_nasa: FakeNasaClient) -> None:
    fake_nasa.results["supernova"] = [nasa_image("A1", "Supernova 1"), nasa_image("A2", "Supernova 2")]

    response = client.get("/api/search", params={"q": "Supernova"})

    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "nasa"
    assert body["count"] == 2
    assert [item["nasa_id"] for item in body["items"]] == ["A1", "A2"]
    assert body["items"][0]["source"] == "nasa"
    assert body["items"][0]["thumb_url"].endswith("A1~thumb.jpg")
    assert fake_nasa.calls == ["supernova"]


def test_second_search_comes_from_database(client: TestClient, fake_nasa: FakeNasaClient) -> None:
    fake_nasa.results["supernova"] = [nasa_image("A1")]
    client.get("/api/search", params={"q": "supernova"})

    response = client.get("/api/search", params={"q": "  SUPERNOVA  "})  # ta sama fraza inaczej zapisana

    assert response.json()["source"] == "database"
    assert response.json()["count"] == 1
    assert fake_nasa.calls == ["supernova"]  # NASA odpytana tylko raz


def test_empty_result_asks_nasa_again(client: TestClient, fake_nasa: FakeNasaClient) -> None:
    client.get("/api/search", params={"q": "xyz"})  # NASA nic nie zwróciła
    fake_nasa.results["xyz"] = [nasa_image("X1")]

    response = client.get("/api/search", params={"q": "xyz"})

    assert response.json()["source"] == "nasa"
    assert response.json()["count"] == 1
    assert fake_nasa.calls == ["xyz", "xyz"]


def test_same_image_in_two_queries_is_stored_once(client: TestClient, fake_nasa: FakeNasaClient) -> None:
    fake_nasa.results["mars"] = [nasa_image("M1"), nasa_image("SHARED")]
    fake_nasa.results["rover"] = [nasa_image("SHARED"), nasa_image("R1")]

    mars = client.get("/api/search", params={"q": "mars"}).json()
    rover = client.get("/api/search", params={"q": "rover"}).json()

    shared_ids = {item["id"] for item in mars["items"]} & {item["id"] for item in rover["items"]}
    assert len(shared_ids) == 1


def test_nasa_unavailable_returns_502(client: TestClient, fake_nasa: FakeNasaClient) -> None:
    fake_nasa.fail = True

    response = client.get("/api/search", params={"q": "moon"})

    assert response.status_code == 502


def test_blank_query_is_rejected(client: TestClient, fake_nasa: FakeNasaClient) -> None:
    assert client.get("/api/search", params={"q": "   "}).status_code == 422
    assert client.get("/api/search").status_code == 422
    assert fake_nasa.calls == []


def test_search_logs_where_results_come_from(
    client: TestClient, fake_nasa: FakeNasaClient, caplog: pytest.LogCaptureFixture
) -> None:
    fake_nasa.results["saturn"] = [nasa_image("S1"), nasa_image("S2")]

    with caplog.at_level(logging.INFO, logger="sciencenet"):
        client.get("/api/search", params={"q": "Saturn"})
        client.get("/api/search", params={"q": "Saturn"})
        fake_nasa.fail = True
        client.get("/api/search", params={"q": "jowisz"})

    messages = [record.getMessage() for record in caplog.records]
    assert 'Wyszukiwanie "saturn": brak w bazie – pytam API NASA' in messages
    assert any(m.startswith('Wyszukiwanie "saturn": zapisano 2 zdjęcia z NASA') for m in messages)
    assert any(m.startswith('Wyszukiwanie "saturn": 2 zdjęcia z bazy danych') for m in messages)
    assert any(m.startswith('Wyszukiwanie "jowisz": API NASA niedostępne') for m in messages)


def test_polish_plural() -> None:
    from app.services.search import photos

    assert [photos(n) for n in (0, 1, 2, 4, 5, 12, 22, 43, 100)] == [
        "0 zdjęć", "1 zdjęcie", "2 zdjęcia", "4 zdjęcia", "5 zdjęć",
        "12 zdjęć", "22 zdjęcia", "43 zdjęcia", "100 zdjęć",
    ]
