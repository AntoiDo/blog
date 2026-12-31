"""Application paths, environment configuration, and upload policies."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
DATA_DIR = BACKEND_DIR / "data"
STATIC_DIR = BACKEND_DIR / "static"
FIGURES_DIR = STATIC_DIR / "figures"
UPLOADS_DIR = BACKEND_DIR / "uploads"
UPLOAD_IMAGES_DIR = UPLOADS_DIR / "images"
UPLOAD_AUDIO_DIR = UPLOADS_DIR / "audio"

# Load backend/.env first, then fallback to project root .env
load_dotenv(BACKEND_DIR / ".env")
load_dotenv(PROJECT_ROOT / ".env")

DB_PATH = DATA_DIR / "blog.db"
ASCII_ART_PATH = PROJECT_ROOT / "scripts" / "output" / "ascii-heroine.txt"
SOURCE_PORTRAIT_PATH = PROJECT_ROOT / "ascii-heroine.jpeg"

# Single-author admin authentication settings
ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH", "").strip()
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
SESSION_SECRET = os.getenv("SESSION_SECRET", "dev-riso-archive-session-secret-change-me")
SESSION_COOKIE_NAME = "otaku_admin_session"
SESSION_MAX_AGE_SECONDS = 7 * 24 * 3600
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"

# Storage settings
STORAGE_DRIVER = os.getenv("STORAGE_DRIVER", "local").strip().lower()

ALLOWED_IMAGE_MIME_TYPES = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
MAX_IMAGE_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB

ALLOWED_AUDIO_MIME_TYPES = {
    "audio/mpeg": ".mp3",
    "audio/mp3": ".mp3",
    "audio/wav": ".wav",
    "audio/x-wav": ".wav",
    "audio/ogg": ".ogg",
    "audio/mp4": ".m4a",
    "audio/x-m4a": ".m4a",
}
MAX_AUDIO_UPLOAD_BYTES = 30 * 1024 * 1024  # 30 MB

# Site display metadata
SITE_TITLE = "OTAKU ARCHIVE"
HERO_TITLE = "OTAKU LOG"
HERO_SUBTITLE = "PLAYLIST & DIGITAL ARCHIVE"
HERO_DESCRIPTION = "自信人生二百年\n会当水击三千里"
HERO_EST = ""
HERO_TAG = ""
