"""Media upload and listing endpoints (supports images and audio files)."""

from __future__ import annotations

import mimetypes
from datetime import datetime, timezone
from typing import List, Literal

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from .. import config
from ..auth import require_admin
from ..database import get_db
from pathlib import Path
from ..schemas import AudioMeta, MediaItem, MediaUploadResponse
from ..services.audio_meta import extract_audio_metadata
from ..services.storage import StorageCategory, get_storage_service

router = APIRouter(prefix="/api/media", tags=["media"])


def _row_to_media(row) -> MediaItem:
    return MediaItem(
        id=row["id"],
        url=row["url"],
        filename=row["filename"],
        mime_type=row["mime_type"],
        size=row["size"],
        caption=row["caption"],
        created_at=row["created_at"],
    )


def _format_archival_markdown(url: str, caption: str, filename: str) -> str:
    clean_caption = caption.strip() or filename
    return f"![FIG // {clean_caption} | SCREEN_CAPTURE // UPLOAD]({url})"


def _resolve_media_policy(
    raw_content_type: str | None, filename: str | None
) -> tuple[str, str, StorageCategory, Literal["image", "audio"], int]:
    mime_type = (raw_content_type or "").lower().strip()
    if not mime_type or mime_type == "application/octet-stream":
        guessed, _ = mimetypes.guess_type(filename or "")
        if guessed:
            mime_type = guessed.lower()

    if mime_type in config.ALLOWED_IMAGE_MIME_TYPES:
        return (
            mime_type,
            config.ALLOWED_IMAGE_MIME_TYPES[mime_type],
            "images",
            "image",
            config.MAX_IMAGE_UPLOAD_BYTES,
        )

    if mime_type in config.ALLOWED_AUDIO_MIME_TYPES:
        return (
            mime_type,
            config.ALLOWED_AUDIO_MIME_TYPES[mime_type],
            "audio",
            "audio",
            config.MAX_AUDIO_UPLOAD_BYTES,
        )

    allowed = ", ".join(
        sorted({*config.ALLOWED_IMAGE_MIME_TYPES.keys(), *config.ALLOWED_AUDIO_MIME_TYPES.keys()})
    )
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=f"Unsupported MIME type '{mime_type}'. Allowed: {allowed}.",
    )


@router.get("", response_model=List[MediaItem], dependencies=[Depends(require_admin)])
def list_media() -> List[MediaItem]:
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM media ORDER BY created_at DESC, id DESC").fetchall()
    return [_row_to_media(r) for r in rows]


@router.post(
    "/upload",
    response_model=MediaUploadResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def upload_media(
    file: UploadFile = File(...),
    caption: str = Form(default=""),
) -> MediaUploadResponse:
    """Validate and upload an image or audio file via StorageService."""
    mime_type, ext, category, media_kind, max_bytes = _resolve_media_policy(
        file.content_type, file.filename
    )

    data = await file.read()
    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty.")
    if len(data) > max_bytes:
        max_mb = max_bytes // (1024 * 1024)
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {max_mb} MB.",
        )

    storage = get_storage_service()
    stored = storage.save(
        data=data,
        original_filename=file.filename or media_kind,
        extension=ext,
        category=category,
    )

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    clean_caption = caption.strip()
    audio_meta_resp: AudioMeta | None = None

    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO media (url, filename, mime_type, size, caption, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (stored.url, stored.filename, mime_type, stored.size, clean_caption, now),
        )

        if media_kind == "audio":
            parsed = extract_audio_metadata(data, file.filename or stored.filename)
            cover_url: str | None = None
            if parsed.cover is not None:
                cover_stem = Path(file.filename or "track").stem
                stored_cover = storage.save(
                    data=parsed.cover.data,
                    original_filename=f"{cover_stem}-cover",
                    extension=parsed.cover.extension,
                    category="images",
                )
                cover_url = stored_cover.url
                conn.execute(
                    """
                    INSERT INTO media (url, filename, mime_type, size, caption, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        stored_cover.url,
                        stored_cover.filename,
                        parsed.cover.mime_type,
                        stored_cover.size,
                        f"Cover for {parsed.title or cover_stem}",
                        now,
                    ),
                )
            audio_meta_resp = AudioMeta(
                title=parsed.title,
                artist=parsed.artist,
                duration=parsed.duration,
                cover_url=cover_url,
            )

        conn.commit()
        row = conn.execute("SELECT * FROM media WHERE id = ?", (cursor.lastrowid,)).fetchone()

    item = _row_to_media(row)
    snippet = (
        _format_archival_markdown(item.url, item.caption, item.filename)
        if media_kind == "image"
        else None
    )
    return MediaUploadResponse(
        **item.model_dump(),
        media_kind=media_kind,
        markdown_snippet=snippet,
        audio_meta=audio_meta_resp,
    )


@router.delete(
    "/{media_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_media(media_id: int) -> None:
    """Delete a media record and its underlying stored file."""
    with get_db() as conn:
        row = conn.execute("SELECT id, url FROM media WHERE id = ?", (media_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"Media id={media_id} not found.")
        conn.execute("DELETE FROM media WHERE id = ?", (media_id,))
        conn.commit()

    get_storage_service().delete(row["url"])
