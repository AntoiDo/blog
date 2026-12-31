"""Initial seed data for OTAKU ARCHIVE // LOG_v1.0."""

from __future__ import annotations

import json
from .database import get_db


SEED_ARTICLES = [
    {
        "slug": "exploring-early-japanese-web-bbs-ascii-art",
        "title": "Exploring the Aesthetics of Early Japanese Web BBS & ASCII Art",
        "subtitle": "How low-bandwidth constraints, Shift_JIS typography, and early bulletin board systems forged an enduring digital subculture.",
        "category": "CULTURE",
        "tags": ["ASCII_ART", "EARLY_WEB", "CULTURE"],
        "reading_time_min": 12,
        "hex_code": "0x1A",
        "published_at": "2026.12.25",
        "is_featured": 1,
        "content_md": """In the late 1990s and early 2000s, Japanese web bulletin board systems (BBS) like 2channel and text-only terminal networks thrived under severe bandwidth constraints. Before high-speed broadband and standardized image compression, users transformed typographic glyphs into rich visual mediums. This was not merely a workaround, but a new visual language forged at the intersection of text and image—where every glyph carries both phonetic meaning and structural density.

![FIG 1.1 // Monochromatic Shift_JIS ASCII character rendering on a vintage CRT display (Dithered blue, c. 1999) | ARCHIVAL_PLATE // FIG 1.1 · SOURCE: CRT_CAPTURE](/static/figures/crt-ascii-bbs.png)

## 01. ORIGINS: TEXT AS MEDIUM

> “ASCII art was not a compromise; it was a subcultural manifesto of low-bandwidth resourcefulness. Each character functioned simultaneously as code, phonetic glyph, and structural shading.” — From Web Archive Log, 2001

Unlike Western 7-bit ASCII art, Japanese creators relied on Shift_JIS encoding. By incorporating kanji, hiragana, katakana, and specialized full-width symbols, artists achieved nuanced shading and intricate line work impossible with standard Latin characters. This expanded glyph set allowed for a dense, texturized visual vocabulary that bridged the digital screen and underground print culture.

```rust title=ASCII_DITHER.RS
fn render_ascii_cell(val: u8) -> char {
    let glyphs = [' ', '.', ':', '-', '=', '+', '*', '#', '%', '@'];
    let idx = (val as usize * (glyphs.len() - 1)) / 255;
    glyphs[idx] as char
}
```

## 02. SHIFT_JIS VS ASCII

Standard 7-bit ASCII exposes only 95 printable glyphs, forcing artists to rely heavily on spatial density and monospace grid alignment. Shift_JIS proportional art (often rendered specifically in MS PGothic at 12pt) broke free from the strict grid: half-width spaces, middots (`・`), and katakana strokes (`ノ`, `ゝ`, `メ`) curved organically around anime portraits and expressive mascots.

---

When porting that sensibility to modern monospace web typography, we borrow the best of both worlds: the disciplined vertical rhythm of a strict `line-height: 1` grid paired with edge-aware contour strokes (`/`, `\\`, `|`, `-`) that keep fine facial linework razor-sharp.

## 03. THE GEOMETRY OF SHADING

Human perception reads high-contrast portraits primarily through two cues:

- **Luminance massing**: broad clusters of `@`, `M`, `W`, `Q` anchoring deep hair shadows and clothing folds.
- **Contour continuity**: thin one-character-wide strokes defining eyelids, chin lines, collars, and smiles.

Naive area-averaging downsamplers destroy thin 1–2px ink lines by blending them with surrounding white skin or paper. Combining a low-percentile dark envelope with Sobel gradient orientation solves this cleanly without inventing artificial noise.

## 04. ARCHIVING EPHEMERAL BBS

Thousands of hand-crafted threads vanished whenever volunteer-run boards went offline or shifted character encodings from Shift_JIS to UTF-8. Preserving these artifacts demands treating plaintext files as primary visual plates—complete with exact font metrics, line-height specs, and archival provenance notes.

## 05. MODERN NEO-BRUTALIST LEGACY

Today’s indie web revival borrows directly from Risograph zines and BBS terminals: sharp `0px` corners, restrained two-ink palettes on warm uncoated stock, exposed metadata headers, and zero decorative gradients. Typography stops pretending to be glass and returns to behaving like ink on paper.

## 06. CONCLUSION

Constraint is not the enemy of craft—it is its sharpest chisel. Whether pressed through a 28.8k modem in 1999 or rendered inside a Vue + FastAPI archival log in 2026, a well-calibrated character matrix still commands attention the instant a page loads.
""",
    },
    {
        "slug": "neural-network-first-winter-perceptron-xor",
        "title": "神经网络的第一次寒冬：感知机与 XOR 问题的数学绝壁",
        "subtitle": "重读 1969 年明斯基与佩珀特《感知机》：单层线性模型的几何极限，如何触发人工智能史上长达十余年的第一次大退潮。",
        "category": "AI_HISTORY",
        "tags": ["AI_WINTER", "PERCEPTRON", "XOR"],
        "reading_time_min": 8,
        "hex_code": "0x1B",
        "published_at": "2026.12.31",
        "is_featured": 1,
        "content_md": """## 01. 黄金时代的感知机热潮

1957 年，弗兰克·罗森布拉特（Frank Rosenblatt）在康奈尔航空实验室提出了感知机（Perceptron）模型，随后更制造出专用硬件 Mark I。在当时的媒体报道中，这台能识别简单字母图形的机器被誉为“电子大脑的雏形”，连接主义一度迎来了最初的黄金年代。

## 02. 感知机与 XOR 问题的致命破绽

1969 年，马文·明斯基（Marvin Minsky）与西摩·佩珀特（Seymour Papert）出版了经典著作《感知机》（Perceptrons），从数学上严格论证了单层感知机无法解决非线性可分问题，尤其是逻辑异或（XOR）问题。这一结论直接击碎了当时学术界对人工智能的过高期望，导致神经网络研究陷入长达十余年的寒冬。在分析这一历史转折时，讲义与视频资料常以直观的二维平面坐标系来展示这一局限：

![FIG 01 // 视频讲义截图：单层感知机的数学局限与 XOR 线性不可分问题（源自《深度学习的寒冬》） | SCREEN_CAPTURE // FIG 01 · SOURCE: VIDEO](/static/figures/xor-perceptron-slide.png)

---

如图 01 所示，在二维输入空间中，XOR 问题的四个样本点 `(0,0)`、`(0,1)`、`(1,0)`、`(1,1)` 分属于两类。类别 0（蓝色点）位于对角线端点，而类别 1（红色点）位于另一条对角线。由于线性判定边界（超平面）在几何上只能是一条直线，无论如何调整权重参数，都无法在平面上划出一条线将同色点完整分隔。由于多层感知机（MLP）与反向传播算法当时尚未成熟，这一数学局限最终触发了深度学习史上的第一次大退潮。

```python title=XOR_PERCEPTRON.PY
# 单层感知机线性方程无法拟合逻辑异或问题
def perceptron_step(x1: float, x2: float, w1: float, w2: float, b: float) -> int:
    return 1 if (w1 * x1 + w2 * x2 + b) > 0 else 0


# 即使遍历任意实数权重 (w1, w2, b)，也无法同时满足：
# f(0,0)=0, f(1,1)=0, f(0,1)=1, f(1,0)=1
```

## 03. 明斯基《感知机》的舆论冲击

> “我们必须诚实地指出：没有理由相信多层感知机能够克服这些局限——探索它们大概率是一场徒劳的研究投资。” — 《Perceptrons》1969 年初版悲观预言节选

事实上，明斯基与佩珀特在书中很清楚多层网络可以表达任意布尔函数，但他们认为缺乏有效的信用分配（Credit Assignment）训练算法。这一谨慎而尖锐的数学批评迅速传导至资助机构，DARPA 等核心资金全面转向符号主义专家系统。

## 04. 隐藏层与反向传播的破局

从几何上看，解决 XOR 的钥匙并不是画更曲折的线，而是**通过隐藏层对输入空间做非线性折叠**。当两个隐藏神经元分别学习 `OR` 与 `NAND` 边界后，原本在对角线上交错的四个点会被映射到新的二维特征空间，瞬间变得线性可分。1986 年 Rumelhart、Hinton 与 Williams 系统推广误差反向传播（Backpropagation），真正补齐了多层训练的拼图。

```python title=MLP_XOR_SOLUTION.PY
import math

def sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-z))

def xor_mlp(x1: float, x2: float) -> float:
    # 隐藏层：h1 ≈ OR(x1, x2), h2 ≈ NAND(x1, x2)
    h1 = sigmoid(20.0 * x1 + 20.0 * x2 - 10.0)
    h2 = sigmoid(-20.0 * x1 - 20.0 * x2 + 30.0)
    # 输出层：AND(h1, h2)
    return sigmoid(20.0 * h1 + 20.0 * h2 - 30.0)
```

## 05. 历史启示：模型表达能力的边界

每一次 AI 周期都伴随着“局部瓶颈被误判为终极天花板”的争论。单层感知机的失败并不是连接主义本身的失败，而是线性假设面对异或结构时的诚实暴露。理解模型的几何归纳偏置，比盲目堆砌算力更为根本。

## 06. 总结：寒冬后的技术复苏

从 1969 年的数学绝壁到 1986 年的反向传播，再到如今的深度神经网络与 Transformer，XOR 这张小小的 2×2 真值表始终提醒着工程师：**当问题在当前表示空间中无法切分时，真正该改变的往往是表示本身。**
""",
    },
    {
        "slug": "all-time-favorite-anisong-dj-sets-akihabara-vinyl",
        "title": "My All-Time Favorite Anisong DJ Sets & Akihabara Vinyl Digging",
        "subtitle": "Crate-digging 12-inch anime OST pressings between Akihabara backstreets and late-night Shimokitazawa listening bars.",
        "category": "MUSIC",
        "tags": ["MUSIC", "PLAYLIST"],
        "reading_time_min": 8,
        "hex_code": "0x1C",
        "published_at": "2026.11.18",
        "is_featured": 0,
        "content_md": """Every time a new streaming algorithm feeds me sanitized lo-fi beats, I walk back to the shelf and pull out a battered 1986 7-inch single with obi strip still intact. Anisong vinyl pressing culture—especially from late Showa to early Heisei—treated television themes like flagship studio productions.

## 01. AKIHABARA BACKSTREET CRATES

Past the neon electronics malls, the quieter side-street shops still stack uncatalogued anime soundtracks alphabetically by studio rather than composer. The best finds rarely sit on the display wall; they hide inside cardboard overflow bins marked `¥500 — UNCHECKED`.

> “A good anisong DJ set does not chase nostalgia; it treats 1988 synth-funk opening themes and 2024 hyperpop endings as members of the same rhythmic lineage.”

## 02. TRANSITION ARCHITECTURE

Mixing anime openings presents a notorious structural quirk: the classic 89-second TV-size cut rushes straight from intro hook to chorus modulation with almost no percussive outro. The trick is pairing drum-machine instrumentals from original soundtrack B-sides as rhythmic bridges.

---

```yaml title=SETLIST_NOTES.YML
bpm_arc: "118 -> 128 -> 142 -> 124 (cooldown)"
key_transition:
  from: "Plastic Love (Extended Club Mix) - 102 BPM"
  bridge: "Bubblegum Crisis OST - Mad Machine (Instrumental Loop)"
  to: "Kimagure Orange Road - Night of Summer Side (12-inch)"
cartridge: "Ortofon Concorde Club MKII"
```

## 03. FIVE ESSENTIAL PRESSINGS

1. **Macross: Do You Remember Love? (1984)** — Mastered with absurd dynamic headroom on the brass hits.
2. **Cowboy Bebop OST 1 (Seatbelts)** — Live room acoustics that sound almost holographic on horn speakers.
3. **Kimagure Orange Road Sound Color 1** — Pure 1987 city-pop basslines disguised as teen romance BGM.
4. **Serial Experiments Lain: Cyberia Mix** — Gritty late-90s breakbeat and ambient techno straight from Shibuya.
5. **Bocchi the Rock! Kessoku Band LP** — Proof that modern anime guitar rock still punches hardest on heavy vinyl.

## 04. LISTENING NOTES

Check the `PLAYLISTS` archive tab for full tracklists, BPM logs, and pressing catalog codes updated each month.
""",
    },
    {
        "slug": "building-lofi-dithering-engine-rust-wasm",
        "title": "Building a Lo-Fi Dithering Engine in Rust and WebAssembly",
        "subtitle": "Implementing ordered Bayer matrices and Atkinson error diffusion at 60fps for crisp 1-bit monochrome web graphics.",
        "category": "TECH",
        "tags": ["TECH", "GRAPHICS"],
        "reading_time_min": 15,
        "hex_code": "0x1D",
        "published_at": "2026.10.05",
        "is_featured": 0,
        "content_md": """Modern displays offer 10-bit HDR color pipelines, yet nothing carries tactile graphic authority quite like a 1-bit ordered bitmap. When building our Riso corner textures and archival print plates, we wanted deterministic, zero-gradient pixel dithering that runs instantaneously on raw framebuffers.

![FIG 01 // Comparison of continuous luminance ramp against 2x2, 4x4, and 8x8 Bayer ordered dithering matrices in 1-bit cobalt ink | LAB_OUTPUT // FIG 01 · ENGINE: BAYER_WASM](/static/figures/bayer-dither-matrix.png)

## 01. WHY ORDERED DITHERING

Unlike Floyd-Steinberg or Atkinson error diffusion—which propagate quantization error to neighboring pixels sequentially—ordered Bayer dithering evaluates every pixel `(x, y)` completely independently. That makes it trivially SIMD-friendly, flicker-free under animation, and mathematically crisp for architectural UI borders.

## 02. THE 4X4 BAYER KERNEL

Each pixel’s normalized luminance `L(x, y) ∈ [0, 1]` is compared against the tiled threshold matrix `M[y & 3][x & 3]`:

```rust title=BAYER_4X4.RS
const BAYER_4X4: [[u8; 4]; 4] = [
    [ 0,  8,  2, 10],
    [12,  4, 14,  6],
    [ 3, 11,  1,  9],
    [15,  7, 13,  5],
];

pub fn dither_rgba_in_place(buf: &mut [u8], width: usize, height: usize) {
    for y in 0..height {
        for x in 0..width {
            let i = (y * width + x) * 4;
            let lum = (77 * buf[i] as u32 + 150 * buf[i + 1] as u32 + 29 * buf[i + 2] as u32) >> 8;
            let threshold = (BAYER_4X4[y & 3][x & 3] as u32) * 16 + 8;
            let ink = lum < threshold;
            // Cobalt #0B4F9C vs Warm Paper #F5F4EF
            let (r, g, b) = if ink { (11, 79, 156) } else { (245, 244, 239) };
            buf[i] = r;
            buf[i + 1] = g;
            buf[i + 2] = b;
            buf[i + 3] = 255;
        }
    }
}
```

---

## 03. ZERO-COPY WASM MEMORY

By exposing a linear `Uint8ClampedArray` view directly over WebAssembly memory, JavaScript avoids copying megabytes of pixel data across the FFI boundary. A 1440×520 hero canvas dithers in under 1.8ms on a laptop CPU.

## 04. PAPER CONTRAST CALIBRATION

On pure `#FFFFFF`, 1-bit `#000000` dots feel harsh and fatiguing. Pairing warm cream paper (`#F5F4EF`) with cobalt ink (`#0B4F9C`) softens luminance contrast just enough that dense halftone corners read like real stencil ink absorbed into uncoated paper fibers.
""",
    },
    {
        "slug": "weekly-playlist-42-late-night-city-pop",
        "title": "Weekly Playlist #42: Late-Night City Pop & Neo-Brutalist Beats",
        "subtitle": "Six tracks recorded at 02:00 AM for coding sessions, warm CRT glow, and rain-slicked expressways.",
        "category": "MUSIC",
        "tags": ["MUSIC", "PLAYLIST"],
        "reading_time_min": 6,
        "hex_code": "0x1E",
        "published_at": "2026.09.20",
        "is_featured": 0,
        "content_md": """Late-night coding sessions need music with steady pulse and zero vocal clutter—or vocals so deeply bathed in 1983 Lexicon reverb that they dissolve into the synthesizer pads.

## 01. TAPE SIDE A — EXPRESSWAY GROOVES

- **01. Toshiki Kadomatsu — Airport Lady (1984)** · Crisp slap bass and DX7 electric piano.
- **02. Miki Matsubara — Stay With Me (12-inch Club Dub)** · Stripped rhythm track for deep focus.
- **03. Anri — Windy Summer** · Warm horn stabs that lift midnight debugging fatigue.

## 02. TAPE SIDE B — TERMINAL BREAKS

- **04. Shinichi Osawa — Our Song (Instrumental)** · Minimal pulse built for reading long diffs.
- **05. Susumu Yokota — Acid Mt. Fuji** · Hypnotic 303 loops floating over ambient rain textures.
- **06. Hiroshi Yoshimura — Green (1986)** · Cooldown track before shutting the terminal down.

---

> “Play Side A while building the feature; play Side B while writing the tests.”
""",
    },
    {
        "slug": "why-i-switched-back-to-minimal-monospace-rss",
        "title": "Why I Switched Back to Minimal Monospace RSS Feeds",
        "subtitle": "Leaving algorithmic timelines behind for chronological XML feeds, plaintext archives, and quiet intentional reading.",
        "category": "TECH",
        "tags": ["TECH", "OPINION"],
        "reading_time_min": 10,
        "hex_code": "0x1F",
        "published_at": "2026.08.12",
        "is_featured": 0,
        "content_md": """Every major social platform eventually converges on the same architecture: infinite scroll, opaque ranking weights, and engagement bait engineered to spike cortisol. Switching back to an RSS reader feels less like nostalgia and more like clearing off a cluttered workbench.

## 01. CHRONOLOGICAL HONESTY

An RSS feed has an end. When you reach the last item from yesterday, the screen goes quiet. You are never trapped in a slot machine pulling for one more dopamine hit.

```xml title=RSS_FEED_SAMPLE.XML
<rss version="2.0">
  <channel>
    <title>OTAKU ARCHIVE // LOG_v1.0</title>
    <description>Indie zine on anime music, software experiments, and digital culture.</description>
    <item>
      <title>Exploring the Aesthetics of Early Japanese Web BBS &amp; ASCII Art</title>
      <pubDate>Fri, 25 Dec 2026 00:00:00 GMT</pubDate>
    </item>
  </channel>
</rss>
```

---

## 02. MONOSPACE AS READING DISCIPLINE

When headlines, publication dates, and source tags align in fixed-width columns, clickbait loses half its power. Every author—from a university professor to a midnight anime vinyl collector—receives the exact same 14px typographic footprint.

## 03. BUILT RIGHT INTO THIS ARCHIVE

This blog serves a live, standards-compliant RSS 2.0 feed directly from FastAPI at `/api/rss.xml`. Subscribe with NetNewsWire, Newsboat, or Miniflux—no tracking pixels, no newsletter popups.
""",
    },
    {
        "slug": "diving-into-risograph-printing-texture-limits",
        "title": "Diving into Risograph Printing: Texture, Limits, and Emulation",
        "subtitle": "How two soy-ink stencil drums, slight registration drift, and strict color limits inspired this blog’s entire design system.",
        "category": "DESIGN",
        "tags": ["DESIGN", "PRINT"],
        "reading_time_min": 14,
        "hex_code": "0x20",
        "published_at": "2026.07.03",
        "is_featured": 0,
        "content_md": """A Risograph duplicator is essentially a high-speed digital screen printer: it burns microscopic perforations into a banana-fiber master stencil, wraps it around a single-color ink drum, and forces soy-based ink onto uncoated paper stock. Printing two colors means feeding the paper through twice—one pass per drum.

![FIG 01 // Two-drum Risograph separation diagram: Cobalt Blue ASCII layer, Crimson Red display type, and composite overprint registration | PRINT_SPEC // FIG 01 · DRUMS: 2-INK](/static/figures/riso-overprint-diagram.png)

## 01. EXPRESSIVE SHELL, RESTRAINED READING

Translating Risograph zines to the web requires knowing where to spend visual drama and where to step back:

- **The Cover (Homepage Hero)**: Bold crimson display typography intentionally colliding with cobalt-blue ASCII art and bitmapped corner halftones.
- **The Inner Pages (Article Detail)**: Strict `680px–720px` measure, generous paper margins, deep navy-black body ink (`#162032`), and zero distracting textures behind paragraphs.

---

## 02. THE ARCHIVAL FIGURE BOX RULE

Technical blogs constantly wrestle with clashing screenshots—dark IDE windows, terminal captures, or slide decks dropped onto warm paper backgrounds. Applying fake color filters ruins technical diagrams, while pasting raw dark rectangles breaks page cohesion.

> “Never paste a foreign-colored screenshot naked onto paper. Mount it inside a cobalt-blue archival box with 10px of warm paper matting padding and monospace provenance labels.”

## 03. ZERO RADIUS, ZERO SHADOW

Every border on this site is a crisp `1px solid #0B4F9C` rule with `0px` border radius. No drop shadows, no blur filters, no gradients. Ink either lands on the paper or it does not.
""",
    },
    {
        "slug": "portrait-to-ascii-edge-aware-quantization",
        "title": "从肖像到字符画：基于边缘感知与亮度映射的 ASCII 生成器实战",
        "subtitle": "拆解本站首页人物 ASCII 肖像的生成管线：如何用局部暗部保留与 Sobel 方向边缘保护二次元线稿与神态。",
        "category": "TECH",
        "tags": ["ASCII_ART", "PYTHON", "GRAPHICS"],
        "reading_time_min": 9,
        "hex_code": "0x21",
        "published_at": "2026.06.15",
        "is_featured": 0,
        "content_md": """当你直接把一张高分辨率二次元肖像按像素均值缩放再映射为 ASCII 字符时，结果往往令人失望：纤细的睫毛、下颌轮廓与微笑嘴角在均值池化后瞬间发灰消失，整张脸变成一团模糊的噪点。

## 01. 为什么传统亮度映射会毁掉动漫线稿

在 `128 × 52` 的字符网格中，每个字符单元往往覆盖原图 `15 × 22` 个像素。一根仅有 2 像素宽的黑色发丝或眼线，在 330 个周边浅肤色像素的平均下，其单元亮度依然高达 `240/255`，最终被错误地映射为空格或极浅的句点。

## 02. 双通道暗部与 Sobel 轮廓融合

本站 `scripts/portrait_to_ascii.py` 采用了三步混合策略：

1. **纯白背景剔除**：检测高亮度且低饱和度区域，干净映射为空格，确保字符画天然融于 `#F5F4EF` 暖米白纸面。
2. **第 8 百分位暗部保真（`p08`）**：将单元格均值亮度与局部最暗 8% 像素混合，使睫毛、瞳孔高光与衣领线条得以清晰保留。
3. **Sobel 梯度方向笔画替换**：在浅色底面的强边缘处，依据切线方向自动选用 `/`, `\\`, `|`, `-` 字符勾勒轮廓。

```python title=PORTRAIT_TO_ASCII.PY
# 单元格暗度融合：兼顾大面积色调与精细线稿
area_dark = 1.0 - (mean_tinted / 255.0)
line_dark = 1.0 - (p08_raw / 255.0)
darkness = (1.0 - line_weight) * area_dark + line_weight * max(area_dark, line_dark)
darkness = min(1.0, darkness + edge_weight * max_edge * (1.0 - 0.5 * area_dark))
```

---

## 03. 字符宽高比校准

等宽字符并不是正方形。在 CSS 设定 `line-height: 1` 时，单字符宽度约为字号的 `0.58–0.60` 倍。因此在计算目标行数时必须乘以 `char_aspect ≈ 0.58`，才能保证人物五官比例不发生纵向拉长或压扁。

## 04. 前后端联动接入首页

生成的纯文本保存在 `scripts/output/ascii-heroine.txt`，由 FastAPI 通过 `GET /api/site/hero-ascii` 实时提供给 Vue 首页的 `<HeroBanner />` 组件，以钴蓝色 `#0B4F9C` 等宽 `<pre>` 渲染，并与猩红色主标题形成 Riso 套印重叠层次。
""",
    },
]


