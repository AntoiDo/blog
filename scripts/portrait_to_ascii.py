"""Portrait-to-ASCII Art Generator for Riso / Indie Zine Blog Hero.

High-resolution hybrid renderer combining:
1. High-density grid (default 156 cols) for smooth facial curves.
2. Pre-sampling unsharp mask + Sobel edge detection with sub-cell vertical
   curvature mapping (/, \\, |, _, -, ') so thin anime smiles and eyelids
   retain natural curvature instead of flattening into stiff bars.
3. Face ROI local preprocessing (default y: 28%-65%, x: 25%-78%):
   - Preserves bright pupil specular catchlights as pure spaces (' ')
   - Deepens upper eyelashes & dark iris/pupil regions into @ / M / W
   - Softens translucent bangs shadow so the right eye stays crisp
4. Tightened light-gray skin noise floor so facial features pop against
   clean Riso paper whitespace.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont


# Curated BBS / Shift_JIS-inspired luminance ramps (light -> dark)
RAMPS = {
    "bbs": " ..::;-=/7JLZ0QMW@",
    "dense": " .'`^\",:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@",
    "riso": " .,:;/=7JZO0QM@",
    "blocks": " .:-=+*#%@",
}


def box_blur_3x3(gray: np.ndarray) -> np.ndarray:
    """Fast 3x3 Gaussian-like separable blur using NumPy slicing."""
    p = np.pad(gray, 1, mode="edge")
    return (
        p[:-2, :-2] + 2.0 * p[:-2, 1:-1] + p[:-2, 2:]
        + 2.0 * p[1:-1, :-2] + 4.0 * p[1:-1, 1:-1] + 2.0 * p[1:-1, 2:]
        + p[2:, :-2] + 2.0 * p[2:, 1:-1] + p[2:, 2:]
    ) / 16.0


def unsharp_mask(gray: np.ndarray, amount: float = 0.85) -> np.ndarray:
    """Sharpen fine anime linework (eyelashes, iris contours, thin smile) prior to Sobel."""
    blurred = box_blur_3x3(gray)
    return np.clip(gray + amount * (gray - blurred), 0.0, 255.0)


def compute_sobel(gray: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Compute Sobel gradient magnitude and orientation angle in radians."""
    p = np.pad(gray, 1, mode="edge")
    gx = (
        -p[:-2, :-2] + p[:-2, 2:]
        - 2.0 * p[1:-1, :-2] + 2.0 * p[1:-1, 2:]
        - p[2:, :-2] + p[2:, 2:]
    )
    gy = (
        -p[:-2, :-2] - 2.0 * p[:-2, 1:-1] - p[:-2, 2:]
        + p[2:, :-2] + 2.0 * p[2:, 1:-1] + p[2:, 2:]
    )
    mag = np.hypot(gx, gy)
    angle = np.arctan2(gy, gx)
    return mag, angle


def directional_char_subcell(angle_rad: float, rel_y: float, strong_dark: bool) -> str:
    """Map edge tangent angle and sub-cell vertical position to a curved ASCII stroke.

    Using rel_y (0=top of cell, 1=bottom of cell) lets horizontal-ish strokes
    curve naturally across rows using `'`, `-`, and `_` instead of stiff flat bars.
    """
    tangent_deg = (math.degrees(angle_rad) + 90.0) % 180.0

    # Near-horizontal stroke -> use sub-cell vertical placement for smooth smile/eyelid arc
    if tangent_deg < 24.0 or tangent_deg >= 156.0:
        if rel_y >= 0.60:
            return "_"
        if rel_y <= 0.34 and not strong_dark:
            return "'"
        return "-"

    if tangent_deg < 66.0:
        return "\\"
    if tangent_deg < 114.0:
        return "|"
    return "/"


