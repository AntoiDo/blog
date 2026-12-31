"""Audio metadata extraction (duration, title, artist, embedded cover art) using mutagen."""

from __future__ import annotations

import base64
import io
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from mutagen import File as MutagenFile
from mutagen.flac import Picture
from mutagen.id3 import APIC, ID3
from mutagen.mp4 import MP4Cover

MIME_TO_EXT = {
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}


@dataclass(frozen=True)
class ExtractedCover:
    data: bytes
    mime_type: str
    extension: str


@dataclass(frozen=True)
class ExtractedAudioMeta:
    title: Optional[str] = None
    artist: Optional[str] = None
    duration: int = 0
    cover: Optional[ExtractedCover] = None


def _clean_text(value: object) -> Optional[str]:
    if value is None:
        return None
    if isinstance(value, list):
        if not value:
            return None
        value = value[0]
    text = str(value).strip()
    return text or None


def _guess_image_mime(data: bytes, raw_mime: str | None = None) -> tuple[str, str]:
    mime = (raw_mime or "").lower().strip()
    if mime == "image/jpg":
        mime = "image/jpeg"
    if mime in MIME_TO_EXT:
        return mime, MIME_TO_EXT[mime]
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png", ".png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg", ".jpg"
    if data.startswith(b"RIFF") and b"WEBP" in data[:12]:
        return "image/webp", ".webp"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif", ".gif"
    return "image/jpeg", ".jpg"


def _extract_cover(audio_obj) -> Optional[ExtractedCover]:
    tags = getattr(audio_obj, "tags", None)
    if not tags:
        return None

    # 1. ID3 (MP3 / some WAV): APIC frames
    if hasattr(tags, "values"):
        for frame in tags.values():
            if isinstance(frame, APIC) and getattr(frame, "data", None):
                mime, ext = _guess_image_mime(frame.data, getattr(frame, "mime", None))
                return ExtractedCover(data=bytes(frame.data), mime_type=mime, extension=ext)

    # 2. MP4 / M4A: covr atom
    if "covr" in tags and tags["covr"]:
        covr = tags["covr"][0]
        raw_bytes = bytes(covr)
        if raw_bytes:
            fmt = getattr(covr, "imageformat", None)
            raw_mime = "image/png" if fmt == MP4Cover.FORMAT_PNG else "image/jpeg"
            mime, ext = _guess_image_mime(raw_bytes, raw_mime)
            return ExtractedCover(data=raw_bytes, mime_type=mime, extension=ext)

    # 3. OGG Vorbis / Opus: metadata_block_picture (base64 FLAC Picture)
    if "metadata_block_picture" in tags and tags["metadata_block_picture"]:
        try:
            encoded = tags["metadata_block_picture"][0]
            pic = Picture(base64.b64decode(encoded))
            if pic.data:
                mime, ext = _guess_image_mime(pic.data, pic.mime)
                return ExtractedCover(data=bytes(pic.data), mime_type=mime, extension=ext)
        except Exception:
            pass

    return None


def extract_audio_metadata(data: bytes, filename: str = "") -> ExtractedAudioMeta:
    """Safely parse duration, title, artist, and embedded cover art from audio bytes."""
    if not data:
        return ExtractedAudioMeta()

    audio_obj = None
    try:
        bio = io.BytesIO(data)
        bio.name = Path(filename or "audio.mp3").name
        audio_obj = MutagenFile(bio, easy=False)
    except Exception:
        audio_obj = None

    duration = 0
    tags = None

    if audio_obj is not None:
        info = getattr(audio_obj, "info", None)
        if info is not None and getattr(info, "length", None):
            try:
                duration = max(0, int(round(float(info.length))))
            except (TypeError, ValueError):
                duration = 0
        tags = getattr(audio_obj, "tags", None)

    # Fallback: parse raw ID3 header directly if container header was incomplete
    if tags is None and data.startswith(b"ID3"):
        try:
            tags = ID3(io.BytesIO(data))
        except Exception:
            tags = None

    if tags is None and audio_obj is None:
        return ExtractedAudioMeta()

    title: Optional[str] = None
    artist: Optional[str] = None

    if tags is not None:
        # ID3 frames (MP3 / ID3-tagged WAV)
        if "TIT2" in tags:
            title = _clean_text(getattr(tags["TIT2"], "text", tags["TIT2"]))
        if "TPE1" in tags:
            artist = _clean_text(getattr(tags["TPE1"], "text", tags["TPE1"]))

        # MP4 / M4A atoms
        if title is None and "\xa9nam" in tags:
            title = _clean_text(tags["\xa9nam"])
        if artist is None and "\xa9ART" in tags:
            artist = _clean_text(tags["\xa9ART"])

        # Vorbis / OGG comments
        if title is None and "title" in tags:
            title = _clean_text(tags["title"])
        if artist is None and "artist" in tags:
            artist = _clean_text(tags["artist"])

    cover = _extract_cover(audio_obj) if audio_obj is not None and getattr(audio_obj, "tags", None) else None
    if cover is None and tags is not None:
        class _TagHolder:
            pass
        holder = _TagHolder()
        holder.tags = tags
        cover = _extract_cover(holder)

    return ExtractedAudioMeta(
        title=title,
        artist=artist,
        duration=duration,
        cover=cover,
    )