SEED_PLAYLISTS = [
    {
        "code": "PL_042",
        "title": "LATE-NIGHT CITY POP & NEO-BRUTALIST BEATS",
        "date": "2026.09.20",
        "duration": "34 MIN",
        "tags": ["CITY_POP", "SYNTH", "VINYL"],
        "curator_note": "Recorded off Technics SL-1200MK5 through a warm tube preamp. Built for midnight terminal sessions.",
        "tracks": [
            {"no": "01", "artist": "TOSHIKI KADOMATSU", "title": "Airport Lady", "source": "After 5 Clash (1984)", "bpm": 116, "duration": "05:44"},
            {"no": "02", "artist": "MIKI MATSUBARA", "title": "Stay With Me (12\" Dub)", "source": "Pocket Park (1979)", "bpm": 108, "duration": "05:12"},
            {"no": "03", "artist": "ANRI", "title": "Windy Summer", "source": "Timely!! (1983)", "bpm": 122, "duration": "04:06"},
            {"no": "04", "artist": "SUSUMU YOKOTA", "title": "Kinoko", "source": "Acid Mt. Fuji (1994)", "bpm": 128, "duration": "06:38"},
            {"no": "05", "artist": "HIROSHI YOSHIMURA", "title": "Creek", "source": "Green (1986)", "bpm": 92, "duration": "05:24"},
        ],
    },
    {
        "code": "PL_041",
        "title": "AKIHABARA 1986–1999 ANISONG 12-INCH ARCHIVE",
        "date": "2026.11.18",
        "duration": "41 MIN",
        "tags": ["ANISONG", "OST", "SHOWA_HEISEI"],
        "curator_note": "High-headroom analog anime soundtracks dug out of backstreet crates in Chiyoda-ku.",
        "tracks": [
            {"no": "01", "artist": "KANAKO WADA", "title": "Natsu no Mirage", "source": "Kimagure Orange Road", "bpm": 124, "duration": "04:31"},
            {"no": "02", "artist": "SEATBELTS", "title": "Rush", "source": "Cowboy Bebop OST 1", "bpm": 148, "duration": "03:34"},
            {"no": "03", "artist": "KINUKO OOMORI", "title": "Konya wa Hurricane", "source": "Bubblegum Crisis", "bpm": 132, "duration": "04:55"},
            {"no": "04", "artist": "CHIKADA HARUO", "title": "Duvet (Cyberia Mix)", "source": "Serial Experiments Lain", "bpm": 136, "duration": "05:18"},
            {"no": "05", "artist": "KESSOKU BAND", "title": "Seishun Complex", "source": "Bocchi the Rock!", "bpm": 190, "duration": "03:23"},
        ],
    },
    {
        "code": "PL_040",
        "title": "SHIBUYA-KEI & TERMINAL AMBIENT LOG",
        "date": "2026.07.14",
        "duration": "29 MIN",
        "tags": ["SHIBUYA_KEI", "AMBIENT", "FOCUS"],
        "curator_note": "Bossa nova chords collided with MPC2000 samplers and 1-bit chiptune arpeggios.",
        "tracks": [
            {"no": "01", "artist": "CORNELIUS", "title": "Point of View Point", "source": "Point (2001)", "bpm": 114, "duration": "03:56"},
            {"no": "02", "artist": "PIZZICATO FIVE", "title": "Twiggy Twiggy", "source": "Made in USA", "bpm": 126, "duration": "04:08"},
            {"no": "03", "artist": "HARUOMI HOSONO", "title": "Sports Men", "source": "Philharmony (1982)", "bpm": 118, "duration": "04:05"},
            {"no": "04", "artist": "RYUICHI SAKAMOTO", "title": "Riot in Lagos", "source": "B-2 Unit (1980)", "bpm": 121, "duration": "05:40"},
        ],
    },
]


