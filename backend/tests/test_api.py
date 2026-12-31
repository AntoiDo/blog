"""Automated API tests for OTAKU ARCHIVE // FastAPI backend."""

from fastapi.testclient import TestClient
from backend.app.main import app


def test_health_and_site_meta():
    with TestClient(app) as client:
        res = client.get("/api/health")
        assert res.status_code == 200
        assert res.json()["status"] == "ONLINE"

        meta = client.get("/api/site/meta")
        assert meta.status_code == 200
        data = meta.json()
        assert data["brand"] == "OTAKU ARCHIVE // LOG_v1.0"
        assert data["article_count"] >= 6
        assert data["visitors"] >= 48296


def test_hero_ascii_serves_step1_output():
    with TestClient(app) as client:
        res = client.get("/api/site/hero-ascii")
        assert res.status_code == 200
        payload = res.json()
        assert payload["source_file"] == "ascii-heroine.jpeg"
        assert payload["cols"] >= 100
        assert payload["rows"] >= 40
        assert len(payload["ascii_art"]) > 3000


def test_articles_list_detail_and_crud():
    with TestClient(app) as client:
        lst = client.get("/api/articles?page=1&page_size=6")
        assert lst.status_code == 200
        body = lst.json()
        assert len(body["items"]) == 6
        assert body["total"] >= 8
        assert body["total_pages"] >= 2

        # Filter by tag
        filtered = client.get("/api/articles?tag=XOR")
        assert filtered.status_code == 200
        assert any(a["slug"] == "neural-network-first-winter-perceptron-xor" for a in filtered.json()["items"])

        # Detail
        detail = client.get("/api/articles/neural-network-first-winter-perceptron-xor")
        assert detail.status_code == 200
        art = detail.json()
        assert "SCREEN_CAPTURE // FIG 01" in art["content_md"]
        assert "XOR_PERCEPTRON.PY" in art["content_md"]

        # Create + Delete roundtrip
        created = client.post(
            "/api/articles",
            json={
                "slug": "pytest-temp-entry",
                "title": "Pytest Verification Entry",
                "subtitle": "Temporary test note",
                "category": "TECH",
                "tags": ["TEST", "API"],
                "reading_time_min": 3,
                "hex_code": "0xFF",
                "content_md": "## 01. TEST\n\nTemporary content body for API verification.",
            },
        )
        assert created.status_code == 201
        assert created.json()["slug"] == "pytest-temp-entry"

        deleted = client.delete("/api/articles/pytest-temp-entry")
        assert deleted.status_code == 204


def test_playlists_projects_and_rss():
    with TestClient(app) as client:
        assert len(client.get("/api/playlists").json()) >= 3
        assert len(client.get("/api/projects").json()) >= 3

        rss = client.get("/api/rss.xml")
        assert rss.status_code == 200
        assert "application/rss+xml" in rss.headers["content-type"]
        assert "<rss version=\"2.0\">" in rss.text