def auto_crop_subject(
    rgb: np.ndarray, bg_threshold: float = 248.0, pad_ratio: float = 0.015
) -> np.ndarray:
    """Trim pure-white empty margins around the portrait while keeping breathing room."""
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    fg = (lum < bg_threshold) | (sat > 12.0)

    ys, xs = np.where(fg)
    if len(xs) == 0 or len(ys) == 0:
        return rgb

    h, w = rgb.shape[:2]
    pad_x = int(w * pad_ratio)
    pad_y = int(h * pad_ratio)
    x0 = max(0, int(xs.min()) - pad_x)
    x1 = min(w, int(xs.max()) + 1 + pad_x)
    y0 = max(0, int(ys.min()) - pad_y)
    y1 = min(h, int(ys.max()) + 1 + pad_y)
    return rgb[y0:y1, x0:x1]


def enhance_face_roi(
    rgb: np.ndarray,
    gray: np.ndarray,
    roi_bounds: Tuple[float, float, float, float],
) -> Tuple[np.ndarray, np.ndarray]:
    """Apply local contrast stretch, eye deepening, and bangs-shadow softening inside Face ROI.

    Returns:
        roi_gray: Locally enhanced grayscale image for tonal mapping.
        roi_mask: Boolean mask indicating pixels inside the face ROI.
    """
    h, w = gray.shape
    ry0, ry1, rx0, rx1 = roi_bounds
    y0, y1 = int(h * ry0), int(h * ry1)
    x0, x1 = int(w * rx0), int(w * rx1)

    roi_mask = np.zeros((h, w), dtype=bool)
    roi_mask[y0:y1, x0:x1] = True

    roi_gray = gray.copy()
    sub_rgb = rgb[y0:y1, x0:x1]
    sub_g = gray[y0:y1, x0:x1].copy()

    # 1. Soften translucent warm/pink bangs shadow cast over the right eye & cheek
    # Warm shadow pixels have R > B + 8 and mid-high luminance (135..228), unlike dark purple irises
    r_ch = sub_rgb[:, :, 0]
    g_ch = sub_rgb[:, :, 1]
    b_ch = sub_rgb[:, :, 2]
    warm_shadow = (r_ch > b_ch + 10.0) & (sub_g > 138.0) & (sub_g < 228.0)
    # Gently lift bangs shadow toward skin brightness so it doesn't swallow the right eye
    sub_g = np.where(warm_shadow, np.clip(sub_g + (234.0 - sub_g) * 0.42, 0.0, 255.0), sub_g)

    # 2. Local contrast stretch + gamma deepening for eyelashes, eyelids, and dark pupils
    # Dark eye regions (gray < 120) get pulled deeper toward ink-black (@/M/W)
    dark_eye = sub_g < 122.0
    sub_g = np.where(
        dark_eye,
        np.clip((sub_g / 122.0) ** 1.45 * 112.0, 0.0, 255.0),
        sub_g,
    )

    # 3. Mildly push bright skin & eye sclera/catchlights (> 218) cleaner toward white
    bright_skin = (sub_g >= 218.0) & (np.abs(r_ch - g_ch) < 32.0)
    sub_g = np.where(
        bright_skin,
        np.clip(218.0 + (sub_g - 218.0) * 1.35, 0.0, 255.0),
        sub_g,
    )

    roi_gray[y0:y1, x0:x1] = sub_g
    return roi_gray, roi_mask


