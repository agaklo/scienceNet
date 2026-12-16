"""Tabele bazy danych."""
import enum
from datetime import UTC, datetime

from sqlalchemy import JSON, Column, DateTime, Enum, ForeignKey, String, Table, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(UTC)


class ImageSource(enum.StrEnum):
    NASA = "nasa"  # pobrane z API NASA
    USER = "user"  # dodane ręcznie przez użytkownika


# Powiązanie fraza <-> zdjęcia (wiele-do-wielu): jedno zdjęcie może pasować do wielu fraz.
search_query_images = Table(
    "search_query_images",
    Base.metadata,
    Column("search_query_id", ForeignKey("search_queries.id", ondelete="CASCADE"), primary_key=True),
    Column("image_id", ForeignKey("images.id", ondelete="CASCADE"), primary_key=True),
)


class Image(Base):
    __tablename__ = "images"

    id: Mapped[int] = mapped_column(primary_key=True)
    nasa_id: Mapped[str | None] = mapped_column(String(200), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(500))
    description: Mapped[str | None] = mapped_column(Text)
    date_created: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    center: Mapped[str | None] = mapped_column(String(100))
    keywords: Mapped[list[str]] = mapped_column(JSON, default=list)
    thumb_url: Mapped[str | None] = mapped_column(String(1000))  # miniatura (~thumb)
    image_url: Mapped[str | None] = mapped_column(String(1000))  # większa wersja (~medium)
    # tłumaczenie maszynowe na polski (puste = jeszcze nieprzetłumaczone)
    title_pl: Mapped[str | None] = mapped_column(String(1000))
    description_pl: Mapped[str | None] = mapped_column(Text)
    source: Mapped[ImageSource] = mapped_column(
        Enum(ImageSource, values_callable=lambda e: [m.value for m in e]), default=ImageSource.USER
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    queries: Mapped[list["SearchQuery"]] = relationship(
        secondary=search_query_images, back_populates="images"
    )


class SearchQuery(Base):
    """Zapamiętana fraza – dzięki niej wiemy, że NASA była już o nią pytana."""

    __tablename__ = "search_queries"

    id: Mapped[int] = mapped_column(primary_key=True)
    query: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    images: Mapped[list[Image]] = relationship(
        secondary=search_query_images, back_populates="queries", order_by=Image.id
    )
