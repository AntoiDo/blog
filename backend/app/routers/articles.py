"""Articles CRUD, search, tag/category filtering, and pagination."""

from __future__ import annotations

import json
import math
import re
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status

from ..database import get_db
from ..models import (
    ArticleCreate,
    ArticleDetail,
    ArticleListResponse,
    ArticleNavLink,
    ArticleSummary,
    ArticleUpdate,
)

router = APIRouter(prefix="/api/articles", tags=["articles"])


def _row_to_summary(row) -> ArticleSummary:
    return ArticleSummary(
        id=row["id"],
        slug=row["slug"],
        title=row["title"],
        subtitle=row["subtitle"],
        category=row["category"],
        tags=json.loads(row["tags_json"] or "[]"),
        reading_time_min=row["reading_time_min"],
        hex_code=row["hex_code"],
        published_at=row["published_at"],
        is_featured=bool(row["is_featured"]),
        views=row["views"],
    )


def _slugify(text: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", "-", text.strip().lower()).strip("-")
    if not cleaned:
        cleaned = f"entry-{int(datetime.now().timestamp())}"
    return cleaned[:80]


@router.get("", response_model=ArticleListResponse)
def list_articles(
    page: int = Query(1, ge=1),
    page_size: int = Query(6, ge=1, le=50),
    tag: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
) -> ArticleListResponse:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM articles ORDER BY published_at DESC, id DESC"
        ).fetchall()

    all_summaries = [_row_to_summary(r) for r in rows]

    # Collect unique tags & categories across the whole archive
    tag_set = sorted({t.upper() for item in all_summaries for t in item.tags})
    cat_set = sorted({item.category.upper() for item in all_summaries})

    filtered = all_summaries
    if tag:
        tag_up = tag.strip().upper()
        filtered = [a for a in filtered if any(t.upper() == tag_up for t in a.tags)]
    if category:
        cat_up = category.strip().upper()
        filtered = [a for a in filtered if a.category.upper() == cat_up]
    if q:
        q_low = q.strip().lower()
        filtered = [
            a
            for a in filtered
            if q_low in a.title.lower()
            or q_low in a.subtitle.lower()
            or any(q_low in t.lower() for t in a.tags)
            or q_low in a.category.lower()
        ]

    total = len(filtered)
    total_pages = max(1, math.ceil(total / page_size))
    safe_page = min(page, total_pages)
    start = (safe_page - 1) * page_size
    page_items = filtered[start : start + page_size]

    return ArticleListResponse(
        items=page_items,
        page=safe_page,
        page_size=page_size,
        total=total,
        total_pages=total_pages,
        all_tags=tag_set,
        all_categories=cat_set,
    )


@router.get("/{slug}", response_model=ArticleDetail)
def get_article(slug: str) -> ArticleDetail:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM articles ORDER BY published_at DESC, id DESC"
        ).fetchall()

        target_idx = None
        for idx, row in enumerate(rows):
            if row["slug"] == slug:
                target_idx = idx
                break

        if target_idx is None:
            raise HTTPException(status_code=404, detail=f"Article '{slug}' not found.")

        row = rows[target_idx]
        conn.execute("UPDATE articles SET views = views + 1 WHERE id = ?", (row["id"],))
        conn.commit()

        prev_nav = None
        next_nav = None
        if target_idx > 0:
            p = rows[target_idx - 1]
            prev_nav = ArticleNavLink(
                slug=p["slug"], title=p["title"], published_at=p["published_at"]
            )
        if target_idx + 1 < len(rows):
            n = rows[target_idx + 1]
            next_nav = ArticleNavLink(
                slug=n["slug"], title=n["title"], published_at=n["published_at"]
            )

        summary = _row_to_summary(row)
        return ArticleDetail(
            **summary.model_dump(exclude={"views"}),
            views=summary.views + 1,
            content_md=row["content_md"],
            prev_article=prev_nav,
            next_article=next_nav,
        )


@router.post("", response_model=ArticleDetail, status_code=status.HTTP_201_CREATED)
def create_article(payload: ArticleCreate) -> ArticleDetail:
    slug = payload.slug.strip() if payload.slug else _slugify(payload.title)
    pub_date = payload.published_at or datetime.now().strftime("%Y.%m.%d")
    normalized_tags = [t.strip().upper().replace(" ", "_") for t in payload.tags if t.strip()]

    with get_db() as conn:
        existing = conn.execute("SELECT id FROM articles WHERE slug = ?", (slug,)).fetchone()
        if existing:
            raise HTTPException(status_code=409, detail=f"Slug '{slug}' already exists.")

        cursor = conn.execute(
            """
            INSERT INTO articles (
                slug, title, subtitle, category, tags_json,
                reading_time_min, hex_code, published_at, content_md, is_featured
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                slug,
                payload.title.strip(),
                payload.subtitle.strip(),
                payload.category.strip().upper(),
                json.dumps(normalized_tags, ensure_ascii=False),
                payload.reading_time_min,
                payload.hex_code.strip(),
                pub_date,
                payload.content_md.strip(),
                1 if payload.is_featured else 0,
            ),
        )
        conn.commit()
        new_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM articles WHERE id = ?", (new_id,)).fetchone()

    summary = _row_to_summary(row)
    return ArticleDetail(**summary.model_dump(), content_md=row["content_md"])


@router.put("/{slug}", response_model=ArticleDetail)
def update_article(slug: str, payload: ArticleUpdate) -> ArticleDetail:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM articles WHERE slug = ?", (slug,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"Article '{slug}' not found.")

        updates = {}
        if payload.title is not None:
            updates["title"] = payload.title.strip()
        if payload.subtitle is not None:
            updates["subtitle"] = payload.subtitle.strip()
        if payload.category is not None:
            updates["category"] = payload.category.strip().upper()
        if payload.tags is not None:
            tags = [t.strip().upper().replace(" ", "_") for t in payload.tags if t.strip()]
            updates["tags_json"] = json.dumps(tags, ensure_ascii=False)
        if payload.reading_time_min is not None:
            updates["reading_time_min"] = payload.reading_time_min
        if payload.hex_code is not None:
            updates["hex_code"] = payload.hex_code.strip()
        if payload.published_at is not None:
            updates["published_at"] = payload.published_at.strip()
        if payload.content_md is not None:
            updates["content_md"] = payload.content_md.strip()
        if payload.is_featured is not None:
            updates["is_featured"] = 1 if payload.is_featured else 0

        if updates:
            set_clause = ", ".join(f"{k} = ?" for k in updates)
            conn.execute(
                f"UPDATE articles SET {set_clause}, updated_at = datetime('now') WHERE slug = ?",
                (*updates.values(), slug),
            )
            conn.commit()

        updated = conn.execute("SELECT * FROM articles WHERE slug = ?", (slug,)).fetchone()

    summary = _row_to_summary(updated)
    return ArticleDetail(**summary.model_dump(), content_md=updated["content_md"])


@router.delete("/{slug}", status_code=status.HTTP_204_NO_CONTENT)
def delete_article(slug: str) -> None:
    with get_db() as conn:
        cur = conn.execute("DELETE FROM articles WHERE slug = ?", (slug,))
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail=f"Article '{slug}' not found.")
