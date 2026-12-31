"""Site metadata, Hero ASCII portrait endpoint, health check, and RSS 2.0 feed."""

from __future__ import annotations

from html import escape

from fastapi import APIRouter, HTTPException, Response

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
from ..schemas import HeroAsciiResponse, SiteMetaResponse

router = APIRouter(prefix="/api", tags=["site"])


@router.get("/health")
def health_check() -> dict:
    return {"status": "ONLINE", "service": "otaku-archive-api", "version": "2.0"}


@router.get("/site/meta", response_model=SiteMetaResponse)
def get_site_meta() -> SiteMetaResponse:
    with get_db() as conn:
        art_count = conn.execute(
            "SELECT COUNT(*) FROM posts WHERE type = 'article' AND status = 'published'"
        ).fetchone()[0]

    return SiteMetaResponse(
        brand=SITE_TITLE,
        hero_title=HERO_TITLE,
        hero_subtitle=HERO_SUBTITLE,
        hero_description=HERO_DESCRIPTION,
        hero_est=HERO_EST,
        hero_tag=HERO_TAG,
        article_count=int(art_count),
        status="ONLINE",
    )


@router.get("/site/hero-ascii", response_model=HeroAsciiResponse)
def get_hero_ascii() -> HeroAsciiResponse:
    """Serve the portrait ASCII art generated from ascii-heroine.jpeg."""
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


@router.get("/rss.xml")
def get_rss_feed() -> Response:
    """Standards-compliant RSS 2.0 feed of published archive articles."""
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT slug, title, summary, category, created_at
            FROM posts
            WHERE type = 'article' AND status = 'published'
            ORDER BY created_at DESC, id DESC
            """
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
      <description>{escape(r['summary'])}</description>
      <pubDate>{escape(r['created_at'])}</pubDate>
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
