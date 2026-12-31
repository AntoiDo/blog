"""FastAPI application entrypoint for OTAKU ARCHIVE // LOG_v2.0."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import STATIC_DIR, UPLOAD_AUDIO_DIR, UPLOAD_IMAGES_DIR, UPLOADS_DIR
from .database import init_db
from .routers import auth, links, media, posts, site, tracks
from .seed import seed_database


@asynccontextmanager
async def lifespan(_app: FastAPI):
    STATIC_DIR.mkdir(parents=True, exist_ok=True)
    UPLOAD_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    UPLOAD_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    init_db()
    seed_database()
    yield


app = FastAPI(
    title="OTAKU ARCHIVE // LOG_v2.0 API",
    description="Minimal single-author FastAPI + SQLite backend for the Risograph Indie Zine blog.",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_AUDIO_DIR.mkdir(parents=True, exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/uploads", StaticFiles(directory=UPLOADS_DIR), name="uploads")

app.include_router(auth.router)
app.include_router(posts.router)
app.include_router(media.router)
app.include_router(tracks.router)
app.include_router(links.router)
app.include_router(site.router)
