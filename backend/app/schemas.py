"""Schematy danych wysyłanych i odbieranych przez API (walidacja Pydantic)."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

from app.models import ImageSource


class ImageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nasa_id: str | None
    title: str
    description: str | None
    date_created: datetime | None
    center: str | None
    keywords: list[str]
    thumb_url: str | None
    image_url: str | None
    source: ImageSource
    created_at: datetime
    updated_at: datetime


class SearchResponse(BaseModel):
    query: str
    source: Literal["database", "nasa"]  # skąd przyszły wyniki
    count: int
    items: list[ImageRead]
