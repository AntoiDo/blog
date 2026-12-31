"""Site metadata, Hero ASCII portrait endpoint, playlists, projects, and RSS 2.0 feed."""

from __future__ import annotations

import json
from html import escape
from typing import List

from fastapi import APIRouter, HTTPException, Query, Response

from ..config import (
    ASCII_ART_PATH,
    HERO_DESCRIPTION,
    HERO_EST,
    HERO_SUBTITLE,
    HERO_TAG,
    HERO_TITLE,
    SITE_TITLE,
)
from ..database import get_db
from ..models import HeroAsciiResponse, PlaylistItem, ProjectItem, SiteMetaResponse

router = APIRouter(prefix="/api", tags=["site"])


@router.get("/health")
def health_check() -> dict:
    return {"status": "ONLINE", "service": "otaku-archive-api", "version": "1.0"}


@router.get("/site/meta", response_model=SiteMetaResponse)
def get_site_meta(increment: bool = Query(False)) -> SiteMetaResponse:
    with get_db() as conn:
        if increment:
            conn.execute("UPDATE site_stats SET value = value + 1 WHERE key = 'visitors'")
            conn.commit()

        visitors_row = conn.execute(
            "SELECT value FROM site_stats WHERE key = 'visitors'"
        ).fetchone()
        art_count = conn.execute("SELECT COUNT(*) FROM articles").fetchone()[0]

    visitors = int(visitors_row["value"]) if visitors_row else 48296
    return SiteMetaResponse(
        brand=SITE_TITLE,
        hero_title=HERO_TITLE,
        hero_subtitle=HERO_SUBTITLE,
        hero_description=HERO_DESCRIPTION,
        hero_est=HERO_EST,
        hero_tag=HERO_TAG,
        visitors=visitors,
        article_count=int(art_count),
        status="ONLINE",
    )


@router.get("/site/hero-ascii", response_model=HeroAsciiResponse)
def get_hero_ascii() -> HeroAsciiResponse:
    """Serve the portrait ASCII art generated in Step 1 from ascii-heroine.jpeg."""
    if not ASCII_ART_PATH.exists():
        raise HTTPException(
            status_code=503,
            detail="ASCII portrait file not found. Run scripts/portrait_to_ascii.py first.",
        )

    raw_text = ASCII_ART_PATH.read_text(encoding="utf-8").rstrip("\r\n")
    lines = raw_text.splitlines()
    cols = max((len(ln) for ln in lines), default=0)
    rows = len(lines)

    return HeroAsciiResponse(
        ascii_art=raw_text,
        cols=cols,
        rows=rows,
        source_file="ascii-heroine.jpeg",
        output_file="scripts/output/ascii-heroine.txt",
    )


@router.get("/playlists", response_model=List[PlaylistItem])
def list_playlists() -> List[PlaylistItem]:
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM playlists ORDER BY date DESC, id DESC").fetchall()

    return [
        PlaylistItem(
            id=r["id"],
            code=r["code"],
            title=r["title"],
            date=r["date"],
            duration=r["duration"],
            tags=json.loads(r["tags_json"] or "[]"),
            curator_note=r["curator_note"],
            tracks=json.loads(r["tracks_json"] or "[]"),
        )
        for r in rows
    ]


@router.get("/projects", response_model=List[ProjectItem])
def list_projects() -> List[ProjectItem]:
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM projects ORDER BY id ASC").fetchall()

    return [
        ProjectItem(
            id=r["id"],
            code=r["code"],
            name=r["name"],
            status=r["status"],
            year=r["year"],
            stack=json.loads(r["stack_json"] or "[]"),
            summary=r["summary"],
            highlights=json.loads(r["highlights_json"] or "[]"),
            repo_url=r["repo_url"],
        )
        for r in rows
    ]


@router.get("/rss.xml")
def get_rss_feed() -> Response:
    """Standards-compliant RSS 2.0 feed of published archive articles."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT slug, title, subtitle, category, published_at FROM articles ORDER BY published_at DESC, id DESC"
        ).fetchall()

    items_xml = []
    for r in rows:
        link = f"http://localhost:5173/articles/{escape(r['slug'])}"
        items_xml.append(
            f"""    <item>
      <title>{escape(r['title'])}</title>
      <link>{link}</link>
      <guid>{link}</guid>
      <category>{escape(r['category'])}</category>
      <description>{escape(r['subtitle'])}</description>
      <pubDate>{escape(r['published_at'])}</pubDate>
    </item>"""
        )

    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>{escape(SITE_TITLE)}</title>
    <link>http://localhost:5173/</link>
    <description>{escape(HERO_DESCRIPTION.replace(chr(10), ' '))}</description>
    <language>zh-cn</language>
{chr(10).join(items_xml)}
  </channel>
</rss>
"""
    return Response(content=xml, media_type="application/rss+xml; charset=utf-8")
