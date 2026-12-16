"""CRUD zdjęć: lista, szczegóły, dodawanie, edycja, usuwanie."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.models import Image, ImageSource
from app.schemas import ImageCreate, ImagePage, ImageRead, ImageUpdate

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
    for field, value in data.model_dump().items():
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
