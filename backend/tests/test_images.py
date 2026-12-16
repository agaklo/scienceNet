from fastapi.testclient import TestClient

from tests.conftest import FakeNasaClient, nasa_image

NEW_IMAGE = {
    "title": "  Moje zdjęcie Księżyca ",
    "description": "Zrobione przez teleskop",
    "keywords": ["księżyc", "teleskop"],
    "thumb_url": "https://example.com/moon-thumb.jpg",
    "image_url": "https://example.com/moon.jpg",
}


def test_create_and_get(client: TestClient) -> None:
    created = client.post("/api/images", json=NEW_IMAGE)

    assert created.status_code == 201
    body = created.json()
    assert body["title"] == "Moje zdjęcie Księżyca"  # spacje obcięte
    assert body["source"] == "user"
    assert body["nasa_id"] is None

    fetched = client.get(f"/api/images/{body['id']}")
    assert fetched.status_code == 200
    assert fetched.json() == body


def test_create_validation(client: TestClient) -> None:
    assert client.post("/api/images", json={"title": "   "}).status_code == 422
    assert client.post("/api/images", json={}).status_code == 422
    assert client.post("/api/images", json={"title": "x", "image_url": "ftp://zly"}).status_code == 422


def test_list_with_pagination_newest_first(client: TestClient) -> None:
    ids = [client.post("/api/images", json={"title": f"Zdjęcie {i}"}).json()["id"] for i in range(5)]

    first = client.get("/api/images", params={"skip": 0, "limit": 2}).json()
    second = client.get("/api/images", params={"skip": 2, "limit": 2}).json()

    assert first["total"] == 5
    assert [i["id"] for i in first["items"]] == [ids[4], ids[3]]
    assert [i["id"] for i in second["items"]] == [ids[2], ids[1]]


def test_list_filter_by_source(client: TestClient, fake_nasa: FakeNasaClient) -> None:
    fake_nasa.results["mars"] = [nasa_image("M1"), nasa_image("M2")]
    client.get("/api/search", params={"q": "mars"})
    client.post("/api/images", json={"title": "Moje"})

    assert client.get("/api/images").json()["total"] == 3
    assert client.get("/api/images", params={"source": "user"}).json()["total"] == 1
    assert client.get("/api/images", params={"source": "nasa"}).json()["total"] == 2


def test_update(client: TestClient) -> None:
    image_id = client.post("/api/images", json=NEW_IMAGE).json()["id"]

    updated = client.put(f"/api/images/{image_id}", json={"title": "Nowy tytuł", "keywords": ["a"]})

    assert updated.status_code == 200
    assert updated.json()["title"] == "Nowy tytuł"
    assert updated.json()["description"] is None  # PUT = pełna zamiana pól
    assert client.get(f"/api/images/{image_id}").json()["title"] == "Nowy tytuł"


def test_edited_nasa_image_keeps_changes_in_search(client: TestClient, fake_nasa: FakeNasaClient) -> None:
    fake_nasa.results["mars"] = [nasa_image("M1", "Oryginał")]
    image_id = client.get("/api/search", params={"q": "mars"}).json()["items"][0]["id"]

    client.put(f"/api/images/{image_id}", json={"title": "Poprawiony"})
    result = client.get("/api/search", params={"q": "mars"}).json()

    assert result["source"] == "database"
    assert result["items"][0]["title"] == "Poprawiony"
    assert result["items"][0]["source"] == "nasa"


def test_delete(client: TestClient, fake_nasa: FakeNasaClient) -> None:
    fake_nasa.results["mars"] = [nasa_image("M1"), nasa_image("M2")]
    items = client.get("/api/search", params={"q": "mars"}).json()["items"]

    assert client.delete(f"/api/images/{items[0]['id']}").status_code == 204
    assert client.get(f"/api/images/{items[0]['id']}").status_code == 404

    # usunięte zdjęcie znika też z wyników wyszukiwania
    result = client.get("/api/search", params={"q": "mars"}).json()
    assert result["source"] == "database"
    assert [i["nasa_id"] for i in result["items"]] == ["M2"]


def test_missing_image_returns_404(client: TestClient) -> None:
    assert client.get("/api/images/999").status_code == 404
    assert client.put("/api/images/999", json={"title": "x"}).status_code == 404
    assert client.delete("/api/images/999").status_code == 404


def test_dates_are_returned_in_utc(client: TestClient) -> None:
    body = client.post("/api/images", json={"title": "x", "date_created": "2024-05-01T00:00:00Z"}).json()

    assert body["date_created"] == "2024-05-01T00:00:00Z"
    assert body["created_at"].endswith("Z")
