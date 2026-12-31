"""Markdown Frontmatter parsing, slug generation, and reading-time estimation."""

from __future__ import annotations

import math
import re
from datetime import datetime, timezone
from typing import Any

import yaml

FRONTMATTER_RE = re.compile(r"\A---\s*\r?\n(.*?)\r?\n---\s*(?:\r?\n|\Z)", re.DOTALL)
CJK_CHAR_RE = re.compile(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]")
LATIN_WORD_RE = re.compile(r"[A-Za-z0-9_]+")
CODE_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)


def slugify(text: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", "-", text.strip().lower()).strip("-")
    if not cleaned:
        cleaned = f"post-{int(datetime.now(timezone.utc).timestamp())}"
    return cleaned[:80]


def normalize_tags(raw_tags: Any) -> list[str]:
    if not raw_tags:
        return []
    if isinstance(raw_tags, str):
        items = [part.strip() for part in raw_tags.split(",")]
    elif isinstance(raw_tags, (list, tuple)):
        items = [str(part).strip() for part in raw_tags]
    else:
        return []
    seen: list[str] = []
    for tag in items:
        norm = tag.upper().replace(" ", "_")
        if norm and norm not in seen:
            seen.append(norm)
    return seen


def estimate_reading_time(content_md: str) -> int:
    """Estimate reading time in minutes (~300 CJK chars/min, ~200 Latin words/min)."""
    without_code = CODE_FENCE_RE.sub(" ", content_md or "")
    cjk_count = len(CJK_CHAR_RE.findall(without_code))
    latin_count = len(LATIN_WORD_RE.findall(without_code))
    code_blocks = CODE_FENCE_RE.findall(content_md or "")
    code_words = sum(len(LATIN_WORD_RE.findall(block)) for block in code_blocks)

    minutes = (cjk_count / 300.0) + (latin_count / 200.0) + (code_words / 250.0)
    return max(1, int(math.ceil(minutes)))


def parse_markdown_document(raw_md: str, fallback_title: str = "") -> dict[str, Any]:
    """Parse optional YAML Frontmatter from a Markdown string or uploaded .md file."""
    text = raw_md.lstrip("\ufeff")
    meta: dict[str, Any] = {}
    body = text

    match = FRONTMATTER_RE.match(text)
    if match:
        yaml_block = match.group(1)
        body = text[match.end() :].lstrip("\r\n")
        try:
            loaded = yaml.safe_load(yaml_block)
            if isinstance(loaded, dict):
                meta = loaded
        except yaml.YAMLError:
            meta = {}

    title = str(meta.get("title") or "").strip()
    if not title:
        # Fallback to first H1 heading in Markdown body
        h1_match = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
        if h1_match:
            title = h1_match.group(1).strip()
            body = re.sub(r"^#\s+.+\r?\n?", "", body, count=1, flags=re.MULTILINE).lstrip("\r\n")
        else:
            title = fallback_title.strip() or "Untitled Entry"

    summary = str(meta.get("summary") or meta.get("subtitle") or meta.get("description") or "").strip()
    slug = str(meta.get("slug") or "").strip() or None
    tags = normalize_tags(meta.get("tags"))
    category = str(meta.get("category") or "TECH").strip().upper() or "TECH"
    hex_code = str(meta.get("hex_code") or "0x1A").strip() or "0x1A"

    raw_status = str(meta.get("status") or "published").strip().lower()
    status_val = "draft" if raw_status == "draft" else "published"

    raw_type = str(meta.get("type") or "article").strip().lower()
    type_val = "about" if raw_type == "about" else "article"

    return {
        "title": title,
        "slug": slug,
        "summary": summary,
        "tags": tags,
        "category": category,
        "hex_code": hex_code,
        "status": status_val,
        "type": type_val,
        "content_md": body.strip(),
    }
