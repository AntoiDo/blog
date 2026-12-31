"""StorageService abstraction for local uploads (future-ready for R2 / OSS)."""

from __future__ import annotations

import re
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from .. import config

StorageCategory = Literal["images", "audio"]


@dataclass(frozen=True)
class StoredFile:
    url: str
    filename: str
    size: int


class StorageService(ABC):
    """Abstract file storage interface so local disk can later be swapped for R2 / OSS."""

    @abstractmethod
    def save(
        self,
        data: bytes,
        original_filename: str,
        extension: str,
        category: StorageCategory,
    ) -> StoredFile:
        """Persist bytes and return public URL + stored filename + byte size."""

    @abstractmethod
    def delete(self, url: str) -> None:
        """Delete a previously stored object by its public URL if it exists."""


def _sanitize_stem(filename: str) -> str:
    stem = Path(filename).stem.lower()
    cleaned = re.sub(r"[^a-z0-9_-]+", "-", stem).strip("-")
    return (cleaned or "upload")[:48]


class LocalStorageService(StorageService):
    """Stores uploaded assets under backend/uploads/{images|audio}."""

    def __init__(self, base_dir: Path | None = None) -> None:
        self._base_dir = base_dir or config.UPLOADS_DIR

    def save(
        self,
        data: bytes,
        original_filename: str,
        extension: str,
        category: StorageCategory,
    ) -> StoredFile:
        target_dir = self._base_dir / category
        target_dir.mkdir(parents=True, exist_ok=True)

        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        short_id = uuid.uuid4().hex[:8]
        safe_stem = _sanitize_stem(original_filename)
        ext = extension if extension.startswith(".") else f".{extension}"
        stored_name = f"{stamp}_{short_id}_{safe_stem}{ext}"

        target_path = target_dir / stored_name
        target_path.write_bytes(data)

        return StoredFile(
            url=f"/uploads/{category}/{stored_name}",
            filename=stored_name,
            size=len(data),
        )

    def delete(self, url: str) -> None:
        prefix = "/uploads/"
        if not url.startswith(prefix):
            return
        rel = url[len(prefix) :]
        candidate = (self._base_dir / rel).resolve()
        base_resolved = self._base_dir.resolve()
        if base_resolved in candidate.parents and candidate.is_file():
            candidate.unlink(missing_ok=True)


def get_storage_service() -> StorageService:
    """Factory returning the active storage backend."""
    # Future: inspect config.STORAGE_DRIVER == "r2" / "oss" and return cloud adapter.
    return LocalStorageService(config.UPLOADS_DIR)
