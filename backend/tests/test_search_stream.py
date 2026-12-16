import json

from fastapi.testclient import TestClient

from tests.conftest import FakeNasaClient, nasa_image


def _read_stream(client: TestClient, query: str) -> tuple[str, list[dict]]:
    with client.stream("GET", "/api/search/stream", params={"q": query}) as response:
        assert response.status_code == 200
        lines = [json.loads(line) for line in response.iter_lines() if line]
        return response.headers["content-type"], lines


def test_stream_sends_one_line_per_image(client: TestClient, fake_nasa: FakeNasaClient) -> None:
    fake_nasa.results["supernova"] = [nasa_image("A1"), nasa_image("A2"), nasa_image("A3")]

    content_type, lines = _read_stream(client, "Supernova")

    assert content_type.startswith("application/x-ndjson")
    assert lines[0] == {"type": "meta", "query": "supernova", "source": "nasa", "count": 3}
    assert [line["image"]["nasa_id"] for line in lines[1:-1]] == ["A1", "A2", "A3"]
    assert all(line["type"] == "image" for line in lines[1:-1])
    assert lines[-1] == {"type": "end"}


def test_stream_second_time_from_database(client: TestClient, fake_nasa: FakeNasaClient) -> None:
    fake_nasa.results["supernova"] = [nasa_image("A1")]
    _read_stream(client, "supernova")

    _, lines = _read_stream(client, "supernova")

    assert lines[0]["source"] == "database"
    assert fake_nasa.calls == ["supernova"]


def test_stream_nasa_error_returns_502(client: TestClient, fake_nasa: FakeNasaClient) -> None:
    fake_nasa.fail = True

    assert client.get("/api/search/stream", params={"q": "moon"}).status_code == 502