SEED_PROJECTS = [
    {
        "code": "PRJ_01",
        "name": "PORTRAIT_TO_ASCII // EDGE-AWARE CLI",
        "status": "ONLINE",
        "year": "2026",
        "stack": ["PYTHON 3.12", "NUMPY", "PILLOW", "SOBEL"],
        "summary": "Edge-aware portrait-to-ASCII engine powering this blog's Hero banner. Combines low-percentile dark line preservation with Sobel gradient directional strokes.",
        "highlights": [
            "Preserves thin anime eyes, hair contours, and smile linework",
            "Cleanly strips white backgrounds to transparent paper spaces",
            "Calibrated for monospace line-height: 1.0 rendering",
        ],
        "repo_url": "/articles/portrait-to-ascii-edge-aware-quantization",
    },
    {
        "code": "PRJ_02",
        "name": "OTAKU ARCHIVE // RISO BLOG ENGINE",
        "status": "ACTIVE",
        "year": "2026",
        "stack": ["VUE 3", "TYPESCRIPT", "FASTAPI", "SQLITE"],
        "summary": "Two-ink Risograph & Indie Zine publishing engine implementing Expressive Shell, Restrained Reading with Archival Figure Boxes and live RSS 2.0 output.",
        "highlights": [
            "Strict 3-color Riso token architecture (#F5F4EF / #0B4F9C / #D62839)",
            "Custom Markdown pipeline for Archival Figure Boxes & [CODE_LOG] headers",
            "Sticky monospace TOC with live IntersectionObserver >>> tracking",
        ],
        "repo_url": "/articles/diving-into-risograph-printing-texture-limits",
    },
    {
        "code": "PRJ_03",
        "name": "BAYER_WASM // 1-BIT DITHER STUDIO",
        "status": "EXPERIMENTAL",
        "year": "2026",
        "stack": ["RUST", "WASM", "CANVAS 2D"],
        "summary": "Zero-copy WebAssembly ordered dithering kernel converting photographic stills into crisp 1-bit cobalt halftone plates at 60fps.",
        "highlights": [
            "Supports Bayer 2x2, 4x4, and 8x8 threshold matrices",
            "Direct linear memory RGBA processing under 2ms/frame",
            "Built for indie zine and e-ink publishing workflows",
        ],
        "repo_url": "/articles/building-lofi-dithering-engine-rust-wasm",
    },
]


