"""Wspólne ustawienia testów: baza w pamięci i udawane API NASA."""
import os

# Musi być ustawione przed importem aplikacji – testy nie dotykają pliku sciencenet.db.
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"

from collections.abc import AsyncIterator, Iterator  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app import models  # noqa: E402, F401
from app.database import Base, get_session  # noqa: E402
from app.dependencies import get_nasa_client, get_translator  # noqa: E402
from app.main import app  # noqa: E402
from app.nasa_client import NasaApiError, NasaImage  # noqa: E402
from app.translator import TranslationError  # noqa: E402


class FakeNasaClient:
    """Udaje API NASA i liczy, ile razy je odpytano."""

    def __init__(self) -> None:
        self.calls: list[str] = []
        self.results: dict[str, list[NasaImage]] = {}
        self.fail = False

    async def search_images(self, query: str) -> list[NasaImage]:
        self.calls.append(query)
        if self.fail:
            raise NasaApiError("niedostępne")
        return self.results.get(query, [])


class FakeTranslator:
    """Udaje model tłumaczący: dopisuje „[PL] ” i zapamiętuje przetłumaczone teksty."""

    name = "Udawany tłumacz"

    def __init__(self) -> None:
        self.calls: list[str] = []
        self.fail = False

    def translate(self, text: str) -> str:
        self.calls.append(text)
        if self.fail:
            raise TranslationError("model niedostępny")
        return f"[PL] {text}"


def nasa_image(nasa_id: str, title: str = "Zdjęcie") -> NasaImage:
    return NasaImage(
        nasa_id=nasa_id,
        title=title,
        keywords=["test"],
        thumb_url=f"https://example.com/{nasa_id}~thumb.jpg",
        image_url=f"https://example.com/{nasa_id}~medium.jpg",
    )


@pytest.fixture
def fake_nasa() -> FakeNasaClient:
    return FakeNasaClient()


@pytest.fixture
def fake_translator() -> FakeTranslator:
    return FakeTranslator()


@pytest.fixture
def client(fake_nasa: FakeNasaClient, fake_translator: FakeTranslator) -> Iterator[TestClient]:
    # osobna, pusta baza w pamięci dla każdego testu
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    sessions = async_sessionmaker(engine, expire_on_commit=False)

    async def override_session() -> AsyncIterator[AsyncSession]:
        async with sessions() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    app.dependency_overrides[get_nasa_client] = lambda: fake_nasa
    app.dependency_overrides[get_translator] = lambda: fake_translator

    with TestClient(app) as test_client:
        test_client.portal.call(_create_tables, engine)
        yield test_client

    app.dependency_overrides.clear()


async def _create_tables(engine) -> None:  # type: ignore[no-untyped-def]
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
