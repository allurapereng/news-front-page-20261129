#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
THE WORLD IN ONE DAY — Sunday 29 November 2026.

Renders one 1024x1024 broadsheet front page of the day's world news to
entry.png.  Every scene on the page is drawn by this program with Pillow
primitives (flat modern style, one shared palette) — there are no image
assets and no network access.  The page is composed at 2x (2048x2048)
and downscaled once, which keeps small type clean.

Content lives in stories.json beside this file: 15 illustrated cards and
31 one-line briefs, each with its source.  The header's story / region /
field counts are computed from that data, never typed by hand.

Output: MAKEFUN_OUTPUT_DIR if set, else /output if it exists, else ".".
The render is deterministic: two runs write identical bytes.
"""

import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

SS = 2                      # supersample factor
W = 1024                    # page size in page units
MARGIN = 14

# ---------------------------------------------------------------- palette
CREAM = (247, 241, 227)
PAPER = (253, 250, 241)
INK = (20, 32, 56)
NAVY = (18, 38, 76)
NAVY2 = (27, 55, 105)
RED = (179, 49, 42)
RED_D = (142, 34, 29)
GOLD = (198, 148, 44)
GREY = (104, 110, 118)
LINE = (196, 186, 160)
CARD_LINE = (178, 168, 142)
SKY = (168, 205, 232)
SEA = (84, 142, 196)
LAND_COL = (216, 203, 164)
LAND_EDGE = (168, 152, 108)

BADGE_COLOURS = {
    "OFFICIAL": (30, 122, 70),
    "CONFIRMED": (36, 86, 166),
    "REPORTED": (168, 112, 22),
    "CLAIM": (179, 49, 42),
    "PARTIAL COUNT": (110, 84, 160),
}

FONT_DIR = "/usr/share/fonts/truetype"
_font_cache = {}


def font(size, bold=False, serif=False):
    """Page-unit size in, supersampled PIL font out (cached)."""
    key = (round(size * 2) / 2, bold, serif)
    if key in _font_cache:
        return _font_cache[key]
    px = max(4, int(round(size * SS)))
    tries = []
    if serif:
        tries = ["dejavu/DejaVuSerif-Bold.ttf",
                 "liberation/LiberationSerif-Bold.ttf"]
    elif bold:
        tries = ["liberation/LiberationSans-Bold.ttf",
                 "dejavu/DejaVuSans-Bold.ttf"]
    else:
        tries = ["liberation/LiberationSans-Regular.ttf",
                 "dejavu/DejaVuSans.ttf"]
    f = None
    for rel in tries:
        path = os.path.join(FONT_DIR, rel)
        if os.path.exists(path):
            f = ImageFont.truetype(path, px)
            break
    if f is None:
        f = ImageFont.load_default()
    _font_cache[key] = f
    return f


def S(v):
    return int(round(v * SS))


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt) / SS


def wrap(draw, s, fnt, width):
    """Greedy word wrap in page units; returns a list of lines."""
    words = s.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if text_w(draw, trial, fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, s, width, start_size, min_size, max_lines, bold=False):
    """Shrink the font until the wrapped text fits max_lines lines."""
    size = start_size
    while size > min_size:
        fnt = font(size, bold=bold)
        lines = wrap(draw, s, fnt, width)
        if len(lines) <= max_lines:
            return fnt, lines, size
        size -= 0.5
    fnt = font(min_size, bold=bold)
    return fnt, wrap(draw, s, fnt, width)[:max_lines], min_size


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for ln in lines:
        draw.text((S(x), S(y)), ln, font=fnt, fill=fill)
        y += leading
    return y


def chip(draw, x, y, label, colour, size=8.5):
    """A filled verification-badge chip; returns its width."""
    fnt = font(size, bold=True)
    w_ = text_w(draw, label, fnt) + 9
    draw.rounded_rectangle([S(x), S(y), S(x + w_), S(y + size + 6.5)],
                           radius=S(2.5), fill=colour)
    draw.text((S(x + 4.5), S(y + 2.6)), label, font=fnt, fill=(255, 255, 255))
    return w_


def num_badge(draw, x, y, n, r=8.5):
    draw.ellipse([S(x), S(y), S(x + 2 * r), S(y + 2 * r)], fill=RED)
    fnt = font(9.5, bold=True)
    s = str(n)
    tw_ = text_w(draw, s, fnt)
    draw.text((S(x + r - tw_ / 2), S(y + r - 5.4)), s, font=fnt,
              fill=(255, 255, 255))


# ---------------------------------------------------------------- scenes
# Each painter draws one card's scene on its own small RGB image, in local
# coordinates, flat shapes only.  Signature: f(w, h) -> Image.

def _canvas(w, h, bg):
    return Image.new("RGB", (int(S(w)), int(S(h))), bg)


def _d(img):
    return ImageDraw.Draw(img)


def sc_spain(w, h):
    """Hemicycle seat chart: 350 seats in four party colours."""
    img = _canvas(w, h, (238, 232, 210))
    d = _d(img)
    parties = [(134, (36, 86, 166)), (52, (91, 140, 62)),
               (48, (154, 163, 173)), (116, (192, 57, 43))]
    seats = []
    for count, col in parties:
        seats += [col] * count
    cx, cy = w / 2, h - 6
    rows = [(26, 62), (36, 84), (46, 106), (56, 128)]
    idx = 0
    total = sum(c for c, _ in parties)
    for radius, count in rows:
        for i in range(count):
            if idx >= total:
                break
            ang = math.pi * (i + 0.5) / count
            x = cx + radius * math.cos(ang)
            y = cy - radius * math.sin(ang) * 0.92
            col = seats[idx]
            d.ellipse([S(x - 2.6), S(y - 2.6), S(x + 2.6), S(y + 2.6)],
                      fill=col)
            idx += 1
    fnt = font(21, bold=True, serif=True)
    s = "186 / 350"
    tw_ = text_w(d, s, fnt)
    d.rectangle([S(cx - tw_ / 2 - 5), S(h - 33), S(cx + tw_ / 2 + 5),
                 S(h - 7)], fill=(238, 232, 210))
    d.text((S(cx - tw_ / 2), S(h - 31)), s, font=fnt, fill=INK)
    return img


def sc_hormuz(w, h):
    img = _canvas(w, h, SEA)
    d = _d(img)
    d.rectangle([0, 0, S(w), S(h * 0.30)], fill=(214, 196, 150))  # far shore
    d.rectangle([0, S(h * 0.30), S(w), S(h * 0.36)], fill=(238, 226, 188))
    # tanker hull + deck + bridge
    hx, hy = w * 0.16, h * 0.52
    d.polygon([(S(hx), S(hy)), (S(hx + w * 0.62), S(hy)),
               (S(hx + w * 0.55), S(hy + h * 0.20)),
               (S(hx + w * 0.07), S(hy + h * 0.20))], fill=(52, 58, 66))
    d.rectangle([S(hx + w * 0.06), S(hy - h * 0.10), S(hx + w * 0.52),
                 S(hy)], fill=(150, 60, 48))
    d.rectangle([S(hx + w * 0.47), S(hy - h * 0.24), S(hx + w * 0.55),
                 S(hy - h * 0.10)], fill=(228, 224, 214))
    # sea mines on dashed danger line
    for fx in (0.30, 0.55, 0.80):
        mx, my = w * fx, h * 0.86
        d.ellipse([S(mx - 5), S(my - 5), S(mx + 5), S(my + 5)], fill=INK)
        for a in range(0, 360, 60):
            r_ = math.radians(a)
            d.line([S(mx), S(my), S(mx + 7.5 * math.cos(r_)),
                    S(my + 7.5 * math.sin(r_))], fill=INK, width=S(1.4))
    for i in range(9):
        x0 = w * 0.06 + i * w * 0.105
        d.line([S(x0), S(h * 0.68), S(x0 + w * 0.05), S(h * 0.68)],
               fill=(255, 220, 120), width=S(2))
    return img


def sc_kyiv(w, h):
    img = _canvas(w, h, (26, 38, 66))
    d = _d(img)
    for (sx, sy, r_) in [(0.12, 0.2, 1.6), (0.3, 0.12, 1.2), (0.55, 0.22, 1.4),
                         (0.78, 0.1, 1.2), (0.9, 0.26, 1.6), (0.66, 0.34, 1.0)]:
        d.ellipse([S(w * sx - r_), S(h * sy - r_), S(w * sx + r_),
                   S(h * sy + r_)], fill=(240, 240, 220))
    # skyline
    for bx, bw_, bh in [(0.0, 0.14, 0.34), (0.15, 0.10, 0.24), (0.27, 0.13, 0.40),
                        (0.42, 0.09, 0.28), (0.53, 0.14, 0.36), (0.69, 0.10, 0.25),
                        (0.81, 0.12, 0.33), (0.94, 0.08, 0.27)]:
        d.rectangle([S(w * bx), S(h - h * bh), S(w * (bx + bw_)), S(h)],
                    fill=(14, 22, 40))
    for (wx, wy) in [(0.05, 0.78), (0.31, 0.68), (0.57, 0.72), (0.85, 0.7),
                     (0.2, 0.84), (0.72, 0.82)]:
        d.rectangle([S(w * wx), S(h * wy), S(w * wx + 3.4), S(h * wy + 4.4)],
                    fill=(255, 205, 90))
    # searchlight beams
    d.polygon([(S(w * 0.18), S(h)), (S(w * 0.44), S(h * 0.08)),
               (S(w * 0.52), S(h * 0.10)), (S(w * 0.30), S(h))],
              fill=(120, 150, 190))
    d.polygon([(S(w * 0.86), S(h)), (S(w * 0.60), S(h * 0.16)),
               (S(w * 0.66), S(h * 0.22)), (S(w * 0.94), S(h))],
              fill=(110, 140, 180))
    # drones
    for (dx, dy, s_) in [(0.36, 0.30, 1.0), (0.58, 0.20, 0.8), (0.72, 0.38, 0.9)]:
        cx, cy = w * dx, h * dy
        d.polygon([(S(cx - 9 * s_), S(cy)), (S(cx + 9 * s_), S(cy)),
                   (S(cx), S(cy + 5 * s_))], fill=(10, 12, 16))
        d.line([S(cx - 11 * s_), S(cy - 3 * s_), S(cx + 11 * s_),
                S(cy - 3 * s_)], fill=(10, 12, 16), width=S(1.6))
    return img


def sc_capsule(w, h):
    img = _canvas(w, h, SKY)
    d = _d(img)
    d.ellipse([S(w * 0.78), S(h * 0.08), S(w * 0.78 + 20), S(h * 0.08 + 20)],
              fill=(250, 214, 110))  # sun
    d.rectangle([0, S(h * 0.74), S(w), S(h)], fill=(206, 178, 128))  # steppe
    d.rectangle([0, S(h * 0.70), S(w), S(h * 0.74)], fill=(188, 158, 104))
    cx, cy = w * 0.44, h * 0.46
    # parachute canopy + lines
    d.pieslice([S(cx - 26), S(cy - 40), S(cx + 26), S(cy + 4)], 180, 360,
               fill=(216, 84, 52))
    d.pieslice([S(cx - 26), S(cy - 40), S(cx + 26), S(cy + 4)], 180, 360,
               outline=(160, 52, 34), width=S(1.4))
    for lx in (-22, -7, 7, 22):
        d.line([S(cx + lx), S(cy - 18), S(cx), S(cy + 8)], fill=(90, 80, 70),
               width=S(1.1))
    # capsule cone
    d.polygon([(S(cx - 11), S(cy + 8)), (S(cx + 11), S(cy + 8)),
               (S(cx + 7), S(cy + 26)), (S(cx - 7), S(cy + 26))],
              fill=(232, 228, 220), outline=(120, 116, 108))
    d.rectangle([S(cx - 7), S(cy + 22), S(cx + 7), S(cy + 26)],
                fill=(70, 74, 82))
    return img


def sc_swiss(w, h):
    img = _canvas(w, h, (240, 236, 222))
    d = _d(img)
    # ballot box
    bx, by, bw_, bh = w * 0.30, h * 0.46, w * 0.42, h * 0.44
    d.rectangle([S(bx), S(by), S(bx + bw_), S(by + bh)], fill=(52, 62, 78))
    d.rectangle([S(bx + bw_ * 0.32), S(by + 3), S(bx + bw_ * 0.68),
                 S(by + 7)], fill=(20, 24, 30))
    # paper going in
    d.polygon([(S(w * 0.44), S(h * 0.10)), (S(w * 0.60), S(h * 0.16)),
               (S(w * 0.55), S(h * 0.44)), (S(w * 0.40), S(h * 0.38))],
              fill=(255, 255, 252), outline=(170, 165, 150))
    # swiss cross on the paper
    ccx, ccy = w * 0.50, h * 0.26
    d.rectangle([S(ccx - 3), S(ccy - 8), S(ccx + 3), S(ccy + 8)], fill=RED)
    d.rectangle([S(ccx - 8), S(ccy - 3), S(ccx + 8), S(ccy + 3)], fill=RED)
    # green check
    d.line([S(w * 0.76), S(h * 0.62), S(w * 0.83), S(h * 0.74)],
           fill=(30, 140, 76), width=S(4))
    d.line([S(w * 0.83), S(h * 0.74), S(w * 0.95), S(h * 0.44)],
           fill=(30, 140, 76), width=S(4))
    fnt = font(13, bold=True)
    d.text((S(w * 0.72), S(h * 0.16)), "54.3%", font=fnt, fill=(30, 122, 70))
    return img


def sc_jerusalem(w, h):
    img = _canvas(w, h, (240, 222, 186))
    d = _d(img)
    d.rectangle([0, S(h * 0.72), S(w), S(h)], fill=(196, 170, 120))
    # skyline blocks
    for bx, bw_, bh in [(0.02, 0.16, 0.30), (0.66, 0.15, 0.34), (0.83, 0.15, 0.26),
                        (0.20, 0.10, 0.20), (0.55, 0.09, 0.22)]:
        d.rectangle([S(w * bx), S(h * 0.72 - h * bh), S(w * (bx + bw_)),
                     S(h * 0.72)], fill=(214, 192, 146))
    # dome
    cx = w * 0.42
    d.pieslice([S(cx - 24), S(h * 0.30), S(cx + 24), S(h * 0.66)], 180, 360,
               fill=(196, 158, 62))
    d.rectangle([S(cx - 24), S(h * 0.48), S(cx + 24), S(h * 0.72)],
                fill=(222, 204, 160))
    d.rectangle([S(cx - 2), S(h * 0.20), S(cx + 2), S(h * 0.32)],
                fill=(150, 118, 44))
    d.ellipse([S(cx - 3.4), S(h * 0.16), S(cx + 3.4), S(h * 0.16 + 6.8)],
              fill=(150, 118, 44))
    # shield marker
    sx, sy = w * 0.80, h * 0.14
    d.polygon([(S(sx), S(sy)), (S(sx + 18), S(sy + 4)), (S(sx + 18), S(sy + 16)),
               (S(sx + 9), S(sy + 25)), (S(sx), S(sy + 16))], fill=NAVY2)
    return img


def sc_trucks(w, h):
    img = _canvas(w, h, (226, 208, 178))
    d = _d(img)
    # mountains
    d.polygon([(0, S(h * 0.62)), (S(w * 0.24), S(h * 0.18)), (S(w * 0.44),
               S(h * 0.62))], fill=(168, 148, 118))
    d.polygon([(S(w * 0.36), S(h * 0.62)), (S(w * 0.62), S(h * 0.10)),
               (S(w * 0.88), S(h * 0.62))], fill=(188, 166, 130))
    d.polygon([(S(w * 0.70), S(h * 0.62)), (S(w * 0.90), S(h * 0.28)),
               (S(w), S(h * 0.62))], fill=(172, 152, 120))
    d.rectangle([0, S(h * 0.62), S(w), S(h)], fill=(198, 172, 128))
    d.rectangle([0, S(h * 0.78), S(w), S(h * 0.86)], fill=(120, 104, 84))
    for tx in (0.16, 0.55):
        x0, y0 = w * tx, h * 0.665
        d.rectangle([S(x0), S(y0), S(x0 + w * 0.20), S(y0 + h * 0.13)],
                    fill=(88, 96, 108))
        d.rectangle([S(x0 + w * 0.20), S(y0 + h * 0.03), S(x0 + w * 0.27),
                     S(y0 + h * 0.13)], fill=(64, 72, 84))
        for wx in (0.035, 0.20):
            d.ellipse([S(x0 + w * wx), S(y0 + h * 0.115), S(x0 + w * wx + 10),
                       S(y0 + h * 0.115 + 10)], fill=(30, 32, 36))
    return img


def sc_drone_village(w, h):
    img = _canvas(w, h, (232, 214, 182))
    d = _d(img)
    d.rectangle([0, S(h * 0.68), S(w), S(h)], fill=(200, 172, 124))
    # huts
    for hx, hs in [(0.08, 1.0), (0.30, 0.8), (0.60, 0.9), (0.80, 0.75)]:
        x0, y0 = w * hx, h * 0.68
        d.rectangle([S(x0), S(y0 - 13 * hs), S(x0 + 22 * hs), S(y0)],
                    fill=(178, 148, 104))
        d.polygon([(S(x0 - 3 * hs), S(y0 - 13 * hs)), (S(x0 + 11 * hs),
                    S(y0 - 25 * hs)), (S(x0 + 25 * hs), S(y0 - 13 * hs))],
                  fill=(120, 88, 54))
    # smoke column
    for i, (sx, sy, r_) in enumerate([(0.47, 0.60, 6), (0.49, 0.48, 8),
                                      (0.52, 0.35, 11), (0.56, 0.22, 14)]):
        d.ellipse([S(w * sx - r_), S(h * sy - r_), S(w * sx + r_),
                   S(h * sy + r_)], fill=(120, 116, 110))
    # drone top right
    cx, cy = w * 0.78, h * 0.18
    d.polygon([(S(cx - 12), S(cy)), (S(cx + 12), S(cy)), (S(cx), S(cy + 7))],
              fill=(40, 42, 48))
    d.line([S(cx - 15), S(cy - 4), S(cx + 15), S(cy - 4)], fill=(40, 42, 48),
           width=S(2))
    return img


def sc_boats(w, h):
    img = _canvas(w, h, SEA)
    d = _d(img)
    d.polygon([(0, S(h)), (0, S(h * 0.60)), (S(w * 0.30), S(h * 0.52)),
               (S(w * 0.52), S(h * 0.66)), (S(w * 0.52), S(h))],
              fill=(206, 188, 142))  # island shore
    for bx, by, s_ in [(0.58, 0.34, 1.0), (0.74, 0.52, 0.8), (0.44, 0.20, 0.66)]:
        x0, y0 = w * bx, h * by
        d.polygon([(S(x0), S(y0)), (S(x0 + 34 * s_), S(y0)),
                   (S(x0 + 28 * s_), S(y0 + 8 * s_)), (S(x0 + 6 * s_),
                    S(y0 + 8 * s_))], fill=(240, 240, 236))
        d.rectangle([S(x0 + 12 * s_), S(y0 - 6 * s_), S(x0 + 22 * s_), S(y0)],
                    fill=(200, 84, 52))
        for px in (8, 15, 22):
            d.ellipse([S(x0 + px * s_ - 2), S(y0 - 3 * s_), S(x0 + px * s_ + 2),
                       S(y0 + 1 * s_)], fill=(52, 62, 78))
    d.line([S(w * 0.55), S(h * 0.82), S(w * 0.95), S(h * 0.82)],
           fill=(255, 255, 255), width=S(1.2))
    return img


def sc_bridge(w, h):
    img = _canvas(w, h, (196, 216, 226))
    d = _d(img)
    d.rectangle([0, S(h * 0.62), S(w), S(h)], fill=(110, 148, 178))  # river
    # towers + deck
    for tx in (0.30, 0.66):
        d.rectangle([S(w * tx), S(h * 0.14), S(w * tx + 6), S(h * 0.62)],
                    fill=(96, 104, 116))
    d.rectangle([0, S(h * 0.56), S(w), S(h * 0.62)], fill=(70, 78, 90))
    for tx in (0.30, 0.66):
        for fx in (0.04, 0.16, 0.80, 0.92):
            d.line([S(w * tx + 3), S(h * 0.16), S(w * fx), S(h * 0.57)],
                   fill=(120, 128, 140), width=S(1.1))
    # crowd dots on the deck
    for i in range(16):
        x0 = w * (0.05 + 0.056 * i)
        d.ellipse([S(x0), S(h * 0.50), S(x0 + 4.6), S(h * 0.50 + 4.6)],
                  fill=(179, 49, 42) if i % 3 else (36, 86, 166))
    return img


def sc_tennis(w, h):
    img = _canvas(w, h, (74, 128, 92))
    d = _d(img)
    d.rectangle([S(w * 0.10), S(h * 0.10), S(w * 0.90), S(h * 0.90)],
                fill=(196, 108, 62), outline=(240, 240, 235), width=S(2))
    d.rectangle([S(w * 0.10), S(h * 0.10), S(w * 0.90), S(h * 0.90)],
                outline=(240, 240, 235), width=S(2))
    d.line([S(w * 0.50), S(h * 0.10), S(w * 0.50), S(h * 0.90)],
           fill=(30, 30, 34), width=S(3))
    d.line([S(w * 0.24), S(h * 0.10), S(w * 0.24), S(h * 0.90)],
           fill=(240, 240, 235), width=S(1.4))
    d.line([S(w * 0.76), S(h * 0.10), S(w * 0.76), S(h * 0.90)],
           fill=(240, 240, 235), width=S(1.4))
    d.line([S(w * 0.24), S(h * 0.50), S(w * 0.76), S(h * 0.50)],
           fill=(240, 240, 235), width=S(1.4))
    d.ellipse([S(w * 0.63), S(h * 0.30), S(w * 0.63 + 7), S(h * 0.30 + 7)],
              fill=(214, 230, 84))
    return img


def sc_quito(w, h):
    img = _canvas(w, h, (206, 222, 234))
    d = _d(img)
    d.polygon([(0, S(h * 0.55)), (S(w * 0.22), S(h * 0.22)), (S(w * 0.45),
               S(h * 0.55))], fill=(150, 164, 150))
    d.polygon([(S(w * 0.34), S(h * 0.55)), (S(w * 0.62), S(h * 0.12)),
               (S(w * 0.90), S(h * 0.55))], fill=(132, 150, 138))
    d.polygon([(S(w * 0.56), S(h * 0.19)), (S(w * 0.62), S(h * 0.12)),
               (S(w * 0.68), S(h * 0.19))], fill=(250, 250, 248))
    d.rectangle([0, S(h * 0.55), S(w), S(h)], fill=(188, 178, 152))
    for bx, bw_, bh in [(0.06, 0.10, 0.26), (0.19, 0.08, 0.36), (0.30, 0.11, 0.22),
                        (0.45, 0.09, 0.32), (0.58, 0.10, 0.24), (0.72, 0.08, 0.34),
                        (0.84, 0.11, 0.26)]:
        d.rectangle([S(w * bx), S(h - h * bh), S(w * (bx + bw_)), S(h)],
                    fill=(226, 220, 204), outline=(170, 160, 138))
    # poll bars bottom-left
    for i, (frac, col) in enumerate([(0.40, RED), (0.28, NAVY2),
                                     (0.18, (154, 163, 173))]):
        y0 = h * (0.70 + 0.10 * i)
        d.rectangle([S(w * 0.05), S(y0), S(w * (0.05 + 0.30 * frac / 0.40)),
                     S(y0 + 4.6)], fill=col)
    return img


def sc_rocket(w, h):
    img = _canvas(w, h, (150, 190, 224))
    d = _d(img)
    d.rectangle([0, S(h * 0.84), S(w), S(h)], fill=(120, 130, 120))
    # gantry
    gx = w * 0.30
    d.rectangle([S(gx), S(h * 0.16), S(gx + 7), S(h * 0.84)], fill=(90, 96, 106))
    for i in range(5):
        y0 = h * (0.20 + 0.13 * i)
        d.line([S(gx), S(y0), S(gx + 16), S(y0 + h * 0.10)], fill=(90, 96, 106),
               width=S(1.4))
    d.line([S(gx + 7), S(h * 0.30), S(w * 0.47), S(h * 0.30)],
           fill=(90, 96, 106), width=S(2.4))
    # rocket body
    rx = w * 0.47
    d.rectangle([S(rx), S(h * 0.26), S(rx + 15), S(h * 0.78)], fill=(244, 244, 240))
    d.polygon([(S(rx), S(h * 0.26)), (S(rx + 15), S(h * 0.26)),
               (S(rx + 7.5), S(h * 0.10))], fill=(244, 244, 240))
    d.rectangle([S(rx), S(h * 0.40), S(rx + 15), S(h * 0.45)], fill=RED)
    d.polygon([(S(rx - 5), S(h * 0.78)), (S(rx), S(h * 0.66)), (S(rx),
                S(h * 0.78))], fill=(70, 76, 86))
    d.polygon([(S(rx + 15), S(h * 0.78)), (S(rx + 20), S(h * 0.78)),
               (S(rx + 15), S(h * 0.66))], fill=(70, 76, 86))
    # flame + smoke
    d.polygon([(S(rx + 2), S(h * 0.78)), (S(rx + 13), S(h * 0.78)),
               (S(rx + 7.5), S(h * 0.97))], fill=(248, 166, 52))
    for (sx, sy, r_) in [(0.40, 0.90, 9), (0.55, 0.93, 12), (0.68, 0.90, 8),
                         (0.30, 0.94, 7)]:
        d.ellipse([S(w * sx - r_), S(h * sy - r_ * 0.6), S(w * sx + r_),
                   S(h * sy + r_ * 0.6)], fill=(238, 238, 236))
    return img


def sc_medal(w, h):
    img = _canvas(w, h, (196, 216, 230))
    d = _d(img)
    # harbour bridge arc
    d.arc([S(w * 0.04), S(h * 0.30), S(w * 0.96), S(h * 1.05)], 180, 360,
          fill=(90, 100, 112), width=S(3.4))
    d.rectangle([0, S(h * 0.665), S(w), S(h * 0.70)], fill=(90, 100, 112))
    for fx in (0.18, 0.36, 0.54, 0.72):
        d.line([S(w * fx), S(h * (0.665 - 0.16 * (1 - abs(fx - 0.45) * 1.4))),
                S(w * fx), S(h * 0.665)], fill=(90, 100, 112), width=S(1.4))
    d.rectangle([0, S(h * 0.70), S(w), S(h)], fill=(104, 152, 196))
    # ribbon + cross of valour
    cx = w * 0.50
    d.polygon([(S(cx - 13), S(h * 0.06)), (S(cx - 4), S(h * 0.06)),
               (S(cx - 1), S(h * 0.34)), (S(cx - 9), S(h * 0.36))],
              fill=(140, 32, 40))
    d.polygon([(S(cx + 13), S(h * 0.06)), (S(cx + 4), S(h * 0.06)),
               (S(cx + 1), S(h * 0.34)), (S(cx + 9), S(h * 0.36))],
              fill=(168, 40, 48))
    cy = h * 0.47
    d.rectangle([S(cx - 4.6), S(cy - 15), S(cx + 4.6), S(cy + 15)],
                fill=(206, 172, 84), outline=(150, 118, 44))
    d.rectangle([S(cx - 15), S(cy - 4.6), S(cx + 15), S(cy + 4.6)],
                fill=(206, 172, 84), outline=(150, 118, 44))
    d.ellipse([S(cx - 4.6), S(cy - 4.6), S(cx + 4.6), S(cy + 4.6)],
              fill=(250, 240, 200))
    return img


def sc_f1(w, h):
    img = _canvas(w, h, (58, 62, 72))
    d = _d(img)
    d.rectangle([0, S(h * 0.66), S(w), S(h)], fill=(44, 47, 55))  # track
    for i in range(7):
        x0 = w * (0.03 + 0.145 * i)
        d.rectangle([S(x0), S(h * 0.815), S(x0 + w * 0.07), S(h * 0.85)],
                    fill=(240, 240, 235))
    # car, side view
    y0 = h * 0.60
    d.polygon([(S(w * 0.14), S(y0)), (S(w * 0.30), S(y0 - h * 0.10)),
               (S(w * 0.52), S(y0 - h * 0.10)), (S(w * 0.66), S(y0)),
               (S(w * 0.86), S(y0)), (S(w * 0.88), S(y0 + h * 0.09)),
               (S(w * 0.14), S(y0 + h * 0.09))], fill=(198, 52, 44))
    d.polygon([(S(w * 0.40), S(y0 - h * 0.10)), (S(w * 0.50), S(y0 - h * 0.22)),
               (S(w * 0.60), S(y0 - h * 0.10))], fill=(240, 240, 238))
    d.rectangle([S(w * 0.82), S(y0 - h * 0.16), S(w * 0.86), S(y0 + h * 0.02)],
                fill=(30, 32, 38))  # rear wing
    d.rectangle([S(w * 0.10), S(y0 + h * 0.02), S(w * 0.20), S(y0 + h * 0.07)],
                fill=(30, 32, 38))  # front wing
    for wx in (0.24, 0.74):
        d.ellipse([S(w * wx), S(y0 + h * 0.05), S(w * wx + 17),
                   S(y0 + h * 0.05 + 17)], fill=(16, 17, 20))
        d.ellipse([S(w * wx + 5), S(y0 + h * 0.05 + 5), S(w * wx + 12),
                   S(y0 + h * 0.05 + 12)], fill=(150, 154, 160))
    # chequered flag
    fx, fy = w * 0.90, h * 0.08
    d.line([S(fx), S(fy), S(fx), S(fy + h * 0.34)], fill=(220, 220, 215),
           width=S(2))
    for r_ in range(3):
        for c_ in range(4):
            if (r_ + c_) % 2 == 0:
                d.rectangle([S(fx + 2 + c_ * 5.4), S(fy + r_ * 5.4),
                             S(fx + 2 + (c_ + 1) * 5.4),
                             S(fy + (r_ + 1) * 5.4)], fill=(235, 235, 230))
    return img


SCENES = {
    1: sc_spain, 2: sc_hormuz, 3: sc_kyiv, 4: sc_capsule, 5: sc_swiss,
    6: sc_jerusalem, 7: sc_trucks, 8: sc_drone_village, 9: sc_boats,
    10: sc_bridge, 11: sc_tennis, 12: sc_quito, 13: sc_rocket,
    14: sc_medal, 15: sc_f1,
}

# ---------------------------------------------------------------- copy
DATE_LINE = "Sunday 29 November 2026"
DECK = ("Spain swings right, Iran claims three tankers hit mines in "
        "Hormuz, Zelensky offers a front-line ceasefire — and Pakistan's "
        "first astronaut comes home")
TICKER = ["Spain's right wins power",
          "Iran claims tankers mined in Hormuz",
          "Zelensky offers front-line ceasefire",
          "Italy keep the Davis Cup"]
NUMBERS = [
    ("186 of 350", "seats won by Spain's right bloc"),
    ("3 tankers", "hit mines in Hormuz, Iran claims"),
    ("140 drones", "at Ukraine; 101 downed, Kyiv says"),
    ("11 miners", "shot dead in Balochistan, Pakistan"),
    ("5,280", "US flights delayed by storms"),
    ("4th in a row", "Davis Cup title for Italy"),
]
TIMELINE = [
    (11.0, "11:00", "Swiss polls shut"),
    (13.0, "13:00", "OPEC+ talks open"),
    (15.78, "15:47", "Cygnus lifts off"),
    (19.0, "19:00", "Spain's polls close"),
    (21.35, "21:21", "Shenzhou lands"),
    (22.0, "≈22:00", "Italy win Davis Cup"),
]
DATE_CHECK = ("Not Sunday's news — Sat 28: Taiwan local elections · "
              "Victoria votes · Kunar blast · Myanmar air strikes · "
              "Los Angeles quake · Copa Libertadores final · Falklands "
              "ruling · Johannesburg mayor vote.  Mon 30: Duterte's ICC "
              "trial · Spain's new government.")
LEGEND = ("OFFICIAL = an authority's word · CONFIRMED = 2+ outlets · "
          "REPORTED = witnesses or one outlet · CLAIM = one side, "
          "unverified.  All scenes are drawings, not photographs. "
          "Sources are named beside each story.")

# ------------------------------------------------------------- world map
# Simplified continent outlines in (lon, lat), drawn from general
# geographic knowledge; stylised, not a survey map.
LAND = [
    # North America
    [(-165, 68), (-150, 70), (-135, 69), (-125, 71), (-110, 68), (-95, 69),
     (-88, 66), (-84, 60), (-80, 62), (-78, 58), (-85, 54), (-90, 50),
     (-93, 46), (-88, 44), (-82, 42), (-76, 40), (-74, 36), (-77, 32),
     (-80, 28), (-81, 25), (-83, 28), (-86, 30), (-90, 29), (-95, 28),
     (-97, 24), (-95, 19), (-92, 15), (-88, 14), (-84, 11), (-80, 9),
     (-83, 14), (-88, 17), (-91, 19), (-95, 17), (-100, 18), (-105, 22),
     (-109, 27), (-113, 31), (-118, 34), (-122, 38), (-124, 45),
     (-130, 54), (-142, 60), (-155, 59), (-163, 62)],
    # Greenland
    [(-45, 60), (-38, 64), (-30, 68), (-22, 70), (-26, 76), (-38, 79),
     (-52, 76), (-55, 70), (-52, 63)],
    # South America
    [(-79, 9), (-74, 11), (-67, 11), (-61, 9), (-54, 6), (-50, 1),
     (-46, -3), (-40, -5), (-36, -8), (-38, -14), (-40, -20), (-44, -24),
     (-50, -29), (-55, -34), (-60, -38), (-63, -42), (-66, -47),
     (-68, -52), (-71, -54), (-73, -48), (-73, -40), (-72, -32),
     (-70, -22), (-70, -18), (-76, -14), (-80, -7), (-81, -3), (-79, 2),
     (-77, 6)],
    # Africa
    [(-6, 35), (2, 36), (10, 37), (12, 33), (20, 32), (28, 31), (32, 30),
     (35, 26), (38, 21), (40, 16), (43, 12), (48, 11), (51, 10), (47, 4),
     (42, -2), (40, -9), (39, -16), (36, -22), (34, -27), (30, -31),
     (25, -34), (19, -34), (16, -30), (14, -23), (12, -16), (13, -9),
     (10, -3), (9, 2), (6, 4), (-1, 5), (-6, 5), (-11, 7), (-15, 11),
     (-17, 15), (-16, 21), (-14, 27), (-10, 31)],
    # Madagascar
    [(44, -16), (48, -14), (50, -18), (48, -23), (45, -25), (43, -20),
     (44, -16)],
    # Eurasia west + Arabia + India
    [(-10, 36), (-9, 43), (-3, 44), (-1, 47), (-4, 49), (1, 51), (5, 53),
     (8, 55), (10, 58), (13, 56), (19, 56), (22, 55), (24, 59), (22, 62),
     (26, 64), (30, 68), (38, 66), (48, 67), (58, 69), (70, 71), (82, 72),
     (95, 73), (108, 74), (120, 73), (132, 72), (145, 72), (158, 70),
     (170, 68), (179, 65), (176, 61), (168, 60), (160, 56), (156, 51),
     (150, 48), (144, 45), (141, 42), (139, 38), (136, 35), (131, 33),
     (127, 34), (123, 32), (121, 28), (118, 25), (113, 22), (109, 19),
     (107, 12), (106, 8), (104, 5), (101, 8), (99, 13), (97, 16),
     (94, 17), (91, 20), (89, 22), (86, 20), (83, 17), (80, 14),
     (78, 8), (76, 10), (73, 15), (70, 21), (67, 24), (63, 25),
     (59, 26), (56, 27), (52, 26), (50, 27), (49, 29), (51, 25),
     (54, 22), (57, 19), (59, 16), (56, 13), (51, 13), (45, 12),
     (42, 15), (39, 20), (37, 25), (35, 29), (34, 31), (36, 36),
     (33, 36), (30, 36), (27, 37), (23, 37), (20, 39), (17, 40),
     (14, 42), (11, 44), (8, 44), (5, 43), (3, 42), (0, 39), (-2, 37)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 55), (-7, 57), (-4, 58), (-2, 56), (-1, 53),
     (-2, 51)],
    # Indonesia arcs
    [(96, 5), (100, 1), (104, -3), (107, -6), (113, -7), (119, -8),
     (125, -9), (132, -8), (138, -6), (142, -5), (141, -2), (134, -3),
     (126, -4), (118, -5), (110, -5), (104, -4), (98, 2), (96, 5)],
    # Borneo
    [(110, 2), (114, 4), (118, 2), (119, -2), (115, -3), (111, -2),
     (109, 0), (110, 2)],
    # Japan
    [(130, 31), (134, 34), (138, 35), (141, 37), (142, 41), (143, 44),
     (140, 42), (137, 36), (132, 33), (130, 31)],
    # Australia
    [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33), (130, -32),
     (134, -33), (137, -35), (139, -37), (144, -38), (147, -38), (150, -37),
     (153, -31), (153, -26), (151, -22), (149, -19), (146, -18), (144, -14),
     (142, -11), (141, -15), (140, -18), (139, -20), (136, -15), (135, -12),
     (132, -11), (129, -14), (126, -14), (122, -17), (118, -20),
     (114, -21), (113, -22)],
    # New Zealand
    [(167, -46), (171, -44), (174, -42), (176, -39), (178, -37), (176, -40),
     (174, -41), (171, -43), (168, -46)],
]

LON0, LON1 = -170, 192
LAT0, LAT1 = 84, -58


def project(lon, lat, x, y, w, h):
    px = x + (lon - LON0) / (LON1 - LON0) * w
    py = y + (LAT0 - lat) / (LAT0 - LAT1) * h
    return px, py


def draw_map(draw, img, x, y, w, h, cards, briefs):
    dmap = Image.new("RGB", (int(S(w)), int(S(h))), (232, 226, 206))
    dm = ImageDraw.Draw(dmap)
    for poly in LAND:
        pts = []
        for lon, lat in poly:
            px, py = project(lon, lat, 0, 0, w, h)
            pts.append((S(px), S(py)))
        dm.polygon(pts, fill=LAND_COL, outline=LAND_EDGE)
    for b in briefs:
        px, py = project(b["lon"], b["lat"], 0, 0, w, h)
        dm.ellipse([S(px - 1.7), S(py - 1.7), S(px + 1.7), S(py + 1.7)],
                   fill=(90, 96, 108))
    for c in cards:
        px, py = project(c["lon"], c["lat"], 0, 0, w, h)
        r = 6.6
        dm.ellipse([S(px - r), S(py - r), S(px + r), S(py + r)], fill=RED,
                   outline=(255, 255, 255), width=S(1.1))
        fnt = font(7.8, bold=True)
        s = str(c["n"])
        tw_ = dm.textlength(s, font=fnt) / SS
        dm.text((S(px - tw_ / 2), S(py - 4.5)), s, font=fnt,
                fill=(255, 255, 255))
    img.paste(dmap, (int(S(x)), int(S(y))))
    draw.rectangle([S(x), S(y), S(x + w), S(y + h)], outline=CARD_LINE,
                   width=S(1))


# ------------------------------------------------------------- components
def card_frame(draw, x, y, w, h):
    draw.rectangle([S(x), S(y), S(x + w), S(y + h)], fill=PAPER,
                   outline=CARD_LINE, width=S(1))


def place_line(draw, card, x, y, size=9.5):
    fnt = font(size, bold=True)
    s = "%s · %s" % (card["place"], card["topic"])
    draw.text((S(x), S(y)), s, font=fnt, fill=RED_D)


def source_line(draw, card, x, y, w):
    fnt = font(7.8)
    s = card["source"]
    while text_w(draw, s, fnt) > w and len(s) > 8:
        s = s[:-2].rstrip(" ·,") + "…"
    draw.text((S(x), S(y)), s.upper(), font=fnt, fill=GREY)


def portrait_card(img, draw, card, x, y, w, h, scene_h=52, detail_lines=4):
    card_frame(draw, x, y, w, h)
    sh = scene_h
    # badge width first so the chip can be right-aligned cleanly
    bfnt = font(8.5, bold=True)
    bw_ = text_w(draw, card["badge"], bfnt) + 9
    scene = SCENES[card["n"]](w - 2, sh)
    img.paste(scene, (int(S(x + 1)), int(S(y + 1))))
    draw.rectangle([S(x + 1), S(y + 1), S(x + w - 1), S(y + 1 + sh)],
                   outline=CARD_LINE, width=S(1))
    num_badge(draw, x + 5, y + 5, card["n"])
    chip(draw, x + w - 5 - bw_, y + 5, card["badge"],
         BADGE_COLOURS[card["badge"]])
    if card.get("badge2"):
        chip(draw, x + 5, y + 1 + sh - 15, card["badge2"],
             BADGE_COLOURS[card["badge2"]], size=7.5)
    tx = x + 7
    tw_ = w - 14
    yy = y + 1 + sh + 5
    place_line(draw, card, tx, yy)
    yy += 13
    hfnt, hlines, _ = fit_lines(draw, card["headline"], tw_, 12.5, 10.5, 3,
                                bold=True)
    yy = draw_lines(draw, hlines, tx, yy, hfnt, INK, 13.5)
    yy += 1.5
    dfnt, dlines, _ = fit_lines(draw, card["detail"], tw_, 9.4, 7.8,
                                detail_lines)
    draw_lines(draw, dlines, tx, yy, dfnt, (52, 56, 64), 10.8)
    source_line(draw, card, tx, y + h - 11.5, tw_)


def wide_card(img, draw, card, x, y, w, h):
    """Horizontal card: scene on the left, text on the right."""
    card_frame(draw, x, y, w, h)
    sw = 104
    scene = SCENES[card["n"]](sw, h - 2)
    img.paste(scene, (int(S(x + 1)), int(S(y + 1))))
    draw.rectangle([S(x + 1), S(y + 1), S(x + 1 + sw), S(y + h - 1)],
                   outline=CARD_LINE, width=S(1))
    num_badge(draw, x + 5, y + 5, card["n"])
    bfnt = font(8.5, bold=True)
    bw_ = text_w(draw, card["badge"], bfnt) + 9
    chip(draw, x + 1 + sw - 5 - bw_, y + 5, card["badge"],
         BADGE_COLOURS[card["badge"]])
    tx = x + sw + 9
    tw_ = w - sw - 16
    yy = y + 6
    place_line(draw, card, tx, yy)
    yy += 13.5
    hfnt, hlines, _ = fit_lines(draw, card["headline"], tw_, 13, 11, 2,
                                bold=True)
    yy = draw_lines(draw, hlines, tx, yy, hfnt, INK, 14.5)
    yy += 1
    dfnt, dlines, _ = fit_lines(draw, card["detail"], tw_, 9.2, 8.2, 3)
    draw_lines(draw, dlines, tx, yy, dfnt, (52, 56, 64), 10.2)
    source_line(draw, card, tx, y + h - 10.5, tw_)


def hero_card(img, draw, card, x, y, w, h):
    card_frame(draw, x, y, w, h)
    bfnt = font(8.5, bold=True)
    bw_ = text_w(draw, card["badge"], bfnt) + 9
    num_badge(draw, x + 7, y + 7, card["n"])
    place_line(draw, card, x + 30, y + 8.5, size=10.5)
    chip(draw, x + w - 7 - bw_, y + 6, card["badge"],
         BADGE_COLOURS[card["badge"]])
    hfnt, hlines, _ = fit_lines(draw, card["headline"], w - 20, 18.5, 15, 2,
                                bold=True)
    yy = draw_lines(draw, hlines, x + 10, y + 23, hfnt, INK, 21)
    wfnt = font(9.2, bold=True)
    draw.text((S(x + 10), S(yy + 1)), card["why"], font=wfnt, fill=RED_D)
    # left: hemicycle scene
    scw, sch = 196, 84
    scene = sc_spain(scw, sch)
    img.paste(scene, (int(S(x + 10)), int(S(y + h - sch - 8))))
    draw.rectangle([S(x + 10), S(y + h - sch - 8), S(x + 10 + scw),
                    S(y + h - 8)], outline=CARD_LINE, width=S(1))
    # right: seat bar + legend grid + detail + source
    rx = x + 10 + scw + 12
    rw = x + w - 10 - rx
    by = y + h - sch - 2
    total = sum(n for _, n, _ in card["seats"])
    bx = rx
    for name, n, col in card["seats"]:
        seg = rw * n / total
        draw.rectangle([S(bx), S(by), S(bx + seg), S(by + 14)], fill=col)
        bx += seg
    mx = rx + rw * 176 / total
    draw.line([S(mx), S(by - 3), S(mx), S(by + 17)], fill=INK, width=S(1.6))
    lfnt = font(8.4, bold=True)
    positions = [(rx, by + 19), (rx + rw / 2, by + 19),
                 (rx, by + 30), (rx + rw / 2, by + 30)]
    for (name, n, col), (lx, ly) in zip(card["seats"], positions):
        s = "%s %d" % (name, n)
        draw.rectangle([S(lx), S(ly + 1), S(lx + 6), S(ly + 7)], fill=col)
        draw.text((S(lx + 8.5), S(ly)), s, font=lfnt, fill=INK)
    dy = by + 41
    dfnt, dlines, _ = fit_lines(draw, card["detail"], rw, 9.6, 8.4, 3)
    draw_lines(draw, dlines, rx, dy, dfnt, (52, 56, 64), 11.5)
    source_line(draw, card, rx, y + h - 11.5, rw)

# ------------------------------------------------------------- sections
def header(draw, counts):
    draw.rectangle([0, 0, S(W), S(84)], fill=NAVY)
    draw.rectangle([0, S(84), S(W), S(88)], fill=RED)
    fnt = font(10.5, bold=True)
    draw.text((S(MARGIN), S(9)), "THE WORLD IN ONE DAY", font=fnt,
              fill=(240, 226, 190))
    right = "%d STORIES · %d REGIONS · %d FIELDS · 15 DRAWN SCENES" % counts
    rfnt = font(10.5, bold=True)
    draw.text((S(W - MARGIN - text_w(draw, right, rfnt)), S(9)), right,
              font=rfnt, fill=(240, 226, 190))
    tfnt = font(35, bold=True, serif=True)
    s = DATE_LINE
    draw.text((S(W / 2 - text_w(draw, s, tfnt) / 2), S(24)), s, font=tfnt,
              fill=(255, 252, 244))
    dfnt, dlines, _ = fit_lines(draw, DECK, W - 2 * MARGIN - 60, 11.5, 10, 1)
    line = dlines[0] if dlines else ""
    draw.text((S(W / 2 - text_w(draw, line, dfnt) / 2), S(66)), line,
              font=dfnt, fill=(214, 222, 238))


def ticker(draw, y):
    draw.rectangle([S(MARGIN), S(y), S(W - MARGIN), S(y + 24)], fill=RED)
    fnt = font(11, bold=True)
    parts = []
    total = 0
    for t in TICKER:
        parts.append(t)
        total += text_w(draw, t, fnt)
    sep = "   •   "
    total += text_w(draw, sep, fnt) * (len(parts) - 1)
    x = (W - total) / 2
    for i, t in enumerate(parts):
        draw.text((S(x), S(y + 5.6)), t, font=fnt, fill=(255, 248, 238))
        x += text_w(draw, t, fnt)
        if i < len(parts) - 1:
            draw.text((S(x), S(y + 5.6)), sep, font=fnt, fill=(255, 200, 180))
            x += text_w(draw, sep, fnt)


def numbers_strip(draw, y, h):
    tfnt = font(10, bold=True)
    draw.text((S(MARGIN), S(y - 1)), "THE DAY IN NUMBERS", font=tfnt,
              fill=NAVY)
    cw = (W - 2 * MARGIN - 5 * 8) / 6
    top = y + 13
    for i, (big, label) in enumerate(NUMBERS):
        x = MARGIN + i * (cw + 8)
        draw.rectangle([S(x), S(top), S(x + cw), S(y + h)], fill=PAPER,
                       outline=CARD_LINE, width=S(1))
        draw.rectangle([S(x), S(top), S(x + cw), S(top + 3)], fill=RED)
        bfnt, blines, _ = fit_lines(draw, big, cw - 10, 16.5, 12, 1, bold=True)
        draw.text((S(x + 5), S(top + 5)), blines[0], font=bfnt, fill=INK)
        lfnt, llines, _ = fit_lines(draw, label, cw - 10, 8.6, 7.6, 2)
        draw_lines(draw, llines, x + 5, top + 24, lfnt, (70, 74, 82), 10)


def timeline(draw, y, h):
    tfnt = font(10, bold=True)
    draw.text((S(MARGIN), S(y)), "SUNDAY IN UTC", font=tfnt, fill=NAVY)
    axis_y = y + 38
    x0, x1 = MARGIN + 6, W - MARGIN - 6
    draw.line([S(x0), S(axis_y), S(x1), S(axis_y)], fill=NAVY2, width=S(2))
    for hr in range(0, 25, 3):
        tx = x0 + (x1 - x0) * hr / 24
        draw.line([S(tx), S(axis_y - 3), S(tx), S(axis_y + 3)], fill=NAVY2,
                  width=S(1.2))
        if hr == 21:
            continue  # the last stop's label sits below the axis here
        fnt = font(7.5)
        s = "%02d" % hr
        draw.text((S(tx - text_w(draw, s, fnt) / 2), S(axis_y + 5)), s,
                  font=fnt, fill=GREY)
    for i, (hr, label, what) in enumerate(TIMELINE):
        tx = x0 + (x1 - x0) * hr / 24
        draw.ellipse([S(tx - 3.4), S(axis_y - 3.4), S(tx + 3.4),
                      S(axis_y + 3.4)], fill=RED)
        lfnt = font(8.6, bold=True)
        wfnt = font(8.2)
        if i == len(TIMELINE) - 1:
            # too close to the previous stop: one line below the axis
            s1, s2 = label + " ", what
            lw_ = text_w(draw, s1, lfnt) + text_w(draw, s2, wfnt)
            lx = min(max(tx - lw_ / 2, MARGIN), W - MARGIN - lw_)
            draw.text((S(lx), S(axis_y + 4.5)), s1, font=lfnt, fill=INK)
            draw.text((S(lx + text_w(draw, s1, lfnt)), S(axis_y + 4.5)), s2,
                      font=wfnt, fill=(70, 74, 82))
            continue
        lw_ = max(text_w(draw, label, lfnt), text_w(draw, what, wfnt))
        lx = min(max(tx - lw_ / 2, MARGIN), W - MARGIN - lw_)
        # two tiers above the axis so close stops never collide
        base = axis_y - 12 if i % 2 == 0 else axis_y - 25
        draw.text((S(lx), S(base - 10)), label, font=lfnt, fill=INK)
        draw.text((S(lx), S(base)), what, font=wfnt, fill=(70, 74, 82))


def also_block(draw, briefs, y, h):
    tfnt = font(10.5, bold=True)
    draw.text((S(MARGIN), S(y)),
              "ALSO ON SUNDAY 29 NOVEMBER — 31 MORE STORIES", font=tfnt,
              fill=NAVY)
    draw.line([S(MARGIN), S(y + 15), S(W - MARGIN), S(y + 15)], fill=RED,
              width=S(1.6))
    cols = [[], [], []]
    for i, b in enumerate(briefs):
        cols[i % 3].append(b)
    cw = (W - 2 * MARGIN - 2 * 18) / 3
    top = y + 20
    avail = h - 22
    size = 9.4
    while size >= 7.8:
        fnt = font(size)
        bfnt = font(size, bold=True)
        ok = True
        for col in cols:
            lines = 0
            for b in col:
                s = "%d %s: %s (%s)" % (b["n"], b["place"], b["text"],
                                        b["source"])
                if b.get("claim"):
                    s += " — CLAIM"
                lines += len(wrap(draw, s, fnt, cw))
            if lines * (size + 1.6) > avail:
                ok = False
                break
        if ok:
            break
        size -= 0.4
    fnt = font(size)
    bfnt = font(size, bold=True)
    cfnt = font(size, bold=True)
    for ci, col in enumerate(cols):
        x = MARGIN + ci * (cw + 18)
        yy = top
        for b in col:
            head = "%d %s: " % (b["n"], b["place"])
            rest = "%s (%s)" % (b["text"], b["source"])
            if b.get("claim"):
                rest += " — CLAIM"
            full = head + rest
            lines = wrap(draw, full, fnt, cw)
            hpos = 0  # chars of head consumed
            for li, ln in enumerate(lines):
                if li == 0:
                    draw.text((S(x), S(yy)), head, font=bfnt, fill=INK)
                    hw_ = text_w(draw, head, bfnt)
                    seg = ln[len(head):] if ln.startswith(head) else ln
                    draw.text((S(x + hw_), S(yy)), seg, font=fnt,
                              fill=(52, 56, 64))
                else:
                    draw.text((S(x), S(yy)), ln, font=fnt, fill=(52, 56, 64))
                yy += size + 1.6
            yy += 0.8


def footer(draw, y, h):
    draw.rectangle([S(MARGIN), S(y), S(W - MARGIN), S(y + h)], fill=PAPER,
                   outline=RED, width=S(1.4))
    tfnt = font(9.5, bold=True)
    draw.text((S(MARGIN + 8), S(y + 5)), "DATE CHECK", font=tfnt, fill=RED_D)
    xfnt, xlines, _ = fit_lines(draw, DATE_CHECK, W - 2 * MARGIN - 92, 9.3,
                                8.2, 2)
    draw_lines(draw, xlines, MARGIN + 76, y + 4.6, xfnt, (52, 56, 64), 11)
    lfnt, llines, _ = fit_lines(draw, LEGEND, W - 2 * MARGIN - 16, 8.8, 8.0,
                                2)
    draw_lines(draw, llines, MARGIN + 8, y + h - 24, lfnt, (70, 74, 82), 10.4)


# ------------------------------------------------------------- assembly
def build():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    cards = {c["n"]: c for c in data["cards"]}
    briefs = data["briefs"]
    regions = {c["region"] for c in data["cards"]}
    regions |= {b["region"] for b in briefs}
    fields = {c["field"] for c in data["cards"]}
    fields |= {b["field"] for b in briefs}
    counts = (len(data["cards"]) + len(briefs), len(regions), len(fields))

    img = Image.new("RGB", (S(W), S(W)), CREAM)
    draw = ImageDraw.Draw(img)

    header(draw, counts)                       # 0..88
    ticker(draw, 92)                           # 92..116
    numbers_strip(draw, 118, 166 - 118)        # title + cards to 166
    timeline(draw, 170, 218 - 170)             # 170..218

    # hero row: hero card, Hormuz card, map
    hy, hh = 222, 172
    hero_card(img, draw, cards[1], MARGIN, hy, 452, hh)
    portrait_card(img, draw, cards[2], MARGIN + 464, hy, 260, hh,
                  scene_h=48, detail_lines=6)
    mx = MARGIN + 464 + 272
    draw.text((S(mx), S(hy)), "WHERE IT HAPPENED", font=font(10, bold=True),
              fill=NAVY)
    draw_map(draw, img, mx, hy + 15, W - MARGIN - mx, hh - 26,
             data["cards"], briefs)
    mfnt = font(7.8)
    cap = "pins 1–15 numbered · dots = the 31 briefs"
    draw.text((S(mx), S(hy + hh - 10)), cap, font=mfnt, fill=GREY)

    # rows B and C: five portrait cards each
    cw = (W - 2 * MARGIN - 4 * 9) / 5
    for row, y in ((0, 398), (1, 562)):
        for i in range(5):
            n = 3 + row * 5 + i
            portrait_card(img, draw, cards[n], MARGIN + i * (cw + 9), y,
                          cw, 160)

    # row D: three wide cards
    ww = (W - 2 * MARGIN - 2 * 9) / 3
    for i in range(3):
        n = 13 + i
        wide_card(img, draw, cards[n], MARGIN + i * (ww + 9), 726, ww, 92)

    also_block(draw, briefs, 822, 130)         # 822..952
    footer(draw, 956, 58)                      # 956..1014

    img = img.resize((W, W), Image.LANCZOS)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or (
        "/output" if os.path.isdir("/output") else ".")
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"), optimize=True)
    return counts


if __name__ == "__main__":
    c = build()
    print("stories=%d regions=%d fields=%d" % c)