def seed_database() -> None:
    """Populate SQLite with initial articles, playlists, and projects if empty."""
    with get_db() as conn:
        art_count = conn.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
        if art_count == 0:
            for art in SEED_ARTICLES:
                conn.execute(
                    """
                    INSERT INTO articles (
                        slug, title, subtitle, category, tags_json,
                        reading_time_min, hex_code, published_at, content_md, is_featured
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        art["slug"],
                        art["title"],
                        art["subtitle"],
                        art["category"],
                        json.dumps(art["tags"], ensure_ascii=False),
                        art["reading_time_min"],
                        art["hex_code"],
                        art["published_at"],
                        art["content_md"].strip(),
                        art["is_featured"],
                    ),
                )

        pl_count = conn.execute("SELECT COUNT(*) FROM playlists").fetchone()[0]
        if pl_count == 0:
            for pl in SEED_PLAYLISTS:
                conn.execute(
                    """
                    INSERT INTO playlists (
                        code, title, date, duration, tags_json, curator_note, tracks_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        pl["code"],
                        pl["title"],
                        pl["date"],
                        pl["duration"],
                        json.dumps(pl["tags"], ensure_ascii=False),
                        pl["curator_note"],
                        json.dumps(pl["tracks"], ensure_ascii=False),
                    ),
                )

        prj_count = conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
        if prj_count == 0:
            for prj in SEED_PROJECTS:
                conn.execute(
                    """
                    INSERT INTO projects (
                        code, name, status, year, stack_json, summary, highlights_json, repo_url
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        prj["code"],
                        prj["name"],
                        prj["status"],
                        prj["year"],
                        json.dumps(prj["stack"], ensure_ascii=False),
                        prj["summary"],
                        json.dumps(prj["highlights"], ensure_ascii=False),
                        prj["repo_url"],
                    ),
                )

        conn.commit()
