"""CRUD zdjęć: lista, szczegóły, dodawanie, edycja, usuwanie; tłumaczenie opisu."""
import asyncio
import logging
import time
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.dependencies import get_translator
from app.models import Image, ImageSource
from app.schemas import ImageCreate, ImagePage, ImageRead, ImageUpdate
from app.translator import TranslationError, Translator

logger = logging.getLogger("sciencenet")

router = APIRouter(prefix="/api/images", tags=["images"])

Session = Annotated[AsyncSession, Depends(get_session)]


async def _get_or_404(session: AsyncSession, image_id: int) -> Image:
    image = await session.get(Image, image_id)
    if image is None:
        raise HTTPException(status_code=404, detail="Nie znaleziono zdjęcia")
    return image


@router.get("", response_model=ImagePage)
async def list_images(
    session: Session,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    source: ImageSource | None = None,
) -> ImagePage:
    """Lista zdjęć z bazy, od najnowszych (paginacja przez skip/limit)."""
    filters = [Image.source == source] if source else []
    total = await session.scalar(select(func.count()).select_from(Image).where(*filters))
    stmt = select(Image).where(*filters).order_by(Image.id.desc()).offset(skip).limit(limit)
    images = (await session.execute(stmt)).scalars().all()
    return ImagePage(
        total=total or 0,
        skip=skip,
        limit=limit,
        items=[ImageRead.model_validate(img) for img in images],
    )


@router.get("/{image_id}", response_model=ImageRead)
async def get_image(image_id: int, session: Session) -> Image:
    return await _get_or_404(session, image_id)


@router.post("", response_model=ImageRead, status_code=status.HTTP_201_CREATED)
async def create_image(data: ImageCreate, session: Session) -> Image:
    image = Image(**data.model_dump(), source=ImageSource.USER)
    session.add(image)
    await session.commit()
    await session.refresh(image)
    return image


@router.put("/{image_id}", response_model=ImageRead)
async def update_image(image_id: int, data: ImageUpdate, session: Session) -> Image:
    image = await _get_or_404(session, image_id)
    values = data.model_dump()
    if values["title"] != image.title or values["description"] != image.description:
        # tekst się zmienił – stare tłumaczenie jest nieaktualne
        image.title_pl = None
        image.description_pl = None
    for field, value in values.items():
        setattr(image, field, value)
    await session.commit()
    await session.refresh(image)
    return image


@router.delete("/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_image(image_id: int, session: Session) -> Response:
    image = await _get_or_404(session, image_id)
    await session.delete(image)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{image_id}/translate", response_model=ImageRead)
async def translate_image(
    image_id: int,
    session: Session,
    translator: Annotated[Translator, Depends(get_translator)],
) -> Image:
    """Tłumaczy tytuł i opis na polski modelem i zapisuje wynik w bazie.

    Gdy tłumaczenie już jest w bazie, zwraca je od razu (model nie jest uruchamiany).
    """
    image = await _get_or_404(session, image_id)
    if image.title_pl is not None:
        return image

    started = time.perf_counter()
    try:
        # model działa na procesorze i blokuje – osobny wątek nie zatrzymuje serwera
        title_pl = await asyncio.to_thread(translator.translate, image.title)
        description_pl = (
            await asyncio.to_thread(translator.translate, image.description) if image.description else None
        )
    except TranslationError as exc:
        logger.warning("Tłumaczenie zdjęcia %s nie powiodło się: %s", image_id, exc)
        raise HTTPException(status_code=503, detail=f"Tłumacz niedostępny: {exc}") from exc

    image.title_pl = title_pl
    image.description_pl = description_pl
    await session.commit()
    await session.refresh(image)
    logger.info(
        "Przetłumaczono zdjęcie %s modelem %s w %.2f s", image_id, translator.name, time.perf_counter() - started
    )
    return image
