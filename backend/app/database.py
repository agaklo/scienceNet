"""Połączenie z bazą danych (SQLite przez SQLAlchemy, w trybie asynchronicznym)."""
from collections.abc import AsyncIterator

from sqlalchemy import event, inspect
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
        await conn.run_sync(add_missing_columns)


def add_missing_columns(sync_conn) -> None:  # type: ignore[no-untyped-def]
    """Dopisuje do istniejących tabel kolumny dodane w nowszej wersji aplikacji.

    create_all tworzy tylko brakujące tabele, a nie kolumny – bez tego istniejąca
    baza (np. sciencenet.db z wcześniej pobranymi zdjęciami) nie miałaby nowych pól.
    Dotyczy wyłącznie kolumn, które mogą być puste.
    """
    inspector = inspect(sync_conn)
    existing_tables = set(inspector.get_table_names())
    for table in Base.metadata.sorted_tables:
        if table.name not in existing_tables:
            continue
        existing = {col["name"] for col in inspector.get_columns(table.name)}
        for column in table.columns:
            if column.name not in existing and column.nullable:
                column_type = column.type.compile(dialect=sync_conn.dialect)
                sync_conn.exec_driver_sql(
                    f'ALTER TABLE "{table.name}" ADD COLUMN "{column.name}" {column_type}'
                )


async def get_session() -> AsyncIterator[AsyncSession]:
    """Zależność FastAPI: jedna sesja bazy na jedno zapytanie HTTP."""
    async with SessionLocal() as session:
        yield session
