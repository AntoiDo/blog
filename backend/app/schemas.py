"""Pydantic request and response schemas aligned with the 4 core tables."""

from __future__ import annotations

from typing import List, Literal, Optional
from pydantic import BaseModel, Field

PostType = Literal["article", "about"]
PostStatus = Literal["draft", "published"]


# --- Auth ---
class LoginRequest(BaseModel):
    password: str = Field(..., min_length=1, max_length=256)


class AuthStatusResponse(BaseModel):
    authenticated: bool


# --- Posts (articles & about) ---
class PostSummary(BaseModel):
    id: int
    slug: str
    type: PostType
    title: str
    summary: str
    tags: List[str]
    status: PostStatus
    reading_time: int
    category: str
    hex_code: str
    created_at: str
    updated_at: str


class PostNavLink(BaseModel):
    slug: str
    title: str
    created_at: str


class PostDetail(PostSummary):
    content_md: str
    prev_post: Optional[PostNavLink] = None
    next_post: Optional[PostNavLink] = None


class PostListResponse(BaseModel):
    items: List[PostSummary]
    page: int
    page_size: int
    total: int
    total_pages: int
    all_tags: List[str]
    all_categories: List[str]


class PostCreate(BaseModel):
    slug: Optional[str] = None
    type: PostType = "article"
    title: str = Field(..., min_length=1, max_length=200)
    summary: str = Field(default="", max_length=400)
    content_md: str = Field(..., min_length=1)
    tags: List[str] = Field(default_factory=list)
    status: PostStatus = "published"
    category: str = Field(default="TECH", max_length=40)
    hex_code: str = Field(default="0x1A", max_length=12)


class PostUpdate(BaseModel):
    slug: Optional[str] = Field(default=None, min_length=1, max_length=120)
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    summary: Optional[str] = Field(default=None, max_length=400)
    content_md: Optional[str] = Field(default=None, min_length=1)
    tags: Optional[List[str]] = None
    status: Optional[PostStatus] = None
    category: Optional[str] = Field(default=None, max_length=40)
    hex_code: Optional[str] = Field(default=None, max_length=12)


# --- Media ---
class MediaItem(BaseModel):
    id: int
    url: str
    filename: str
    mime_type: str
    size: int
    caption: str
    created_at: str


class AudioMeta(BaseModel):
    title: Optional[str] = None
    artist: Optional[str] = None
    duration: int = 0
    cover_url: Optional[str] = None


class MediaUploadResponse(MediaItem):
    media_kind: Literal["image", "audio"]
    markdown_snippet: Optional[str] = None
    audio_meta: Optional[AudioMeta] = None


# --- Tracks (music player playlist) ---
class TrackItem(BaseModel):
    id: int
    title: str
    artist: str
    audio_url: str
    cover_url: str = ""
    duration: int
    sort_order: int
    created_at: str


class TrackCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    artist: str = Field(default="", max_length=160)
    audio_url: str = Field(..., min_length=1, max_length=500)
    cover_url: str = Field(default="", max_length=500)
    duration: int = Field(default=0, ge=0, le=86400)
    sort_order: int = Field(default=0)


class TrackUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    artist: Optional[str] = Field(default=None, max_length=160)
    audio_url: Optional[str] = Field(default=None, min_length=1, max_length=500)
    cover_url: Optional[str] = Field(default=None, max_length=500)
    duration: Optional[int] = Field(default=None, ge=0, le=86400)
    sort_order: Optional[int] = None


# --- Links (friends & external archive links) ---
class LinkItem(BaseModel):
    id: int
    name: str
    url: str
    description: str
    category: str
    sort_order: int
    created_at: str


class LinkGroup(BaseModel):
    category: str
    items: List[LinkItem]


class LinksResponse(BaseModel):
    items: List[LinkItem]
    groups: List[LinkGroup]


class LinkCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=160)
    url: str = Field(..., min_length=1, max_length=500)
    description: str = Field(default="", max_length=400)
    category: str = Field(default="FRIEND", max_length=40)
    sort_order: int = Field(default=0)


class LinkUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=160)
    url: Optional[str] = Field(default=None, min_length=1, max_length=500)
    description: Optional[str] = Field(default=None, max_length=400)
    category: Optional[str] = Field(default=None, max_length=40)
    sort_order: Optional[int] = None


# --- Site ---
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
    article_count: int
    status: str
