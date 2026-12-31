"""Idempotent seed data: 3 technical articles with archival figures + default About page."""

from __future__ import annotations

import json

from .database import get_db
from .services.markdown_meta import estimate_reading_time

SEED_POSTS = [
    {
        "slug": "neural-network-first-winter-perceptron-xor",
        "type": "article",
        "title": "神经网络的第一次寒冬：感知机与 XOR 问题的数学绝壁",
        "summary": "重读 1969 年明斯基与佩珀特《感知机》：单层线性模型的几何极限，如何触发人工智能史上长达十余年的第一次大退潮。",
        "category": "AI_HISTORY",
        "tags": ["AI 寒冬", "感知机", "XOR"],
        "status": "published",
        "hex_code": "0x1B",
        "created_at": "2026-12-31T08:00:00Z",
        "content_md": """## 01. 黄金时代的感知机热潮

1957 年，弗兰克·罗森布拉特（Frank Rosenblatt）在康奈尔航空实验室提出了感知机（Perceptron）模型，随后更制造出专用硬件 Mark I。在当时的媒体报道中，这台能识别简单字母图形的机器被誉为“电子大脑的雏形”，连接主义一度迎来了最初的黄金年代。

## 02. 感知机与 XOR 问题的致命破绽

1969 年，马文·明斯基（Marvin Minsky）与西摩·佩珀特（Seymour Papert）出版了经典著作《感知机》（Perceptrons），从数学上严格论证了单层感知机无法解决非线性可分问题，尤其是逻辑异或（XOR）问题。

![FIG 01 // 视频讲义截图：单层感知机的数学局限与 XOR 线性不可分问题（源自《深度学习的寒冬》） | SCREEN_CAPTURE // FIG 01 · SOURCE: VIDEO](/static/figures/xor-perceptron-slide.png)

---

如图 01 所示，在二维输入空间中，XOR 问题的四个样本点 `(0,0)`、`(0,1)`、`(1,0)`、`(1,1)` 分属于两类。由于线性判定边界在几何上只能是一条直线，无论如何调整权重参数，都无法在平面上划出一条线将同色点完整分隔。

```python title=XOR_PERCEPTRON.PY
def perceptron_step(x1: float, x2: float, w1: float, w2: float, b: float) -> int:
    return 1 if (w1 * x1 + w2 * x2 + b) > 0 else 0
```

## 03. 隐藏层与反向传播的破局

从几何上看，解决 XOR 的钥匙并不是画更曲折的线，而是**通过隐藏层对输入空间做非线性折叠**。当两个隐藏神经元分别学习 `OR` 与 `NAND` 边界后，原本在对角线上交错的四个点会被映射到新的二维特征空间，瞬间变得线性可分。

```python title=MLP_XOR_SOLUTION.PY
import math

def sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-z))

def xor_mlp(x1: float, x2: float) -> float:
    h1 = sigmoid(20.0 * x1 + 20.0 * x2 - 10.0)
    h2 = sigmoid(-20.0 * x1 - 20.0 * x2 + 30.0)
    return sigmoid(20.0 * h1 + 20.0 * h2 - 30.0)
```
""",
    },
    {
        "slug": "exploring-early-japanese-web-bbs-ascii-art",
        "type": "article",
        "title": "探秘早期日本 Web BBS 与 ASCII 字符画美学",
        "summary": "低带宽限制、Shift_JIS 排版与早期公告板系统如何孕育出历久弥新的数字亚文化。",
        "category": "CULTURE",
        "tags": ["字符画", "早期网络", "文化"],
        "status": "published",
        "hex_code": "0x1A",
        "created_at": "2026-12-25T10:00:00Z",
        "content_md": """In the late 1990s and early 2000s, Japanese web bulletin board systems (BBS) like 2channel thrived under severe bandwidth constraints. Users transformed typographic glyphs into rich visual mediums where every character carries both phonetic meaning and structural density.

![FIG 1.1 // Monochromatic Shift_JIS ASCII character rendering on a vintage CRT display (Dithered blue, c. 1999) | ARCHIVAL_PLATE // FIG 1.1 · SOURCE: CRT_CAPTURE](/static/figures/crt-ascii-bbs.png)

## 01. ORIGINS: TEXT AS MEDIUM

> “ASCII art was not a compromise; it was a subcultural manifesto of low-bandwidth resourcefulness.” — From Web Archive Log, 2001

```rust title=ASCII_DITHER.RS
fn render_ascii_cell(val: u8) -> char {
    let glyphs = [' ', '.', ':', '-', '=', '+', '*', '#', '%', '@'];
    let idx = (val as usize * (glyphs.len() - 1)) / 255;
    glyphs[idx] as char
}
```

---

## 02. MODERN NEO-BRUTALIST LEGACY

Today's indie web revival borrows directly from Risograph zines and BBS terminals: sharp `0px` corners, restrained two-ink palettes on warm uncoated stock, exposed metadata headers, and zero decorative gradients.
""",
    },
    {
        "slug": "building-lofi-dithering-engine-rust-wasm",
        "type": "article",
        "title": "使用 Rust 与 WebAssembly 构建低保真抖动引擎",
        "summary": "以 60fps 实现有序 Bayer 矩阵与 1-bit 单色管线，为孔版印刷风格网页图形提供锐利质感。",
        "category": "TECH",
        "tags": ["技术", "图形学", "WASM"],
        "status": "published",
        "hex_code": "0x1D",
        "created_at": "2026-12-12T12:00:00Z",
        "content_md": """Modern displays offer 10-bit HDR color pipelines, yet nothing carries tactile graphic authority quite like a 1-bit ordered bitmap.

![FIG 01 // Comparison of continuous luminance ramp against 2x2, 4x4, and 8x8 Bayer ordered dithering matrices in 1-bit cobalt ink | LAB_OUTPUT // FIG 01 · ENGINE: BAYER_WASM](/static/figures/bayer-dither-matrix.png)

## 01. WHY ORDERED DITHERING

Ordered Bayer dithering evaluates every pixel `(x, y)` completely independently, making it trivially SIMD-friendly and flicker-free under discrete step animations.

```rust title=BAYER_4X4.RS
const BAYER_4X4: [[u8; 4]; 4] = [
    [ 0,  8,  2, 10],
    [12,  4, 14,  6],
    [ 3, 11,  1,  9],
    [15,  7, 13,  5],
];
```

---

## 02. CALIBRATING INK DENSITY

By mapping luminance thresholds directly to cobalt (`#0B4F9C`) and warm paper (`#F5F4EF`), corner textures integrate cleanly without ever introducing gradients or drop shadows.
""",
    },
]

