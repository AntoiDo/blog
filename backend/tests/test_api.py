"""Pytest suite for Step 2: core DB, auth, posts CRUD, .md upload, about, and image upload."""

from __future__ import annotations

import io
import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import config
from backend.app.main import app


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Run every test against an isolated temporary SQLite DB and uploads directory."""
    test_db = tmp_path / "test_blog.db"
    test_uploads = tmp_path / "uploads"
    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(config, "UPLOADS_DIR", test_uploads)
    monkeypatch.setattr(config, "UPLOAD_IMAGES_DIR", test_uploads / "images")
    monkeypatch.setattr(config, "UPLOAD_AUDIO_DIR", test_uploads / "audio")
    monkeypatch.setattr(config, "ADMIN_PASSWORD_HASH", "")
    monkeypatch.setattr(config, "ADMIN_PASSWORD", "test-secret-pass")

    with TestClient(app) as c:
        yield c


def test_schema_has_exactly_four_core_tables(client: TestClient):
    with sqlite3.connect(config.DB_PATH) as conn:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
        }
    assert tables == {"posts", "media", "tracks", "links"}


def test_public_endpoints_and_seed_data(client: TestClient):
    assert client.get("/api/health").json()["status"] == "ONLINE"

    meta = client.get("/api/site/meta").json()
    assert meta["article_count"] == 3
    assert "visitors" not in meta

    # GET /api/posts must return metadata only (no content_md)
    res = client.get("/api/posts")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 3
    assert len(data["items"]) == 3
    assert "content_md" not in data["items"][0]
    assert "views" not in data["items"][0]

    # Tag filtering
    tagged = client.get("/api/posts?tag=XOR").json()
    assert tagged["total"] == 1
    assert tagged["items"][0]["slug"] == "neural-network-first-winter-perceptron-xor"

    # Single post detail includes content_md and archival figure reference
    detail = client.get("/api/posts/neural-network-first-winter-perceptron-xor").json()
    assert "content_md" in detail
    assert "/static/figures/xor-perceptron-slide.png" in detail["content_md"]

    # About page
    about = client.get("/api/about").json()
    assert about["type"] == "about"
    assert about["slug"] == "about"
    assert "READING PHILOSOPHY" in about["content_md"]

    # RSS feed
    rss = client.get("/api/rss.xml")
    assert rss.status_code == 200
    assert "<rss version=\"2.0\">" in rss.text


def test_auth_flow_and_write_protection(client: TestClient):
    # Initially unauthenticated
    assert client.get("/api/auth/me").json() == {"authenticated": False}

    # Protected endpoints reject unauthenticated requests
    assert client.post("/api/posts", json={"title": "Blocked", "content_md": "nope"}).status_code == 401
    assert client.post("/api/media/upload").status_code == 401

    # Wrong password -> 401
    bad = client.post("/api/auth/login", json={"password": "wrong"})
    assert bad.status_code == 401

    # Correct password -> sets HttpOnly cookie
    ok = client.post("/api/auth/login", json={"password": "test-secret-pass"})
    assert ok.status_code == 200
    assert ok.json() == {"authenticated": True}
    assert "httponly" in ok.headers.get("set-cookie", "").lower()

    assert client.get("/api/auth/me").json() == {"authenticated": True}

    # Logout clears cookie
    out = client.post("/api/auth/logout")
    assert out.status_code == 200
    assert client.get("/api/auth/me").json() == {"authenticated": False}


def test_admin_posts_crud_and_md_upload(client: TestClient):
    assert client.post("/api/auth/login", json={"password": "test-secret-pass"}).status_code == 200

    # 1. Create via JSON (draft)
    created = client.post(
        "/api/posts",
        json={
            "title": "Riso Print Notes",
            "summary": "Ink layering test",
            "tags": ["riso", "print"],
            "status": "draft",
            "content_md": "## Test\n\n" + ("Risograph ink density notes. " * 60),
        },
    )
    assert created.status_code == 201
    post = created.json()
    assert post["slug"] == "riso-print-notes"
    assert post["reading_time"] >= 2
    assert post["status"] == "draft"

    # Draft is hidden from public list, visible to admin with include_drafts=true
    assert client.get("/api/posts").json()["total"] == 3
    assert client.get("/api/posts?include_drafts=true").json()["total"] == 4

    # 2. Update to published
    updated = client.put(
        f"/api/posts/{post['id']}",
        json={"status": "published", "title": "Riso Print Notes v2"},
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Riso Print Notes v2"
    assert client.get("/api/posts").json()["total"] == 4

    # 3. Create via uploaded .md file with YAML Frontmatter
    md_bytes = (
        "---\n"
        "title: Uploaded Markdown Essay\n"
        "summary: Parsed directly from frontmatter\n"
        "tags: [markdown, archive]\n"
        "category: NOTE\n"
        "---\n\n"
        "## Section 1\n\nHello from uploaded markdown.\n"
    ).encode("utf-8")

    md_res = client.post(
        "/api/posts",
        files={"file": ("essay.md", io.BytesIO(md_bytes), "text/markdown")},
    )
    assert md_res.status_code == 201
    md_post = md_res.json()
    assert md_post["title"] == "Uploaded Markdown Essay"
    assert md_post["tags"] == ["MARKDOWN", "ARCHIVE"]
    assert md_post["category"] == "NOTE"

    # 4. Update About page
    about_id = client.get("/api/about").json()["id"]
    about_upd = client.put(
        f"/api/posts/{about_id}",
        json={"content_md": "## Updated About\n\nFresh colophon text."},
    )
    assert about_upd.status_code == 200
    assert "Fresh colophon text." in client.get("/api/about").json()["content_md"]

    # Deleting About page is forbidden
    assert client.delete(f"/api/posts/{about_id}").status_code == 400

    # 5. Delete created articles
    assert client.delete(f"/api/posts/{post['id']}").status_code == 204
    assert client.delete(f"/api/posts/{md_post['id']}").status_code == 204
    assert client.get("/api/posts").json()["total"] == 3


def test_admin_image_upload(client: TestClient):
    assert client.post("/api/auth/login", json={"password": "test-secret-pass"}).status_code == 200

    # Reject non-image MIME
    bad = client.post(
        "/api/media/upload",
        files={"file": ("evil.txt", io.BytesIO(b"hello"), "text/plain")},
    )
    assert bad.status_code == 400

    # Minimal 1x1 PNG bytes
    png_bytes = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00"
        b"\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    ok = client.post(
        "/api/media/upload",
        files={"file": ("xor-demo.png", io.BytesIO(png_bytes), "image/png")},
        data={"caption": "XOR 线性不可分示意"},
    )
    assert ok.status_code == 201
    payload = ok.json()
    assert payload["url"].startswith("/uploads/images/")
    assert payload["mime_type"] == "image/png"
    assert payload["size"] == len(png_bytes)
    assert "SCREEN_CAPTURE // UPLOAD" in payload["markdown_snippet"]
    assert payload["url"] in payload["markdown_snippet"]

    # Listed in GET /api/media
    media_list = client.get("/api/media").json()
    assert len(media_list) == 1
    assert media_list[0]["url"] == payload["url"]
    assert payload["media_kind"] == "image"

    # Delete media cleans up DB + disk file
    stored_path = config.UPLOADS_DIR / payload["url"].removeprefix("/uploads/")
    assert stored_path.is_file()
    assert client.delete(f"/api/media/{payload['id']}").status_code == 204
    assert not stored_path.exists()
    assert client.get("/api/media").json() == []


def test_audio_upload_and_tracks_crud(client: TestClient):
    # Public tracks read works, write requires auth
    assert client.get("/api/tracks").status_code == 200
    assert (
        client.post(
            "/api/tracks",
            json={"title": "Blocked", "audio_url": "/uploads/audio/x.mp3"},
        ).status_code
        == 401
    )

    assert client.post("/api/auth/login", json={"password": "test-secret-pass"}).status_code == 200

    # Upload an audio file (minimal WAV header bytes)
    wav_bytes = b"RIFF\x24\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00\x44\xac\x00\x00\x88\x58\x01\x00\x02\x00\x10\x00data\x00\x00\x00\x00"
    up = client.post(
        "/api/media/upload",
        files={"file": ("city-pop-demo.wav", io.BytesIO(wav_bytes), "audio/wav")},
        data={"caption": "Late Night Demo"},
    )
    assert up.status_code == 201
    up_data = up.json()
    assert up_data["media_kind"] == "audio"
    assert up_data["url"].startswith("/uploads/audio/")
    assert up_data["markdown_snippet"] is None

    # Create two tracks with explicit sort_order
    t2 = client.post(
        "/api/tracks",
        json={
            "title": "Plastic Love (Tape Rip)",
            "artist": "Mariya Takeuchi",
            "audio_url": up_data["url"],
            "duration": 295,
            "sort_order": 2,
        },
    )
    assert t2.status_code == 201
    t1 = client.post(
        "/api/tracks",
        json={
            "title": "Night of Summer Side",
            "artist": "Masanori Ikeda",
            "audio_url": up_data["url"],
            "duration": 244,
            "sort_order": 1,
        },
    )
    assert t1.status_code == 201

    ordered = client.get("/api/tracks").json()
    assert [t["title"] for t in ordered] == [
        "Night of Summer Side",
        "Plastic Love (Tape Rip)",
    ]

    # Update sort_order & delete
    upd = client.put(f"/api/tracks/{t2.json()['id']}", json={"sort_order": 0})
    assert upd.status_code == 200
    reordered = client.get("/api/tracks").json()
    assert reordered[0]["title"] == "Plastic Love (Tape Rip)"

    assert client.delete(f"/api/tracks/{t1.json()['id']}").status_code == 204
    assert len(client.get("/api/tracks").json()) == 1


def test_audio_metadata_extraction_with_id3_cover(client: TestClient):
    from mutagen.id3 import APIC, ID3, TIT2, TPE1

    assert client.post("/api/auth/login", json={"password": "test-secret-pass"}).status_code == 200

    # Build a minimal valid ID3v2.3 tag with title, artist, and 1x1 PNG cover
    png_bytes = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00"
        b"\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    tag_buf = io.BytesIO()
    tags = ID3()
    tags.add(TIT2(encoding=3, text="Midnight City Pop"))
    tags.add(TPE1(encoding=3, text="Riso Band"))
    tags.add(APIC(encoding=3, mime="image/png", type=3, desc="Cover", data=png_bytes))
    tags.save(tag_buf, v2_version=3)
    # Append a tiny dummy MP3 frame header
    mp3_bytes = tag_buf.getvalue() + b"\xff\xfb\x90\x00" + (b"\x00" * 413)

    up = client.post(
        "/api/media/upload",
        files={"file": ("midnight.mp3", io.BytesIO(mp3_bytes), "audio/mpeg")},
    )
    assert up.status_code == 201
    meta = up.json()["audio_meta"]
    assert meta is not None
    assert meta["title"] == "Midnight City Pop"
    assert meta["artist"] == "Riso Band"
    assert meta["cover_url"].startswith("/uploads/images/")
    assert isinstance(meta["duration"], int)

    # Persist track with extracted cover_url
    tr = client.post(
        "/api/tracks",
        json={
            "title": meta["title"],
            "artist": meta["artist"],
            "audio_url": up.json()["url"],
            "cover_url": meta["cover_url"],
            "duration": meta["duration"],
        },
    )
    assert tr.status_code == 201
    assert tr.json()["cover_url"] == meta["cover_url"]


def test_links_grouped_read_and_crud(client: TestClient):
    # Seeded links available publicly & grouped by category
    res = client.get("/api/links")
    assert res.status_code == 200
    data = res.json()
    assert len(data["items"]) == 3
    categories = [g["category"] for g in data["groups"]]
    assert "ARCHIVE" in categories and "TOOL" in categories

    # Write requires auth
    assert (
        client.post(
            "/api/links",
            json={"name": "Blocked", "url": "https://example.com"},
        ).status_code
        == 401
    )

    assert client.post("/api/auth/login", json={"password": "test-secret-pass"}).status_code == 200

    # Create friend link
    created = client.post(
        "/api/links",
        json={
            "name": "Akihabara Zine Lab",
            "url": "https://example.org",
            "description": "Friend's indie web notebook",
            "category": "friend",
            "sort_order": 0,
        },
    )
    assert created.status_code == 201
    link = created.json()
    assert link["category"] == "FRIEND"

    # Filter by category
    friends = client.get("/api/links?category=FRIEND").json()
    assert len(friends["items"]) == 1
    assert friends["groups"][0]["category"] == "FRIEND"

    # Update & delete
    upd = client.put(
        f"/api/links/{link['id']}",
        json={"description": "Updated description", "sort_order": 10},
    )
    assert upd.status_code == 200
    assert upd.json()["description"] == "Updated description"

    assert client.delete(f"/api/links/{link['id']}").status_code == 204
    assert len(client.get("/api/links").json()["items"]) == 3
