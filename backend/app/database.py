"""Połączenie z bazą danych (SQLite przez SQLAlchemy, w trybie asynchronicznym)."""
from collections.abc import AsyncIterator

from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import get_settings

engine = create_async_engine(get_settings().database_url)


@event.listens_for(engine.sync_engine, "connect")
def _enable_sqlite_foreign_keys(dbapi_connection, _record) -> None:  # type: ignore[no-untyped-def]
    """SQLite domyślnie nie pilnuje kluczy obcych – włączamy to przy każdym połączeniu."""
    if engine.dialect.name == "sqlite":
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    """Klasa bazowa dla wszystkich tabel."""


async def create_tables() -> None:
    """Tworzy brakujące tabele (wywoływane przy starcie aplikacji)."""
    # import modeli rejestruje tabele w Base.metadata
    from app import models  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncIterator[AsyncSession]:
    """Zależność FastAPI: jedna sesja bazy na jedno zapytanie HTTP."""
    async with SessionLocal() as session:
        yield session