SEED_ABOUT = {
    "slug": "about",
    "type": "about",
    "title": "ABOUT THIS ARCHIVE",
    "summary": "Built around the principle of Expressive Shell, Restrained Reading — combining two-ink Risograph print discipline with Vue 3 + FastAPI.",
    "category": "COLOPHON",
    "tags": ["COLOPHON", "RISO"],
    "status": "published",
    "hex_code": "0x00",
    "created_at": "2026-01-01T00:00:00Z",
    "content_md": """## 01. READING PHILOSOPHY

The homepage hero is an indie zine cover: bitmapped 1-bit Bayer halftone corners, cobalt-blue portrait ASCII art generated directly from `ascii-heroine.jpeg`, and oversized crimson display typography colliding across the grid.

The moment you click into an article, all visual noise steps aside. Body copy stays inside a disciplined `700px` measure with generous paper margins, sticky monospace section tracking, slash-bar dividers, titled `[ CODE_LOG ]` boxes, and cobalt-framed **Archival Figure Boxes** with warm paper matting padding.

---

## 02. ARCHITECTURE STACK

- **FRONTEND**: Vue 3 + TypeScript + Vite + Markdown-It
- **BACKEND**: FastAPI + SQLite + Single-Author HttpOnly Cookie Auth
- **STORAGE**: Abstracted `StorageService` (local `/uploads` ready for Cloudflare R2 / OSS)
- **DESIGN RULES**: `0px` radius strict, no shadows, no gradients, Riso 3-ink palette (`#F5F4EF` / `#0B4F9C` / `#D62839`)
""",
}


SEED_LINKS = [
    {
        "name": "Stencil.wiki — Risograph Color Reference",
        "url": "https://www.stencil.wiki/",
        "description": "Independent Risograph ink charts, spot color profiles, and print studio directory.",
        "category": "ARCHIVE",
        "sort_order": 1,
        "created_at": "2026-01-01T00:00:00Z",
    },
    {
        "name": "MDN Web Docs",
        "url": "https://developer.mozilla.org/",
        "description": "Canonical reference for Web Audio API, CSS Grid, and standards-compliant HTML.",
        "category": "TOOL",
        "sort_order": 2,
        "created_at": "2026-01-01T00:00:00Z",
    },
    {
        "name": "FastAPI Documentation",
        "url": "https://fastapi.tiangolo.com/",
        "description": "Lightweight Python API framework powering this single-author archive.",
        "category": "TOOL",
        "sort_order": 3,
        "created_at": "2026-01-01T00:00:00Z",
    },
]


def seed_database() -> None:
    """Seed initial articles, default about page, and starter links (idempotent)."""
    with get_db() as conn:
        article_count = conn.execute(
            "SELECT COUNT(*) FROM posts WHERE type = 'article'"
        ).fetchone()[0]
        if article_count == 0:
            for item in SEED_POSTS:
                reading_time = estimate_reading_time(item["content_md"])
                conn.execute(
                    """
                    INSERT OR IGNORE INTO posts (
                        slug, type, title, summary, content_md, tags,
                        status, reading_time, category, hex_code, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item["slug"],
                        item["type"],
                        item["title"],
                        item["summary"],
                        item["content_md"].strip(),
                        json.dumps(item["tags"], ensure_ascii=False),
                        item["status"],
                        reading_time,
                        item["category"],
                        item["hex_code"],
                        item["created_at"],
                        item["created_at"],
                    ),
                )

        about_exists = conn.execute(
            "SELECT 1 FROM posts WHERE type = 'about' LIMIT 1"
        ).fetchone()
        if not about_exists:
            reading_time = estimate_reading_time(SEED_ABOUT["content_md"])
            conn.execute(
                """
                INSERT OR IGNORE INTO posts (
                    slug, type, title, summary, content_md, tags,
                    status, reading_time, category, hex_code, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    SEED_ABOUT["slug"],
                    SEED_ABOUT["type"],
                    SEED_ABOUT["title"],
                    SEED_ABOUT["summary"],
                    SEED_ABOUT["content_md"].strip(),
                    json.dumps(SEED_ABOUT["tags"], ensure_ascii=False),
                    SEED_ABOUT["status"],
                    reading_time,
                    SEED_ABOUT["category"],
                    SEED_ABOUT["hex_code"],
                    SEED_ABOUT["created_at"],
                    SEED_ABOUT["created_at"],
                ),
            )

        links_count = conn.execute("SELECT COUNT(*) FROM links").fetchone()[0]
        if links_count == 0:
            for item in SEED_LINKS:
                conn.execute(
                    """
                    INSERT INTO links (name, url, description, category, sort_order, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item["name"],
                        item["url"],
                        item["description"],
                        item["category"],
                        item["sort_order"],
                        item["created_at"],
                    ),
                )
        conn.commit()
