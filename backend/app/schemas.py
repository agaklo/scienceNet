"""Schematy danych wysyłanych i odbieranych przez API (walidacja Pydantic)."""
from datetime import UTC, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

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
    title_pl: str | None = None  # tłumaczenie maszynowe (None = jeszcze nie przetłumaczono)
    description_pl: str | None = None
    source: ImageSource
    created_at: datetime
    updated_at: datetime

    @field_validator("date_created", "created_at", "updated_at")
    @classmethod
    def assume_utc(cls, value: datetime | None) -> datetime | None:
        """SQLite nie zapisuje strefy czasowej – wszystkie daty w bazie są w UTC."""
        if value is not None and value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value


class SearchResponse(BaseModel):
    query: str
    source: Literal["database", "nasa"]  # skąd przyszły wyniki
    count: int
    items: list[ImageRead]


URL_PATTERN = r"^https?://\S+$"


class ImageBase(BaseModel):
    """Pola, które użytkownik może ustawić przy dodawaniu i edycji zdjęcia."""

    title: str = Field(min_length=1, max_length=500)
    description: str | None = Field(default=None, max_length=10_000)
    date_created: datetime | None = None
    center: str | None = Field(default=None, max_length=100)
    keywords: list[Annotated[str, Field(min_length=1, max_length=100)]] = Field(
        default_factory=list, max_length=50
    )
    thumb_url: str | None = Field(default=None, max_length=1000, pattern=URL_PATTERN)
    image_url: str | None = Field(default=None, max_length=1000, pattern=URL_PATTERN)

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Tytuł nie może być pusty")
        return value.strip()


class ImageCreate(ImageBase):
    """POST /api/images"""


class ImageUpdate(ImageBase):
    """PUT /api/images/{id} – pełna edycja (formularz wysyła wszystkie pola)."""


class ImagePage(BaseModel):
    """Jedna strona listy zdjęć (paginacja / nieskończone przewijanie)."""

    total: int
    skip: int
    limit: int
    items: list[ImageRead]