def portrait_to_ascii(
    image_path: Path,
    cols: int = 156,
    char_aspect: float = 0.52,
    ramp_name: str = "bbs",
    bg_threshold: float = 246.0,
    gamma: float = 1.06,
    line_weight: float = 0.44,
    edge_weight: float = 0.36,
    face_roi: Tuple[float, float, float, float] = (0.28, 0.65, 0.25, 0.78),
    use_directional_edges: bool = True,
    auto_crop: bool = True,
) -> str:
    """Convert a portrait image into high-resolution, ROI-enhanced hybrid ASCII art."""
    ramp = RAMPS.get(ramp_name, ramp_name)
    img = Image.open(image_path).convert("RGB")
    rgb = np.asarray(img, dtype=np.float32)

    if auto_crop:
        rgb = auto_crop_subject(rgb, bg_threshold=bg_threshold, pad_ratio=0.015)

    h, w = rgb.shape[:2]
    rows = max(16, int(round(cols * (h / w) * char_aspect)))

    # Base perceptual luminance & saturation
    gray_raw = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    sat = rgb.max(axis=2) - rgb.min(axis=2)

    # Local Face ROI preprocessing (soften bangs shadow, deepen lashes/pupils, clean skin)
    gray_roi, roi_mask = enhance_face_roi(rgb, gray_raw, face_roi)

    # Pull pink hair slightly darker outside the Face ROI; inside Face ROI keep shadow light
    sat_pull = np.where(roi_mask, 0.05, 0.14)
    tinted_gray = np.clip(gray_roi - sat_pull * sat, 0.0, 255.0)

    # Pre-sampling unsharp mask + Sobel edge extraction on sharpened luminance
    sharpened = unsharp_mask(gray_raw, amount=0.90)
    edge_mag, edge_angle = compute_sobel(sharpened)
    edge_scale = max(float(np.percentile(edge_mag, 99.0)), 1.0)
    edge_norm = np.clip(edge_mag / edge_scale, 0.0, 1.0)

    # Eye band & mouth band inside Face ROI
    ry0, ry1, rx0, rx1 = face_roi
    eye_y0 = ry0 + (ry1 - ry0) * 0.10
    eye_y1 = ry0 + (ry1 - ry0) * 0.62
    mouth_y0 = ry0 + (ry1 - ry0) * 0.64
    mouth_y1 = ry0 + (ry1 - ry0) * 0.94
    mouth_x0 = rx0 + (rx1 - rx0) * 0.35
    mouth_x1 = rx0 + (rx1 - rx0) * 0.85

    lines: list[str] = []
    y_edges = np.linspace(0, h, rows + 1).astype(int)
    x_edges = np.linspace(0, w, cols + 1).astype(int)
    n_chars = len(ramp)

    for r in range(rows):
        y0, y1 = y_edges[r], max(y_edges[r] + 1, y_edges[r + 1])
        cy_norm = (y0 + y1) * 0.5 / h
        row_chars: list[str] = []

        for c in range(cols):
            x0, x1 = x_edges[c], max(x_edges[c] + 1, x_edges[c + 1])
            cx_norm = (x0 + x1) * 0.5 / w

            in_face = (ry0 <= cy_norm <= ry1) and (rx0 <= cx_norm <= rx1)
            in_eye_band = (eye_y0 <= cy_norm <= eye_y1) and (rx0 <= cx_norm <= rx1)
            in_mouth_band = (mouth_y0 <= cy_norm <= mouth_y1) and (mouth_x0 <= cx_norm <= mouth_x1)

            cell_raw = gray_raw[y0:y1, x0:x1]
            cell_roi = gray_roi[y0:y1, x0:x1]
            cell_tinted = tinted_gray[y0:y1, x0:x1]
            cell_sat = sat[y0:y1, x0:x1]
            cell_edge = edge_norm[y0:y1, x0:x1]

            mean_raw = float(cell_raw.mean())
            mean_roi = float(cell_roi.mean())
            mean_tinted = float(cell_tinted.mean())
            p06_roi = float(np.percentile(cell_roi, 6))
            p92_raw = float(np.percentile(cell_raw, 92))
            p96_raw = float(np.percentile(cell_raw, 96))
            mean_sat = float(cell_sat.mean())
            max_edge = float(cell_edge.max())

            # 1. Pure white background -> clean space
            if (
                mean_raw >= bg_threshold
                and p06_roi >= bg_threshold - 10.0
                and mean_sat < 10.0
                and max_edge < 0.14
            ):
                row_chars.append(" ")
                continue

            # 2. Eye Specular Catchlight Preservation (pure space ' ' inside bright eye highlights!)
            # Inside the eye band, bright white specular dots inside the purple iris must stay
            # completely empty (' ') rather than filling with '.' or ':' so eyes have lifelike sparkle.
            if in_eye_band:
                has_bright_catchlight = (p92_raw >= 244.0 and mean_raw >= 188.0) or (
                    p96_raw >= 248.0 and mean_raw >= 165.0 and mean_sat < 48.0
                )
                if has_bright_catchlight and p06_roi > 60.0:
                    row_chars.append(" ")
                    continue

            # 3. Tightened Cheek / Skin Noise Floor inside Face ROI
            # Keep clean skin bright and empty so eyes, nose, and smile jump out crisply.
            if in_face:
                if mean_roi >= 222.0 and p06_roi >= 182.0 and max_edge < 0.25:
                    row_chars.append(" ")
                    continue

            # 4. Compute hybrid darkness (area tone + dark-preserving line detail + Sobel edge boost)
            area_dark = 1.0 - (mean_tinted / 255.0)
            line_dark = 1.0 - (p06_roi / 255.0)

            eff_line_w = line_weight + (0.10 if in_face else 0.0)
            darkness = (1.0 - eff_line_w) * area_dark + eff_line_w * max(area_dark, line_dark)
            darkness = min(1.0, darkness + edge_weight * max_edge * (1.0 - 0.45 * area_dark))

            # Deepen upper eyelash & dark pupil cells decisively to @ / M / W
            if in_eye_band and p06_roi < 42.0 and mean_roi < 125.0:
                darkness = min(1.0, darkness * 1.24 + 0.12)

            darkness = float(np.clip(darkness, 0.0, 1.0) ** (1.0 / gamma))

            # Global clean noise floor for very pale highlights
            noise_floor = 0.125 if in_face else 0.095
            if darkness < noise_floor and max_edge < 0.24:
                row_chars.append(" ")
                continue

            # 5. Hybrid Strong-Edge Directional Stroke Mapping
            # Preserves fine anime contours (smile curve, nose, chin, eyelids, collar) with
            # sub-cell vertical curvature so thin mouth lines curve organically instead of flattening.
            edge_thresh = 0.22 if in_mouth_band else (0.26 if in_face else 0.34)
            if (
                use_directional_edges
                and max_edge > edge_thresh
                and (area_dark < 0.36 if in_mouth_band else area_dark < 0.32)
                and line_dark > (0.14 if in_mouth_band else 0.18)
            ):
                # Very thick dark lash/eye border -> dense ink rather than thin slash
                if in_eye_band and p06_roi < 28.0 and area_dark > 0.24:
                    row_chars.append("@" if darkness > 0.80 else "M")
                    continue

                cell_angles = edge_angle[y0:y1, x0:x1]
                strong = cell_edge >= (max_edge * 0.60)
                if np.any(strong):
                    w_e = cell_edge[strong]
                    ang_s = cell_angles[strong]
                    avg_angle = 0.5 * math.atan2(
                        float(np.sum(w_e * np.sin(2.0 * ang_s))),
                        float(np.sum(w_e * np.cos(2.0 * ang_s))),
                    )
                    # Sub-cell vertical centroid of the edge in [0, 1]
                    ys_local, _ = np.where(strong)
                    cell_h = max(1, y1 - y0)
                    rel_y = float(np.average(ys_local, weights=w_e)) / max(1.0, cell_h - 1.0)
                    row_chars.append(
                        directional_char_subcell(
                            avg_angle, rel_y, strong_dark=(line_dark > 0.52 and not in_mouth_band)
                        )
                    )
                    continue

            # Keep delicate lower-lip/mouth shadow subtle (avoid heavy '@' blobs on mouth corners)
            if in_mouth_band and area_dark < 0.25:
                darkness = min(darkness, 0.38)

            idx = min(n_chars - 1, max(1, int(round(darkness * (n_chars - 1)))))
            row_chars.append(ramp[idx])

        lines.append("".join(row_chars).rstrip())

    # Trim empty top/bottom rows
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()

    max_len = max((len(line) for line in lines), default=0)
    return "\n".join(line.ljust(max_len) for line in lines)


