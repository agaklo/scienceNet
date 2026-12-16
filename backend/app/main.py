"""Punkt startowy backendu ScienceNet."""
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import create_tables
from app.logging_config import setup_logging
from app.routers import health, images, search

settings = get_settings()
setup_logging()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    await create_tables()  # przy pierwszym starcie tworzy plik bazy i tabele
    yield


app = FastAPI(
    title="ScienceNet API",
    description="Wyszukiwanie zdjęć NASA: najpierw baza danych, potem API NASA.",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS – pozwala frontendowi (Next.js na porcie 3000) wołać backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(search.router)
app.include_router(images.router)
