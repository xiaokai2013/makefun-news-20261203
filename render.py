#!/usr/bin/env python3
"""Seven Signals — one-day front page for 3 December 2026.

Draws entry.png (1024x1024) from news.json with Pillow. Warm-paper
signal board: dark lead channel on top, six numbered story channels
in a 2x3 grid below, hand-drawn line pictograms throughout.
"""
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024

PAPER = (245, 239, 227)
CARD = (255, 253, 246)
INK = (29, 26, 22)
CREAM = (246, 241, 230)
RED = (179, 55, 42)
TEAL = (46, 111, 106)
OCHRE = (192, 138, 45)
GREY = (110, 104, 94)
FAINT = (214, 206, 190)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to a pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines, shrink_to=12):
    """Wrap text; shrink font until it fits max_lines (min size shrink_to)."""
    size = fnt.size
    while size > shrink_to:
        f = font(fnt.path, size) if hasattr(fnt, "path") else fnt
        lines = wrap(draw, text, f, max_w)
        if len(lines) <= max_lines:
            return f, lines
        size -= 1
    return font(fnt.path, shrink_to), wrap(draw, text, font(fnt.path, shrink_to), max_w)


def burst_points(cx, cy, r_out, r_in, spikes=12, rot=0.0):
    pts = []
    for i in range(spikes * 2):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * math.pi / spikes
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def glyph_burst(d, box, col):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    d.polygon(burst_points(cx, cy, 34, 16, 10), outline=col, width=3)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=col)


def glyph_building(d, box, col):
    x0, y0, x1, y1 = box
    d.rectangle([x0 + 14, y0 + 30, x1 - 14, y1 - 8], outline=col, width=3)
    d.polygon([(x0 + 8, y0 + 32), (x0 + 42, y0 + 12), (x1 - 8, y0 + 32)],
              outline=col, width=3)
    for cx in (x0 + 24, x0 + 42, x1 - 24):
        d.line([cx, y0 + 38, cx, y1 - 14], fill=col, width=3)
    # cracked window: zigzag
    d.line([(x0 + 34, y0 + 44), (x0 + 38, y0 + 50), (x0 + 34, y0 + 56)],
           fill=RED, width=2)
    d.line([(x0 + 16, y0 + 8), (x0 + 16, y0 - 2)], fill=col, width=2)
    d.polygon([(x0 + 16, y0 - 2), (x0 + 30, y0 + 2), (x0 + 16, y0 + 6)],
              fill=RED)


def glyph_missile(d, box, col):
    x0, y0, x1, y1 = box
    d.line([x0 + 12, y1 - 12, x1 - 16, y0 + 16], fill=col, width=5)
    d.polygon([(x1 - 16, y0 + 16), (x1 - 4, y0 + 8), (x1 - 6, y0 + 22)],
              fill=col)
    d.line([x0 + 16, y1 - 20, x0 + 26, y1 - 12], fill=col, width=3)
    d.line([x0 + 20, y1 - 14, x0 + 12, y1 - 26], fill=col, width=3)
    d.polygon(burst_points(x0 + 10, y1 - 8, 9, 4, 6), fill=RED)


def glyph_teacup(d, box, col):
    x0, y0, x1, y1 = box
    d.arc([x0 + 22, y0 + 34, x0 + 62, y1 - 16], 0, 180, fill=col, width=3)
    d.arc([x1 - 26, y0 + 38, x1 - 8, y0 + 58], -90, 90, fill=col, width=3)
    d.line([x0 + 22, y1 - 10, x0 + 62, y1 - 10], fill=col, width=3)
    for sx in (x0 + 32, x0 + 44, x0 + 56):
        d.line([(sx, y0 + 28), (sx + 4, y0 + 20), (sx, y0 + 12)],
               fill=col, width=2)


def glyph_car(d, box, col):
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0 + 10, y0 + 34, x1 - 10, y1 - 22], radius=8,
                        outline=col, width=3)
    d.polygon([(x0 + 22, y0 + 34), (x0 + 30, y0 + 20), (x0 + 54, y0 + 20),
               (x1 - 22, y0 + 34)], outline=col, width=3)
    for wx in (x0 + 24, x1 - 24):
        d.ellipse([wx - 9, y1 - 24, wx + 9, y1 - 6], outline=col, width=3)
        d.ellipse([wx - 3, y1 - 18, wx + 3, y1 - 12], fill=col)


