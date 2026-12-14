from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.dependencies import get_nasa_client
from app.nasa_client import NasaApiError, NasaClient
from app.schemas import ImageRead, SearchResponse
from app.services.search import search_images

router = APIRouter(prefix="/api", tags=["search"])


@router.get("/search", response_model=SearchResponse)
async def search(
    q: Annotated[str, Query(min_length=1, max_length=200, description="Szukana fraza, np. Supernova")],
    session: Annotated[AsyncSession, Depends(get_session)],
    nasa: Annotated[NasaClient, Depends(get_nasa_client)],
) -> SearchResponse:
    """Szuka zdjęć: najpierw w bazie danych, a gdy nic nie ma – w API NASA."""
    if not q.strip():
        raise HTTPException(status_code=422, detail="Fraza nie może być pusta")
    try:
        result = await search_images(session, nasa, q)
    except NasaApiError as exc:
        raise HTTPException(status_code=502, detail="API NASA jest chwilowo niedostępne") from exc
    return SearchResponse(
        query=result.query,
        source=result.source,
        count=len(result.images),
        items=[ImageRead.model_validate(img) for img in result.images],
    )
