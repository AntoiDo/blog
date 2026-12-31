"""Generate crisp editorial & technical figures for blog articles.

Creates local PNG illustrations under backend/static/figures/ so that every
Archival Figure Box in the blog displays authentic, razor-sharp imagery.
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont


FIGURES_DIR = Path(__file__).resolve().parents[1] / "backend" / "static" / "figures"
ASCII_TXT = Path(__file__).resolve().parent / "output" / "ascii-heroine.txt"


def load_font(size: int, bold: bool = False, mono: bool = False, cjk: bool = False) -> ImageFont.FreeTypeFont:
    candidates: list[str] = []
    if cjk:
        candidates += [
            "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/simhei.ttf",
        ]
    elif mono:
        candidates += [
            "C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf",
            "C:/Windows/Fonts/cour.ttf",
        ]
    else:
        candidates += [
            "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def generate_xor_dark_slide(out_path: Path) -> None:
    """Dark technical lecture slide explaining Perceptron & XOR linear inseparability."""
    w, h = 1120, 620
    img = Image.new("RGB", (w, h), "#0B0D11")
    draw = ImageDraw.Draw(img)

    # Subtle scanline grid on dark slide
    for y in range(0, h, 4):
        draw.line([(0, y), (w, y)], fill="#10131A", width=1)

    f_title = load_font(52, bold=True, cjk=True)
    f_body = load_font(24, bold=False, cjk=True)
    f_small = load_font(18, bold=False, cjk=True)
    f_mono = load_font(18, bold=True, mono=True)
    f_plot = load_font(15, bold=False, cjk=True)

    # Top watermark tag
    draw.text((w - 235, 24), "ARCHIVAL // LECTURE_02", fill="#9CA3AF", font=f_mono)

    # Title in purple-blue lecture style (authentic dark PPT contrast)
    draw.text((46, 38), "深度学习的寒冬", fill="#7E86FF", font=f_title)

    # Intro paragraph
    draw.text((46, 130), "感知机只能解决线性可分的问题。但现实中的数据往往没有这么听话。", fill="#E5E7EB", font=f_body)
    draw.text((46, 168), "逻辑运算中的 XOR（异或）问题将这个缺陷暴露得淋漓尽致：", fill="#C4B5FD", font=f_body)

    # Bullet list on left
    bullets = [
        ("• XOR 规则：输入相同时输出 0，不同时输出 1。", "#F3F4F6", 252),
        ("• 不存在一条直线能将其完整地分开。", "#C4B5FD", 330),
        ("• 这不是技巧问题，而是数学上的根本限制——", "#F3F4F6", 408),
        ("  XOR 是线性不可分的。", "#F87171", 448),
    ]
    for text, color, y in bullets:
        draw.text((54, y), text, fill=color, font=f_body)

    # Coordinate diagram white card on bottom-right (classic lecture plot)
    px0, py0, px1, py1 = 568, 224, 1074, 580
    draw.rectangle([px0, py0, px1, py1], fill="#FFFFFF", outline="#CBD5E1", width=2)

    # Plot axes
    ox, oy = px0 + 68, py1 - 66
    axis_len = 186
    # Shaded upper/lower triangles around diagonal separator
    draw.polygon(
        [(ox, oy - axis_len), (ox + axis_len, oy - axis_len), (ox + axis_len, oy)],
        fill="#DBEAFE",
    )
    draw.polygon(
        [(ox, oy), (ox, oy - axis_len), (ox + axis_len, oy)],
        fill="#FEE2E2",
    )

    # Diagonal dashed decision boundary
    steps = 18
    for i in range(0, steps, 2):
        t0 = i / steps
        t1 = min(1.0, (i + 1) / steps)
        sx0 = ox + int(t0 * axis_len)
        sy0 = (oy - axis_len) + int(t0 * axis_len)
        sx1 = ox + int(t1 * axis_len)
        sy1 = (oy - axis_len) + int(t1 * axis_len)
        draw.line([(sx0, sy0), (sx1, sy1)], fill="#64748B", width=2)

    # Axes lines + arrows
    draw.line([(ox, oy + 12), (ox, oy - axis_len - 28)], fill="#0F172A", width=2)
    draw.line([(ox - 12, oy), (ox + axis_len + 32, oy)], fill="#0F172A", width=2)
    draw.text((ox - 24, oy - axis_len - 38), "x2", fill="#0F172A", font=f_mono)
    draw.text((ox + axis_len + 26, oy - 10), "x1", fill="#0F172A", font=f_mono)

    # 4 XOR points
    pts = [
        (ox, oy, "#0B4F9C", "(0,0)\ny=0", (-48, 10)),
        (ox + axis_len, oy - axis_len, "#0B4F9C", "(1,1)\ny=0", (10, -24)),
        (ox, oy - axis_len, "#D62839", "(0,1)\ny=1", (-56, -16)),
        (ox + axis_len, oy, "#D62839", "(1,0)\ny=1", (-18, 14)),
    ]
    for cx, cy, col, label, (dx, dy) in pts:
        draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=col, outline="#FFFFFF", width=2)
        draw.text((cx + dx, cy + dy), label, fill=col, font=f_mono)

    # Legend & callout box inside plot (cleanly separated from axes)
    lx0, ly0, lx1, ly1 = px0 + 320, py0 + 22, px1 - 18, py0 + 96
    draw.rectangle([lx0, ly0, lx1, ly1], fill="#F8FAFC", outline="#94A3B8", width=1)
    draw.ellipse([lx0 + 12, ly0 + 16, lx0 + 22, ly0 + 26], fill="#0B4F9C")
    draw.text((lx0 + 30, ly0 + 10), "类 0: y = 0", fill="#0B4F9C", font=f_plot)
    draw.ellipse([lx0 + 12, ly0 + 48, lx0 + 22, ly0 + 58], fill="#D62839")
    draw.text((lx0 + 30, ly0 + 42), "类 1: y = 1", fill="#D62839", font=f_plot)

    bx0, by0, bx1, by1 = px0 + 320, py0 + 114, px1 - 18, py1 - 68
    draw.rectangle([bx0, by0, bx1, by1], fill="#FFFFFF", outline="#94A3B8", width=1)
    note_lines = [
        "无论直线如何放置，",
        "总有同色的点被分割",
        "到直线的两侧，或者",
        "异色的点混在同一侧。",
        "因此，线性不可分！",
    ]
    for idx, line in enumerate(note_lines):
        col = "#D62839" if idx == len(note_lines) - 1 else "#334155"
        draw.text((bx0 + 10, by0 + 14 + idx * 27), line, fill=col, font=f_plot)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, optimize=True)


def generate_crt_bbs_figure(out_path: Path) -> None:
    """Cobalt monochromatic dithered CRT terminal displaying Shift_JIS / ASCII art."""
    w, h = 1120, 440
    # Create cool slate-cobalt halftone background
    y_grid, x_grid = np.mgrid[0:h, 0:w]
    grad = np.clip(0.35 + 0.45 * np.sin(x_grid / 260.0) * 0.3 + 0.25 * (y_grid / h), 0, 1)

    # 4x4 Bayer matrix ordered dithering
    bayer = (
        np.array(
            [
                [0, 8, 2, 10],
                [12, 4, 14, 6],
                [3, 11, 1, 9],
                [15, 7, 13, 5],
            ],
            dtype=np.float32,
        )
        / 16.0
    )
    tiled = np.tile(bayer, (h // 4 + 1, w // 4 + 1))[:h, :w]
    mask = grad > tiled

    # Mix pale blue-gray paper and deep cobalt blue
    paper = np.array([224, 232, 242], dtype=np.uint8)
    cobalt = np.array([20, 74, 145], dtype=np.uint8)
    arr = np.where(mask[:, :, None], cobalt, paper)
    img = Image.fromarray(arr, mode="RGB")
    draw = ImageDraw.Draw(img)

    # Draw stylized vintage CRT monitor bezel
    draw.rectangle([160, 26, 960, 414], fill="#C9D6E6", outline="#0B4F9C", width=4)
    draw.rectangle([182, 46, 938, 394], fill="#153B75", outline="#0B4F9C", width=3)
    # Inner CRT glass screen
    draw.rectangle([206, 66, 914, 374], fill="#0B2A59", outline="#6BA3E8", width=2)

    # Scanlines across CRT screen
    for y in range(68, 372, 3):
        draw.line([(208, y), (912, y)], fill="#092248", width=1)

    # Render snippet of our real ASCII heroine or BBS header inside the CRT!
    f_term = load_font(12, mono=True)
    f_hdr = load_font(14, bold=True, mono=True)
    draw.text((224, 78), "BBS://TOKYO.2CH.ARCHIVE  [BAUD: 28800]  [ENC: SHIFT_JIS]", fill="#BFE0FF", font=f_hdr)
    draw.line([(224, 100), (896, 100)], fill="#4D88D6", width=1)

    sample_lines: list[str] = []
    if ASCII_TXT.exists():
        raw_lines = ASCII_TXT.read_text(encoding="utf-8").splitlines()
        # Take centered crop of lines for the CRT screen
        start_r = max(0, len(raw_lines) // 7)
        for ln in raw_lines[start_r : start_r + 22]:
            sample_lines.append(ln[:88])
    else:
        sample_lines = [
            "    ////@@@@MMMMZZZZ7777====::::....",
            "   ///@@MMZZ77==::..  SHIFT_JIS AA  ..::==77ZZMM@@///",
            "  //@@MM77::  [ MONOCHROMATIC CRT DISPLAY c.1999 ]  ::77MM@@//",
        ]

    y_pos = 112
    for ln in sample_lines[:20]:
        draw.text((224, y_pos), ln, fill="#D6EBFF", font=f_term)
        y_pos += 12

    # Subtle status LEDs on CRT bottom right
    draw.rectangle([830, 380, 898, 388], fill="#0B4F9C")
    draw.rectangle([906, 380, 916, 388], fill="#D62839")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, optimize=True)


def generate_bayer_dither_figure(out_path: Path) -> None:
    """Technical figure comparing Bayer 2x2, 4x4, 8x8 ordered dithering on a tone ramp."""
    w, h = 1120, 420
    img = Image.new("RGB", (w, h), "#F5F4EF")
    draw = ImageDraw.Draw(img)

    f_hdr = load_font(16, bold=True, mono=True)
    f_sub = load_font(13, mono=True)

    bayer2 = np.array([[0, 2], [3, 1]], dtype=np.float32) / 4.0
    bayer4 = (
        np.array(
            [
                [0, 8, 2, 10],
                [12, 4, 14, 6],
                [3, 11, 1, 9],
                [15, 7, 13, 5],
            ],
            dtype=np.float32,
        )
        / 16.0
    )

    def make_bayer8() -> np.ndarray:
        m4 = bayer4 * 16.0
        top = np.hstack([4 * m4, 4 * m4 + 2])
        bot = np.hstack([4 * m4 + 3, 4 * m4 + 1])
        return np.vstack([top, bot]) / 64.0

    bayer8 = make_bayer8()

    panels = [
        ("01 // CONTINUOUS LUMINANCE RAMP (8-BIT)", None),
        ("02 // BAYER 2x2 ORDERED DITHER (4 LEVELS)", bayer2),
        ("03 // BAYER 4x4 ORDERED DITHER (16 LEVELS)", bayer4),
        ("04 // BAYER 8x8 ORDERED DITHER (64 LEVELS)", bayer8),
    ]

    bar_x = 36
    bar_w = w - 72
    bar_h = 54
    paper = np.array([245, 244, 239], dtype=np.uint8)
    cobalt = np.array([11, 79, 156], dtype=np.uint8)

    for idx, (label, mat) in enumerate(panels):
        y_top = 24 + idx * 96
        draw.text((bar_x, y_top), label, fill="#0B4F9C", font=f_hdr)
        y_bar = y_top + 24

        ramp = np.linspace(0.0, 1.0, bar_w, dtype=np.float32)[None, :].repeat(bar_h, axis=0)
        if mat is None:
            # Discrete stepped tint preview for reference
            arr = (paper * (1.0 - ramp[:, :, None]) + cobalt * ramp[:, :, None]).astype(np.uint8)
        else:
            # Scale up pixels by 2x so the crisp bitmap matrix is unmistakably visible
            small_h, small_w = bar_h // 2, bar_w // 2
            sr = np.linspace(0.0, 1.0, small_w, dtype=np.float32)[None, :].repeat(small_h, axis=0)
            mh, mw = mat.shape
            tiled = np.tile(mat, (small_h // mh + 1, small_w // mw + 1))[:small_h, :small_w]
            bits = (sr > tiled).repeat(2, axis=0).repeat(2, axis=1)
            arr = np.where(bits[:, :, None], cobalt, paper)

        strip = Image.fromarray(arr, mode="RGB")
        img.paste(strip, (bar_x, y_bar))
        draw.rectangle([bar_x, y_bar, bar_x + bar_w, y_bar + bar_h], outline="#0B4F9C", width=1)

    draw.text((bar_x, h - 22), "THRESHOLD RULE: ink(x,y) = lum(x,y) < M[y mod n][x mod n]  //  1-BIT COBALT #0B4F9C", fill="#162032", font=f_sub)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, optimize=True)


def generate_riso_overprint_figure(out_path: Path) -> None:
    """Two-drum Risograph overprint separation diagram (Cobalt + Crimson)."""
    w, h = 1120, 400
    img = Image.new("RGB", (w, h), "#F5F4EF")
    draw = ImageDraw.Draw(img)

    f_hdr = load_font(16, bold=True, mono=True)
    f_big = load_font(48, bold=True)
    f_small = load_font(13, mono=True)

    boxes = [
        (36, 48, 356, 336, "DRUM 01 // COBALT BLUE", "#0B4F9C", "ASCII LAYER"),
        (400, 48, 720, 336, "DRUM 02 // CRIMSON RED", "#D62839", "TYPE LAYER"),
        (764, 48, 1084, 336, "COMPOSITE // OVERPRINT", "#162032", "RISO REGISTRATION"),
    ]

    for x0, y0, x1, y1, title, col, sub in boxes:
        draw.rectangle([x0, y0, x1, y1], outline="#0B4F9C", width=2)
        draw.rectangle([x0, y0, x1, y0 + 32], fill="#ECEAE2", outline="#0B4F9C", width=1)
        draw.text((x0 + 10, y0 + 7), title, fill=col, font=f_hdr)
        draw.text((x0 + 12, y1 - 24), sub, fill="#162032", font=f_small)

    # Box 1: Blue ASCII texture pattern
    f_ascii = load_font(12, mono=True)
    pattern = "@@MMZZ77==::..  ..::==77ZZMM@@"
    for r in range(13):
        draw.text((52, 98 + r * 15), pattern[r % 6 :] + pattern[: r % 6], fill="#0B4F9C", font=f_ascii)

    # Box 2: Crimson Display Type
    draw.text((428, 148), "RISO", fill="#D62839", font=f_big)
    draw.text((428, 210), "PRINT", fill="#D62839", font=f_big)
    draw.rectangle([424, 134, 686, 276], outline="#D62839", width=2)

    # Box 3: Overprinted composite (blue ASCII + offset crimson type + deep violet overlap)
    for r in range(13):
        draw.text((780, 98 + r * 15), pattern[r % 6 :] + pattern[: r % 6], fill="#0B4F9C", font=f_ascii)
    # Simulated registration offset (+4px, -3px)
    draw.text((796, 145), "RISO", fill="#D62839", font=f_big)
    draw.text((796, 207), "PRINT", fill="#D62839", font=f_big)
    draw.line([(764, 192), (1084, 192)], fill="#D62839", width=1)
    draw.line([(924, 80), (924, 336)], fill="#D62839", width=1)

    draw.text((36, 356), "RISOGRAPH 2-INK SPEC // PAPER: #F5F4EF  |  INK_A: #0B4F9C  |  INK_B: #D62839  |  OFFSET: ±1.5px", fill="#0B4F9C", font=f_small)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, optimize=True)


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    generate_xor_dark_slide(FIGURES_DIR / "xor-perceptron-slide.png")
    generate_crt_bbs_figure(FIGURES_DIR / "crt-ascii-bbs.png")
    generate_bayer_dither_figure(FIGURES_DIR / "bayer-dither-matrix.png")
    generate_riso_overprint_figure(FIGURES_DIR / "riso-overprint-diagram.png")
    print(f"Generated 4 archival figures in {FIGURES_DIR}")


if __name__ == "__main__":
    main()
