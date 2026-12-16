import asyncio
import json
import logging
from collections.abc import AsyncIterator
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_session
from app.dependencies import get_nasa_client
from app.nasa_client import NasaApiError, NasaClient
from app.schemas import ImageRead, SearchResponse
from app.services.search import SearchResult, search_images

router = APIRouter(prefix="/api", tags=["search"])
logger = logging.getLogger("sciencenet.search")

QueryParam = Annotated[
    str, Query(min_length=1, max_length=200, description="Szukana fraza, np. Supernova")
]
Session = Annotated[AsyncSession, Depends(get_session)]
Nasa = Annotated[NasaClient, Depends(get_nasa_client)]


async def _run_search(session: AsyncSession, nasa: NasaClient, q: str) -> SearchResult:
    if not q.strip():
        raise HTTPException(status_code=422, detail="Fraza nie może być pusta")
    try:
        return await search_images(session, nasa, q)
    except NasaApiError as exc:
        logger.warning('Wyszukiwanie "%s": API NASA niedostępne – błąd 502 (%s)', q.strip().lower(), exc)
        raise HTTPException(status_code=502, detail="API NASA jest chwilowo niedostępne") from exc


@router.get("/search", response_model=SearchResponse)
async def search(q: QueryParam, session: Session, nasa: Nasa) -> SearchResponse:
    """Szuka zdjęć: najpierw w bazie danych, a gdy nic nie ma – w API NASA. Cała odpowiedź naraz."""
    result = await _run_search(session, nasa, q)
    return SearchResponse(
        query=result.query,
        source=result.source,
        count=len(result.images),
        items=[ImageRead.model_validate(img) for img in result.images],
    )


def _line(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False) + "\n"


@router.get(
    "/search/stream",
    response_class=StreamingResponse,
    responses={200: {"content": {"application/x-ndjson": {}}}},
)
async def search_stream(q: QueryParam, session: Session, nasa: Nasa) -> StreamingResponse:
    """Jak /api/search, ale wyniki płyną strumieniem – jedna linia JSON (NDJSON) na zdjęcie.

    Kolejne linie:
    - `{"type": "meta", "query": ..., "source": "database" | "nasa", "count": N}`
    - `{"type": "image", "image": {...}}` – N razy, po jednym zdjęciu
    - `{"type": "end"}`
    """
    # Wyszukiwanie przed startem strumienia: błąd NASA zwracamy jako zwykły kod 502.
    result = await _run_search(session, nasa, q)
    images = [ImageRead.model_validate(img).model_dump(mode="json") for img in result.images]
    delay = get_settings().stream_delay_ms / 1000

    async def lines() -> AsyncIterator[str]:
        yield _line({"type": "meta", "query": result.query, "source": result.source, "count": len(images)})
        for image in images:
            yield _line({"type": "image", "image": image})
            await asyncio.sleep(delay)  # oddaje sterowanie – każda linia wysyłana osobno
        yield _line({"type": "end"})

    return StreamingResponse(
        lines(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
