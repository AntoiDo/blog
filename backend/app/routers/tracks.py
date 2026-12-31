"""Music player playlist (tracks) public read and admin management endpoints."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status

from ..auth import require_admin
from ..database import get_db
from ..schemas import TrackCreate, TrackItem, TrackUpdate

router = APIRouter(prefix="/api/tracks", tags=["tracks"])


def _row_to_track(row) -> TrackItem:
    return TrackItem(
        id=row["id"],
        title=row["title"],
        artist=row["artist"],
        audio_url=row["audio_url"],
        cover_url=row["cover_url"] or "",
        duration=row["duration"],
        sort_order=row["sort_order"],
        created_at=row["created_at"],
    )


@router.get("", response_model=List[TrackItem])
def list_tracks() -> List[TrackItem]:
    """Return ordered tracks for the persistent global music player."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM tracks ORDER BY sort_order ASC, id ASC"
        ).fetchall()
    return [_row_to_track(r) for r in rows]


@router.post(
    "",
    response_model=TrackItem,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_track(payload: TrackCreate) -> TrackItem:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO tracks (title, artist, audio_url, cover_url, duration, sort_order, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.title.strip(),
                payload.artist.strip(),
                payload.audio_url.strip(),
                payload.cover_url.strip(),
                payload.duration,
                payload.sort_order,
                now,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM tracks WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return _row_to_track(row)


@router.put("/{track_id}", response_model=TrackItem, dependencies=[Depends(require_admin)])
def update_track(track_id: int, payload: TrackUpdate) -> TrackItem:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM tracks WHERE id = ?", (track_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"Track id={track_id} not found.")

        updates: dict[str, object] = {}
        if payload.title is not None:
            updates["title"] = payload.title.strip()
        if payload.artist is not None:
            updates["artist"] = payload.artist.strip()
        if payload.audio_url is not None:
            updates["audio_url"] = payload.audio_url.strip()
        if payload.cover_url is not None:
            updates["cover_url"] = payload.cover_url.strip()
        if payload.duration is not None:
            updates["duration"] = payload.duration
        if payload.sort_order is not None:
            updates["sort_order"] = payload.sort_order

        if updates:
            set_clause = ", ".join(f"{col} = ?" for col in updates)
            conn.execute(
                f"UPDATE tracks SET {set_clause} WHERE id = ?",
                (*updates.values(), track_id),
            )
            conn.commit()

        updated = conn.execute("SELECT * FROM tracks WHERE id = ?", (track_id,)).fetchone()
    return _row_to_track(updated)


@router.delete(
    "/{track_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_track(track_id: int) -> None:
    with get_db() as conn:
        cur = conn.execute("DELETE FROM tracks WHERE id = ?", (track_id,))
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail=f"Track id={track_id} not found.")
