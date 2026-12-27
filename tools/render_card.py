#!/usr/bin/env python3
"""Organic Pixel UI — speech-bubble card renderer.

Renders one explanation card in the Organic Pixel UI form:
cream background, a white pixel speech bubble (black stepped border + tail),
small pixel motifs in the empty space, and text that always fits inside
the bubble (the font auto-shrinks until it fits).

Usage:
    python3 render_card.py --text "一行目\n二行目" --out card.png
    python3 render_card.py --text "Hello" --width 720 --height 1280 --out card.png

Requires: Pillow. Uses the bundled DotGothic16 (SIL OFL 1.1) by default.
"""
import argparse
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

CREAM = (247, 238, 217)
WHITE = (255, 255, 255)
INK = (26, 26, 26)
BORDER = 5

# 8x8 pixel motifs (1 = ink). flower / star / moon
MOTIFS = {
    "flower": [
        "00100100",
        "01111110",
        "00111100",
        "00011000",
        "10111101",
        "01111110",
        "00100100",
        "00011000",
    ],
    "star": [
        "00010000",
        "00010000",
        "01111100",
        "00111000",
        "01010100",
        "00000000",
        "00000000",
        "00000000",
    ],
    "moon": [
        "00111100",
        "01111000",
        "11110000",
        "11100000",
        "11100000",
        "11110000",
        "01111000",
        "00111100",
    ],
}


BUNDLED_FONT = Path(__file__).resolve().parent.parent / "assets" / "fonts" / "DotGothic16-Regular.ttf"


def find_font():
    """Return the bundled font, independently of the working directory."""
    if not BUNDLED_FONT.is_file():
        raise FileNotFoundError(
            f"Bundled DotGothic16 font is missing: {BUNDLED_FONT}. "
            "Restore assets/fonts/DotGothic16-Regular.ttf from the repository."
        )
    return str(BUNDLED_FONT)


def resolve_font(font_path=None):
    """Use an explicit override only when requested; never silently substitute."""
    path = Path(font_path).expanduser() if font_path is not None else Path(find_font())
    if not path.is_file():
        raise FileNotFoundError(f"Font file not found: {path}")
    return str(path)

def draw_motif(draw, name, x, y, px, color=INK):
    for row_i, row in enumerate(MOTIFS[name]):
        for col_i, bit in enumerate(row):
            if bit == "1":
                draw.rectangle(
                    [x + col_i * px, y + row_i * px,
                     x + (col_i + 1) * px - 1, y + (row_i + 1) * px - 1],
                    fill=color,
                )


def stepped_rect_points(x0, y0, x1, y1, s):
    """Polygon points for a rectangle whose corners are 3-step staircases."""
    return [
        (x0 + 3 * s, y0), (x1 - 3 * s, y0),
        (x1 - 3 * s, y0), (x1 - 2 * s, y0), (x1 - 2 * s, y0 + s),
        (x1 - s, y0 + s), (x1 - s, y0 + 2 * s),
        (x1, y0 + 2 * s), (x1, y1 - 2 * s),
        (x1 - s, y1 - 2 * s), (x1 - s, y1 - s),
        (x1 - 2 * s, y1 - s), (x1 - 2 * s, y1),
        (x0 + 3 * s, y1),
        (x0 + 2 * s, y1), (x0 + 2 * s, y1 - s),
        (x0 + s, y1 - s), (x0 + s, y1 - 2 * s),
        (x0, y1 - 2 * s), (x0, y0 + 2 * s),
        (x0 + s, y0 + 2 * s), (x0 + s, y0 + s),
        (x0 + 2 * s, y0 + s), (x0 + 2 * s, y0),
    ]


def draw_bubble(draw, box, step=7):
    x0, y0, x1, y1 = box
    pts = stepped_rect_points(x0, y0, x1, y1, step)
    draw.polygon(pts, fill=WHITE)
    draw.line(pts + [pts[0]], fill=INK, width=BORDER, joint="curve")


