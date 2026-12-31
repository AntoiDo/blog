"""Application paths and configuration."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
DATA_DIR = BACKEND_DIR / "data"
STATIC_DIR = BACKEND_DIR / "static"
FIGURES_DIR = STATIC_DIR / "figures"

DB_PATH = DATA_DIR / "blog.db"
ASCII_ART_PATH = PROJECT_ROOT / "scripts" / "output" / "ascii-heroine.txt"
SOURCE_PORTRAIT_PATH = PROJECT_ROOT / "ascii-heroine.jpeg"

SITE_TITLE = "OTAKU ARCHIVE // LOG_v1.0"
HERO_TITLE = "OTAKU LOG"
HERO_SUBTITLE = "PLAYLIST & DIGITAL ARCHIVE"
HERO_DESCRIPTION = (
    "A scattered, personal notebook on anime music,\n"
    "software experiments, and digital culture. v1.0"
)
HERO_EST = "EST. 2024 / UPDATED WEEKLY / [0x2A]"
HERO_TAG = "[ANISONG_TECH_LOG]"
