"""Tłumaczenie tytułu i opisu zdjęcia (model podmieniony na udawany)."""
import asyncio

from sqlalchemy import Column, Integer, MetaData, String, Table, inspect
from sqlalchemy.ext.asyncio import create_async_engine

from app.database import add_missing_columns
from tests.conftest import FakeTranslator

NEW_IMAGE = {"title": "Saturn rings", "description": "A view of the rings."}


def create(client) -> dict:  # type: ignore[no-untyped-def]
    response = client.post("/api/images", json=NEW_IMAGE)
    assert response.status_code == 201
    return response.json()


def test_new_image_has_no_translation(client) -> None:  # type: ignore[no-untyped-def]
    image = create(client)
    assert image["title_pl"] is None
    assert image["description_pl"] is None


def test_translate_saves_translation(client, fake_translator: FakeTranslator) -> None:  # type: ignore[no-untyped-def]
    image = create(client)

    response = client.post(f"/api/images/{image['id']}/translate")

    assert response.status_code == 200
    body = response.json()
    assert body["title_pl"] == "[PL] Saturn rings"
    assert body["description_pl"] == "[PL] A view of the rings."
    assert body["title"] == "Saturn rings"  # oryginał zostaje
    # tłumaczenie jest zapisane w bazie
    assert client.get(f"/api/images/{image['id']}").json()["title_pl"] == "[PL] Saturn rings"


def test_second_translate_uses_database(client, fake_translator: FakeTranslator) -> None:  # type: ignore[no-untyped-def]
    image = create(client)
    client.post(f"/api/images/{image['id']}/translate")
    calls = len(fake_translator.calls)

    response = client.post(f"/api/images/{image['id']}/translate")

    assert response.status_code == 200
    assert len(fake_translator.calls) == calls  # model nie był uruchamiany ponownie


def test_translate_without_description(client, fake_translator: FakeTranslator) -> None:  # type: ignore[no-untyped-def]
    image = client.post("/api/images", json={"title": "Moon"}).json()

    body = client.post(f"/api/images/{image['id']}/translate").json()

    assert body["title_pl"] == "[PL] Moon"
    assert body["description_pl"] is None
    assert fake_translator.calls == ["Moon"]


def test_translate_error_returns_503(client, fake_translator: FakeTranslator) -> None:  # type: ignore[no-untyped-def]
    image = create(client)
    fake_translator.fail = True

    response = client.post(f"/api/images/{image['id']}/translate")

    assert response.status_code == 503
    assert "Tłumacz niedostępny" in response.json()["detail"]
    assert client.get(f"/api/images/{image['id']}").json()["title_pl"] is None


def test_translate_missing_image_404(client) -> None:  # type: ignore[no-untyped-def]
    assert client.post("/api/images/999/translate").status_code == 404


def test_edit_text_clears_translation(client) -> None:  # type: ignore[no-untyped-def]
    image = create(client)
    client.post(f"/api/images/{image['id']}/translate")

    body = client.put(f"/api/images/{image['id']}", json={**NEW_IMAGE, "title": "Saturn"}).json()

    assert body["title_pl"] is None
    assert body["description_pl"] is None


def test_edit_other_fields_keeps_translation(client) -> None:  # type: ignore[no-untyped-def]
    image = create(client)
    client.post(f"/api/images/{image['id']}/translate")

    body = client.put(f"/api/images/{image['id']}", json={**NEW_IMAGE, "center": "JPL"}).json()

    assert body["title_pl"] == "[PL] Saturn rings"


def test_add_missing_columns_updates_old_database() -> None:
    """Stara baza (bez kolumn tłumaczenia) dostaje je przy starcie aplikacji."""

    async def run() -> set[str]:
        engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        old = MetaData()
        Table("images", old, Column("id", Integer, primary_key=True), Column("title", String(500)))
        async with engine.begin() as conn:
            await conn.run_sync(old.create_all)
            await conn.run_sync(add_missing_columns)
            columns = await conn.run_sync(
                lambda sync: {c["name"] for c in inspect(sync).get_columns("images")}
            )
        await engine.dispose()
        return columns

    columns = asyncio.run(run())
    assert {"title_pl", "description_pl", "image_url"} <= columns