def render_preview_png(
    ascii_art: str,
    out_path: Path,
    bg_color: str = "#F5F4EF",
    fg_color: str = "#0B4F9C",
    font_size: int = 11,
) -> None:
    """Render ASCII art onto Riso paper in cobalt blue for visual inspection."""
    lines = ascii_art.splitlines()
    if not lines:
        return

    font = None
    font_candidates = [
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/lucon.ttf",
        "C:/Windows/Fonts/cour.ttf",
    ]
    for candidate in font_candidates:
        if Path(candidate).exists():
            font = ImageFont.truetype(candidate, font_size)
            break
    if font is None:
        font = ImageFont.load_default()

    bbox = font.getbbox("M")
    char_w = max(1, bbox[2] - bbox[0])
    line_h = font_size  # Matches CSS line-height: 1

    pad = 24
    img_w = max(len(line) for line in lines) * char_w + pad * 2
    img_h = len(lines) * line_h + pad * 2

    canvas = Image.new("RGB", (img_w, img_h), bg_color)
    draw = ImageDraw.Draw(canvas)
    y = pad
    for line in lines:
        draw.text((pad, y), line, fill=fg_color, font=font)
        y += line_h

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def parse_roi(spec: str) -> Tuple[float, float, float, float]:
    parts = [float(x.strip()) for x in spec.split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("ROI must be 4 comma-separated floats: y0,y1,x0,x1")
    return (parts[0], parts[1], parts[2], parts[3])


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert a portrait image into high-resolution ROI-enhanced ASCII art."
    )
    parser.add_argument(
        "input",
        type=Path,
        nargs="?",
        default=Path("ascii-heroine.jpeg"),
        help="Input portrait image path (default: ascii-heroine.jpeg)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("scripts/output/ascii-heroine.txt"),
        help="Output ASCII text file path",
    )
    parser.add_argument(
        "--preview",
        type=Path,
        default=Path("scripts/output/ascii-heroine-preview.png"),
        help="Optional PNG preview render path",
    )
    parser.add_argument("--cols", type=int, default=156, help="Character columns width (140-160 recommended)")
    parser.add_argument(
        "--aspect",
        type=float,
        default=0.52,
        help="Character width/height ratio (default: 0.52 for line-height: 1)",
    )
    parser.add_argument(
        "--ramp",
        type=str,
        default="bbs",
        help="Character ramp preset (bbs, riso, dense, blocks) or custom string",
    )
    parser.add_argument("--gamma", type=float, default=1.06, help="Tonal gamma curve")
    parser.add_argument("--line-weight", type=float, default=0.44, help="Thin dark line preservation weight")
    parser.add_argument("--edge-weight", type=float, default=0.36, help="Sobel edge reinforcement weight")
    parser.add_argument(
        "--face-roi",
        type=parse_roi,
        default=(0.28, 0.65, 0.25, 0.78),
        help="Face ROI bounds as y0,y1,x0,x1 in [0,1] (default: 0.28,0.65,0.25,0.78)",
    )
    parser.add_argument(
        "--no-crop",
        action="store_true",
        help="Disable automatic trimming of empty white margins",
    )
    parser.add_argument(
        "--no-directional",
        action="store_true",
        help="Disable directional stroke chars (/ \\ | - _ ') on thin contours",
    )
    args = parser.parse_args()

    ascii_art = portrait_to_ascii(
        image_path=args.input,
        cols=args.cols,
        char_aspect=args.aspect,
        ramp_name=args.ramp,
        gamma=args.gamma,
        line_weight=args.line_weight,
        edge_weight=args.edge_weight,
        face_roi=args.face_roi,
        use_directional_edges=not args.no_directional,
        auto_crop=not args.no_crop,
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(ascii_art + "\n", encoding="utf-8")

    lines = ascii_art.splitlines()
    print(f"Generated ASCII art: {len(lines[0]) if lines else 0} cols x {len(lines)} rows -> {args.output}")

    if args.preview:
        render_preview_png(ascii_art, args.preview)
        print(f"Saved preview render -> {args.preview}")


if __name__ == "__main__":
    main()
