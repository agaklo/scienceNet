"""Punkt startowy backendu ScienceNet."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import health

settings = get_settings()

app = FastAPI(
    title="ScienceNet API",
    description="Wyszukiwanie zdjęć NASA: najpierw baza danych, potem API NASA.",
    version="0.1.0",
)

# CORS – pozwala frontendowi (Next.js na porcie 3000) wołać backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