def glyph_scales(d, box, col):
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2
    d.line([cx, y0 + 10, cx, y1 - 8], fill=col, width=3)
    d.line([x0 + 12, y0 + 18, x1 - 12, y0 + 18], fill=col, width=3)
    for px in (x0 + 18, x1 - 18):
        d.line([px, y0 + 18, px - 10, y0 + 40], fill=col, width=2)
        d.line([px, y0 + 18, px + 10, y0 + 40], fill=col, width=2)
        d.arc([px - 11, y0 + 36, px + 11, y0 + 52], 0, 180, fill=col, width=3)
    d.line([cx - 12, y1 - 8, cx + 12, y1 - 8], fill=col, width=3)


def glyph_lock(d, box, col):
    x0, y0, x1, y1 = box
    d.arc([x0 + 26, y0 + 10, x1 - 26, y0 + 40], 180, 360, fill=col, width=4)
    d.rounded_rectangle([x0 + 18, y0 + 36, x1 - 18, y1 - 10], radius=6,
                        outline=col, width=3)
    d.ellipse([(x0 + x1) / 2 - 4, y0 + 48, (x0 + x1) / 2 + 4, y0 + 56],
              fill=RED)
    d.line([(x0 + x1) / 2, y0 + 56, (x0 + x1) / 2, y0 + 64], fill=RED, width=3)


def glyph_star(d, box, col):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    d.polygon(burst_points(cx, cy, 34, 14, 5, rot=-math.pi / 2),
              outline=col, width=3)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED)


GLYPHS = {
    "burst": glyph_burst, "building": glyph_building,
    "missile": glyph_missile, "teacup": glyph_teacup, "car": glyph_car,
    "scales": glyph_scales, "lock": glyph_lock, "star": glyph_star,
}


def draw_masthead(d, data):
    d.text((28, 18), data["masthead"], font=font(SERIF_B, 62), fill=INK)
    right = font(SANS_B, 17)
    d.text((996, 30), data["day"].upper(), font=right, fill=RED, anchor="ra")
    d.text((996, 54), data["date"].upper(), font=font(SANS_B, 17),
           fill=INK, anchor="ra")
    d.line([28, 104, 996, 104], fill=RED, width=4)
    d.text((512, 112), data["tagline"], font=font(SANS_B, 14), fill=GREY,
           anchor="ma")


def draw_lead(d, lead):
    d.rounded_rectangle([28, 136, 996, 392], radius=12, fill=INK)
    # pictogram: building + burst, cream line art
    glyph_building(d, (52, 168, 156, 268), CREAM)
    glyph_burst(d, (150, 250, 236, 336), RED)
    d.text((268, 158), lead["kicker"], font=font(SANS_B, 16), fill=RED)
    f, lines = fit_lines(d, lead["headline"], font(SANS_B, 40), 690, 2)
    y = 186
    for ln in lines:
        d.text((268, y), ln, font=f, fill=CREAM)
        y += f.size + 6
    y += 6
    for ln in wrap(d, lead["detail"], font(SANS, 18), 690):
        d.text((268, y), ln, font=font(SANS, 18), fill=(205, 198, 184))
        y += 24
    y += 8
    d.line([268, y, 968, y], fill=(90, 84, 74), width=1)
    y += 10
    d.text((268, y), lead["quote"], font=font(SERIF_I, 18),
           fill=(205, 198, 184))


def draw_channel(d, ch, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=CARD,
                        outline=INK, width=2)
    d.text((x + 16, y + 12), ch["num"], font=font(SANS_B, 15), fill=RED)
    d.text((x + 52, y + 14), ch["kicker"], font=font(SANS_B, 12), fill=GREY)
    d.line([x + 16, y + 36, x + w - 16, y + 36], fill=FAINT, width=1)
    GLYPHS[ch["glyph"]](d, (x + 14, y + 48, x + 98, y + 132), INK)
    tx = x + 110
    tw = w - 126
    f, lines = fit_lines(d, ch["headline"], font(SANS_B, 19), tw, 3)
    ly = y + 48
    for ln in lines:
        d.text((tx, ly), ln, font=f, fill=INK)
        ly += f.size + 3
    ly += 2
    for ln in wrap(d, ch["detail"], font(SANS, 14), tw)[:2]:
        d.text((tx, ly), ln, font=font(SANS, 14), fill=GREY)
        ly += 19


def main():
    with open(os.path.join(HERE, "news.json")) as fh:
        data = json.load(fh)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d, data)
    draw_lead(d, data["lead"])
    gx, gy = 28, 408
    cw, chh = 476, 174
    for i, ch in enumerate(data["channels"]):
        cx = gx + (i % 2) * (cw + 16)
        cy = gy + (i // 2) * (chh + 14)
        draw_channel(d, ch, cx, cy, cw, chh)
    d.text((512, 968), data["footer"], font=font(SANS, 13), fill=GREY,
           anchor="ma")
    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    print("saved", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
