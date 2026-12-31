"""Posts (articles & about page) public read and admin CRUD endpoints."""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status

from ..auth import is_authenticated, require_admin
from ..database import get_db
from ..schemas import (
    PostCreate,
    PostDetail,
    PostListResponse,
    PostNavLink,
    PostSummary,
    PostUpdate,
)
from ..services.markdown_meta import (
    estimate_reading_time,
    normalize_tags,
    parse_markdown_document,
    slugify,
)

router = APIRouter(prefix="/api", tags=["posts"])


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _row_to_summary(row) -> PostSummary:
    return PostSummary(
        id=row["id"],
        slug=row["slug"],
        type=row["type"],
        title=row["title"],
        summary=row["summary"],
        tags=json.loads(row["tags"] or "[]"),
        status=row["status"],
        reading_time=row["reading_time"],
        category=row["category"],
        hex_code=row["hex_code"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


def _row_to_detail(
    row,
    prev_post: Optional[PostNavLink] = None,
    next_post: Optional[PostNavLink] = None,
) -> PostDetail:
    summary = _row_to_summary(row)
    return PostDetail(
        **summary.model_dump(),
        content_md=row["content_md"],
        prev_post=prev_post,
        next_post=next_post,
    )


@router.get("/posts", response_model=PostListResponse)
def list_posts(
    request: Request,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    tag: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    include_drafts: bool = Query(False),
) -> PostListResponse:
    """List article metadata & summaries (never returns content_md)."""
    allow_drafts = include_drafts and is_authenticated(request)

    with get_db() as conn:
        if allow_drafts:
            rows = conn.execute(
                """
                SELECT id, slug, type, title, summary, tags, status, reading_time,
                       category, hex_code, created_at, updated_at
                FROM posts
                WHERE type = 'article'
                ORDER BY created_at DESC, id DESC
                """
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT id, slug, type, title, summary, tags, status, reading_time,
                       category, hex_code, created_at, updated_at
                FROM posts
                WHERE type = 'article' AND status = 'published'
                ORDER BY created_at DESC, id DESC
                """
            ).fetchall()

    all_items = [_row_to_summary(r) for r in rows]
    all_tags = sorted({t.upper() for item in all_items for t in item.tags})
    all_categories = sorted({item.category.upper() for item in all_items if item.category})

    filtered = all_items
    if tag:
        tag_up = tag.strip().upper()
        filtered = [p for p in filtered if any(t.upper() == tag_up for t in p.tags)]
    if category:
        cat_up = category.strip().upper()
        filtered = [p for p in filtered if p.category.upper() == cat_up]
    if q:
        q_low = q.strip().lower()
        filtered = [
            p
            for p in filtered
            if q_low in p.title.lower()
            or q_low in p.summary.lower()
            or q_low in p.category.lower()
            or any(q_low in t.lower() for t in p.tags)
        ]

    total = len(filtered)
    total_pages = max(1, math.ceil(total / page_size))
    safe_page = min(page, total_pages)
    start = (safe_page - 1) * page_size
    page_items = filtered[start : start + page_size]

    return PostListResponse(
        items=page_items,
        page=safe_page,
        page_size=page_size,
        total=total,
        total_pages=total_pages,
        all_tags=all_tags,
        all_categories=all_categories,
    )


@router.get("/posts/{slug}", response_model=PostDetail)
def get_post_by_slug(slug: str, request: Request) -> PostDetail:
    """Fetch full article Markdown by slug (published only unless authenticated)."""
    authed = is_authenticated(request)
    with get_db() as conn:
        if authed:
            rows = conn.execute(
                "SELECT * FROM posts WHERE type = 'article' ORDER BY created_at DESC, id DESC"
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT * FROM posts
                WHERE type = 'article' AND status = 'published'
                ORDER BY created_at DESC, id DESC
                """
            ).fetchall()

    target_idx = next((idx for idx, r in enumerate(rows) if r["slug"] == slug), None)
    if target_idx is None:
        raise HTTPException(status_code=404, detail=f"Post '{slug}' not found.")

    row = rows[target_idx]
    prev_nav = None
    next_nav = None
    if target_idx > 0:
        p = rows[target_idx - 1]
        prev_nav = PostNavLink(slug=p["slug"], title=p["title"], created_at=p["created_at"])
    if target_idx + 1 < len(rows):
        n = rows[target_idx + 1]
        next_nav = PostNavLink(slug=n["slug"], title=n["title"], created_at=n["created_at"])

    return _row_to_detail(row, prev_post=prev_nav, next_post=next_nav)


@router.get("/about", response_model=PostDetail)
def get_about() -> PostDetail:
    """Return the About page Markdown content stored in posts(type='about')."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM posts WHERE type = 'about' ORDER BY id ASC LIMIT 1"
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="About page not found.")
    return _row_to_detail(row)


@router.put("/about", response_model=PostDetail, dependencies=[Depends(require_admin)])
def update_about(payload: PostUpdate) -> PostDetail:
    """Convenience admin endpoint to update the About page."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT id FROM posts WHERE type = 'about' ORDER BY id ASC LIMIT 1"
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="About page not found.")
    return update_post(row["id"], payload)


async def _extract_create_payload(request: Request) -> PostCreate:
    content_type = (request.headers.get("content-type") or "").lower()

    if "multipart/form-data" in content_type:
        form = await request.form()
        upload = form.get("file")
        raw_md = ""
        fallback_title = ""

        if upload is not None and hasattr(upload, "read"):
            filename = getattr(upload, "filename", "") or ""
            if filename and not filename.lower().endswith((".md", ".markdown", ".txt")):
                raise HTTPException(
                    status_code=400, detail="Only .md / .markdown / .txt files are supported."
                )
            data = await upload.read()
            try:
                raw_md = data.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise HTTPException(status_code=400, detail="Uploaded file must be UTF-8 encoded.") from exc
            fallback_title = Path(filename).stem.replace("-", " ").replace("_", " ").strip()
        elif form.get("content_md"):
            raw_md = str(form.get("content_md"))
        else:
            raise HTTPException(status_code=400, detail="Provide a .md 'file' or 'content_md' field.")

        parsed = parse_markdown_document(raw_md, fallback_title=fallback_title)

        # Allow explicit form fields to override Frontmatter values
        title = str(form.get("title") or "").strip() or parsed["title"]
        slug = str(form.get("slug") or "").strip() or parsed["slug"]
        summary = str(form.get("summary") or "").strip() or parsed["summary"]
        category = str(form.get("category") or "").strip().upper() or parsed["category"]
        hex_code = str(form.get("hex_code") or "").strip() or parsed["hex_code"]
        raw_status = str(form.get("status") or "").strip().lower() or parsed["status"]
        raw_type = str(form.get("type") or "").strip().lower() or parsed["type"]

        raw_tags = form.get("tags")
        tags = normalize_tags(str(raw_tags)) if raw_tags is not None and str(raw_tags).strip() else parsed["tags"]

        if not parsed["content_md"]:
            raise HTTPException(status_code=400, detail="Markdown body cannot be empty.")

        return PostCreate(
            slug=slug,
            type="about" if raw_type == "about" else "article",
            title=title,
            summary=summary,
            content_md=parsed["content_md"],
            tags=tags,
            status="draft" if raw_status == "draft" else "published",
            category=category,
            hex_code=hex_code,
        )

    try:
        body = await request.json()
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Invalid JSON request body.") from exc

    # If JSON content_md includes Frontmatter, strip and merge missing metadata gently
    if isinstance(body, dict) and isinstance(body.get("content_md"), str):
        parsed = parse_markdown_document(body["content_md"], fallback_title=str(body.get("title") or ""))
        body = {
            **body,
            "title": (body.get("title") or parsed["title"]),
            "summary": body.get("summary") if body.get("summary") is not None else parsed["summary"],
            "tags": body.get("tags") if body.get("tags") is not None else parsed["tags"],
            "content_md": parsed["content_md"] or body["content_md"],
        }

    return PostCreate.model_validate(body)


@router.post(
    "/posts",
    response_model=PostDetail,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def create_post(request: Request) -> PostDetail:
    """Create a post from JSON or uploaded .md file (with Frontmatter parsing)."""
    payload = await _extract_create_payload(request)

    if payload.type == "about":
        slug = "about"
    else:
        slug = slugify(payload.slug) if payload.slug else slugify(payload.title)

    tags = normalize_tags(payload.tags)
    reading_time = estimate_reading_time(payload.content_md)
    now = _now_iso()

    with get_db() as conn:
        existing = conn.execute("SELECT id FROM posts WHERE slug = ?", (slug,)).fetchone()
        if existing:
            raise HTTPException(status_code=409, detail=f"Slug '{slug}' already exists.")

        cursor = conn.execute(
            """
            INSERT INTO posts (
                slug, type, title, summary, content_md, tags,
                status, reading_time, category, hex_code, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                slug,
                payload.type,
                payload.title.strip(),
                payload.summary.strip(),
                payload.content_md.strip(),
                json.dumps(tags, ensure_ascii=False),
                payload.status,
                reading_time,
                payload.category.strip().upper() or "TECH",
                payload.hex_code.strip() or "0x1A",
                now,
                now,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM posts WHERE id = ?", (cursor.lastrowid,)).fetchone()

    return _row_to_detail(row)


@router.put("/posts/{post_id}", response_model=PostDetail, dependencies=[Depends(require_admin)])
def update_post(post_id: int, payload: PostUpdate) -> PostDetail:
    """Update an article or the about page by numeric id."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"Post id={post_id} not found.")

        updates: dict[str, object] = {}
        if payload.slug is not None and row["type"] != "about":
            new_slug = slugify(payload.slug)
            conflict = conn.execute(
                "SELECT id FROM posts WHERE slug = ? AND id != ?", (new_slug, post_id)
            ).fetchone()
            if conflict:
                raise HTTPException(status_code=409, detail=f"Slug '{new_slug}' already exists.")
            updates["slug"] = new_slug
        if payload.title is not None:
            updates["title"] = payload.title.strip()
        if payload.summary is not None:
            updates["summary"] = payload.summary.strip()
        if payload.content_md is not None:
            cleaned_md = payload.content_md.strip()
            updates["content_md"] = cleaned_md
            updates["reading_time"] = estimate_reading_time(cleaned_md)
        if payload.tags is not None:
            updates["tags"] = json.dumps(normalize_tags(payload.tags), ensure_ascii=False)
        if payload.status is not None:
            updates["status"] = payload.status
        if payload.category is not None:
            updates["category"] = payload.category.strip().upper() or "TECH"
        if payload.hex_code is not None:
            updates["hex_code"] = payload.hex_code.strip() or "0x1A"

        if updates:
            updates["updated_at"] = _now_iso()
            set_clause = ", ".join(f"{col} = ?" for col in updates)
            conn.execute(
                f"UPDATE posts SET {set_clause} WHERE id = ?",
                (*updates.values(), post_id),
            )
            conn.commit()

        updated = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()

    return _row_to_detail(updated)


@router.delete(
    "/posts/{post_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_post(post_id: int) -> None:
    """Delete an article by numeric id (refuses deleting the about page)."""
    with get_db() as conn:
        row = conn.execute("SELECT id, type FROM posts WHERE id = ?", (post_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"Post id={post_id} not found.")
        if row["type"] == "about":
            raise HTTPException(status_code=400, detail="Cannot delete the about page.")
        conn.execute("DELETE FROM posts WHERE id = ?", (post_id,))
        conn.commit()