def draw_tail(draw, cx, top_y, w=64, h=46, bands=4):
    """Stepped tail hanging from the bubble's bottom edge."""
    band_h = h // bands
    for r in range(bands):
        inset = r * (w // 2 // bands)
        y = top_y + r * band_h
        seg_w = w - inset * 2
        # fill
        draw.rectangle([cx - seg_w // 2, y, cx + seg_w // 2, y + band_h], fill=WHITE)
        # stepped side borders
        draw.rectangle([cx - seg_w // 2, y, cx - seg_w // 2 + BORDER, y + band_h], fill=INK)
        draw.rectangle([cx + seg_w // 2 - BORDER, y, cx + seg_w // 2, y + band_h], fill=INK)
    # tip
    draw.rectangle([cx - BORDER, top_y + h - band_h, cx + BORDER, top_y + h], fill=INK)
    # open the bubble's bottom border where the tail joins
    draw.rectangle([cx - w // 2 + BORDER, top_y - BORDER, cx + w // 2 - BORDER, top_y + 1], fill=WHITE)


def fit_font(draw, lines, font_path, max_w, max_h, start=64, minimum=20):
    font_path = resolve_font(font_path)
    size = start
    while size >= minimum:
        font = ImageFont.truetype(font_path, size)
        widths = []
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            widths.append(bbox[2] - bbox[0])
        line_h = int(size * 1.45)
        if max(widths) <= max_w and line_h * len(lines) <= max_h:
            return font, line_h
        size -= 2
    raise ValueError("Text does not fit at the minimum font size. Shorten it or add line breaks.")


def render(text, out_path, width=720, height=1280, font_path=None):
    font_path = resolve_font(font_path)
    img = Image.new("RGB", (width, height), CREAM)
    draw = ImageDraw.Draw(img)

    # quiet pixel motifs in the empty space
    px = max(4, width // 120)
    draw_motif(draw, "flower", width // 13, height // 15, px)
    draw_motif(draw, "star", width - width // 13 - 8 * px, height // 11, px)
    draw_motif(draw, "moon", width // 11, height - height // 8, px)
    draw_motif(draw, "star", width - width // 9 - 8 * px, height - height // 6, px)

    # bubble: wide, centred a little above the middle
    bx0 = width // 12
    bx1 = width - width // 12
    by0 = height // 3
    by1 = by0 + height // 4
    draw_bubble(draw, (bx0, by0, bx1, by1))
    draw_tail(draw, (bx0 + bx1) // 2, by1)

    lines = text.split("\n")
    pad = width // 16
    pad_y = min(pad, (by1 - by0) // 6)
    font, line_h = fit_font(draw, lines, font_path,
                            (bx1 - bx0) - pad * 2, (by1 - by0) - pad_y * 2)
    total_h = line_h * len(lines)
    y = by0 + ((by1 - by0) - total_h) // 2
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.text(((width - tw) // 2 - bbox[0], y + (line_h - th) // 2 - bbox[1]),
                  line, font=font, fill=INK)
        y += line_h

    img.save(out_path)
    return out_path


def main():
    ap = argparse.ArgumentParser(description="Organic Pixel UI card renderer")
    ap.add_argument("--text", required=True,
                    help=r"text for the bubble; use \n for line breaks")
    ap.add_argument("--out", required=True, help="output PNG path")
    ap.add_argument("--width", type=int, default=720)
    ap.add_argument("--height", type=int, default=1280)
    ap.add_argument("--font", default=None,
                    help="Optional custom font path (default: bundled DotGothic16)")
    args = ap.parse_args()
    try:
        render(args.text.replace("\\n", "\n"), args.out,
               args.width, args.height, args.font)
    except (OSError, ValueError) as exc:
        ap.error(str(exc))
    print(args.out)


if __name__ == "__main__":
    sys.exit(main())
