"""Pydantic request and response models."""

from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field


class ArticleSummary(BaseModel):
    id: int
    slug: str
    title: str
    subtitle: str
    category: str
    tags: List[str]
    reading_time_min: int
    hex_code: str
    published_at: str
    is_featured: bool = False
    views: int = 0


class ArticleNavLink(BaseModel):
    slug: str
    title: str
    published_at: str


class ArticleDetail(ArticleSummary):
    content_md: str
    prev_article: Optional[ArticleNavLink] = None
    next_article: Optional[ArticleNavLink] = None


class ArticleListResponse(BaseModel):
    items: List[ArticleSummary]
    page: int
    page_size: int
    total: int
    total_pages: int
    all_tags: List[str]
    all_categories: List[str]


class ArticleCreate(BaseModel):
    slug: Optional[str] = None
    title: str = Field(..., min_length=2, max_length=180)
    subtitle: str = Field(default="", max_length=320)
    category: str = Field(default="TECH", max_length=40)
    tags: List[str] = Field(default_factory=list)
    reading_time_min: int = Field(default=6, ge=1, le=120)
    hex_code: str = Field(default="0x2B", max_length=12)
    published_at: Optional[str] = None
    content_md: str = Field(..., min_length=10)
    is_featured: bool = False


class ArticleUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=180)
    subtitle: Optional[str] = Field(default=None, max_length=320)
    category: Optional[str] = Field(default=None, max_length=40)
    tags: Optional[List[str]] = None
    reading_time_min: Optional[int] = Field(default=None, ge=1, le=120)
    hex_code: Optional[str] = Field(default=None, max_length=12)
    published_at: Optional[str] = None
    content_md: Optional[str] = Field(default=None, min_length=10)
    is_featured: Optional[bool] = None


class HeroAsciiResponse(BaseModel):
    ascii_art: str
    cols: int
    rows: int
    source_file: str
    output_file: str


class SiteMetaResponse(BaseModel):
    brand: str
    hero_title: str
    hero_subtitle: str
    hero_description: str
    hero_est: str
    hero_tag: str
    visitors: int
    article_count: int
    status: str


class TrackItem(BaseModel):
    no: str
    artist: str
    title: str
    source: str
    bpm: int
    duration: str


class PlaylistItem(BaseModel):
    id: int
    code: str
    title: str
    date: str
    duration: str
    tags: List[str]
    curator_note: str
    tracks: List[TrackItem]


class ProjectItem(BaseModel):
    id: int
    code: str
    name: str
    status: str
    year: str
    stack: List[str]
    summary: str
    highlights: List[str]
    repo_url: str
