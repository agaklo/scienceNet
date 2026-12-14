"""Wyszukiwanie: najpierw baza danych, a gdy w niej nic nie ma – API NASA."""
import re
from dataclasses import dataclass
from typing import Literal

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Image, ImageSource, SearchQuery
from app.nasa_client import NasaClient, NasaImage


@dataclass
class SearchResult:
    query: str
    source: Literal["database", "nasa"]
    images: list[Image]


def normalize_query(query: str) -> str:
    """'  Supernova   Remnant ' -> 'supernova remnant' (ta sama fraza = ten sam wpis w bazie)."""
    return re.sub(r"\s+", " ", query).strip().lower()


async def _find_query(session: AsyncSession, query: str) -> SearchQuery | None:
    stmt = (
        select(SearchQuery)
        .where(SearchQuery.query == query)
        .options(selectinload(SearchQuery.images))
    )
    return (await session.execute(stmt)).scalar_one_or_none()


async def _save_nasa_results(
    session: AsyncSession, query: str, nasa_images: list[NasaImage]
) -> list[Image]:
    """Zapisuje zdjęcia (bez duplikatów po nasa_id) i powiązuje je z frazą."""
    nasa_ids = [img.nasa_id for img in nasa_images]
    existing = {
        img.nasa_id: img
        for img in (await session.execute(select(Image).where(Image.nasa_id.in_(nasa_ids)))).scalars()
    }

    images: list[Image] = []
    seen: set[str] = set()
    for item in nasa_images:
        if item.nasa_id in seen:
            continue
        seen.add(item.nasa_id)
        # zdjęcie już jest w bazie (np. z innej frazy) – nie nadpisujemy zmian użytkownika
        image = existing.get(item.nasa_id) or Image(
            nasa_id=item.nasa_id,
            title=item.title,
            description=item.description,
            date_created=item.date_created,
            center=item.center,
            keywords=item.keywords,
            thumb_url=item.thumb_url,
            image_url=item.image_url,
            source=ImageSource.NASA,
        )
        images.append(image)

    search_query = await _find_query(session, query)
    if search_query is None:
        search_query = SearchQuery(query=query)
        session.add(search_query)
    search_query.images = images
    await session.commit()
    return images


async def search_images(session: AsyncSession, nasa: NasaClient, raw_query: str) -> SearchResult:
    query = normalize_query(raw_query)

    # 1. Najpierw baza danych
    cached = await _find_query(session, query)
    if cached is not None and cached.images:
        return SearchResult(query=query, source="database", images=list(cached.images))

    # 2. W bazie nic nie ma -> API NASA, a wyniki zapisujemy do bazy
    nasa_images = await nasa.search_images(query)
    try:
        images = await _save_nasa_results(session, query, nasa_images)
    except IntegrityError:
        # ktoś w tym samym momencie zapisał tę samą frazę – bierzemy to, co jest w bazie
        await session.rollback()
        cached = await _find_query(session, query)
        images = list(cached.images) if cached else []
    return SearchResult(query=query, source="nasa", images=images)
