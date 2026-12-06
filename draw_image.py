#!/usr/bin/env python3
"""Render news-image-20261205 (news-31) — 1024x1024, format news-31.

Written fresh in-session from format-spec-news31.md + final set.
Stdlib + PIL only, no network. Deterministic: re-running writes a
byte-identical entry.png.
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

W, H = 1024, 1024
MX, RX = 16, 1008  # left margin, right edge

# ---------------------------------------------------------------- palette
AKSEL = (179, 39, 30)     # red v8 — accent (title, strip values, deck, bars, times, DATE CHECK, OUT dates, Other stories) + numbering backgrounds & plain numbers
PUTIH = (255, 255, 255)   # white — numbers inside numbering circles (v8)
CREAM = (250, 246, 238)   # cream — chip text only
INK = (43, 43, 43)        # main text (Aris poin 9 — ganti INK v8)
NAVY = (43, 43, 43)       # DELETED as distinct colour (Aris poin 9); date and
                          # labels follow main text, so NAVY == INK now
GREY = (89, 89, 89)       # secondary text (Aris poin 9 — ganti GREY_TEXT v8)
PAPER = (255, 255, 255)   # page background (revert v8 — white; Aris 2026-12-06: cream washed out)
ZEBRA = (238, 238, 238)   # even supporter rows — DARKER than bg (revert v8)
LINE = (223, 210, 186)    # card borders
FRAME = (199, 184, 158)   # Date Check box border
MAP_LAND = (210, 190, 150)
MAP_OCEAN = (200, 220, 235)

REGION = {
    "AFRICA": (140, 74, 39),
    "AMERICAS": (46, 107, 94),
    "ASIA": (158, 59, 59),
    "MIDDLE EAST": (138, 98, 24),
    "EUROPE": (44, 82, 130),
    "OCEANIA": (35, 107, 124),
    "GLOBAL": (59, 66, 82),
}
CERT = {
    "OFFICIAL": (31, 94, 72),
    "CONFIRMED": (37, 83, 122),
    "REPORTED": (135, 91, 20),
    "CLAIM": (89, 83, 75),
}

# ---------------------------------------------------------------- fonts
_FDIR = "/usr/share/fonts/truetype/dejavu"
_CACHE = {}


def fb(sz):
    if ("b", sz) not in _CACHE:
        _CACHE[("b", sz)] = ImageFont.truetype(_FDIR + "/DejaVuSans-Bold.ttf", sz)
    return _CACHE[("b", sz)]


def fr(sz):
    if ("r", sz) not in _CACHE:
        _CACHE[("r", sz)] = ImageFont.truetype(_FDIR + "/DejaVuSans.ttf", sz)
    return _CACHE[("r", sz)]


def tw(font, s):
    return font.getlength(s)


def wrap(font, text, max_w):
    """Greedy word-wrap: fill each line to max_w, break at word boundaries."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if tw(font, trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- helpers
def rounded(dr, box, radius, fill=None, outline=None, width=1):
    dr.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def chip(dr, x, y, text, color, font=None):
    """Certainty chip; returns width. y = top of chip."""
    f = font or fb(8)
    w = int(tw(f, text)) + 10
    h = 14
    rounded(dr, [x, y, x + w, y + h], 3, fill=color)
    dr.text((x + w / 2, y + h / 2), text, font=f, fill=CREAM, anchor="mm")
    return w


def vgrad(img, box, top, bottom):
    """Vertical gradient inside box (x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    n = max(1, y1 - y0)
    for i in range(n):
        t = i / max(1, n - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        img.paste(c, (x0, y0 + i, x1, y0 + i + 1))


def blend(a, b, t):
    return tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))


def sun(dr, cx, cy, r, core, glow, steps=5):
    for i in range(steps, 0, -1):
        rr = r + i * 3
        dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=blend(glow, core, 1 - i / steps))
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=core)


def cloud(dr, x, y, s, color):
    dr.ellipse([x, y, x + 3 * s, y + s], fill=color)
    dr.ellipse([x + s // 2, y - s // 2, x + 5 * s // 2, y + s // 2], fill=color)
    dr.ellipse([x + s, y, x + 4 * s, y + s], fill=color)


def num_circle(dr, cx, cy, r, n):
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=AKSEL)
    f = fb(12) if r >= 13 else fb(10)
    dr.text((cx, cy), str(n), font=f, fill=PUTIH, anchor="mm")


def scene_canvas(w, h):
    img = Image.new("RGB", (w, h), PAPER)
    return img, ImageDraw.Draw(img)

# ---------------------------------------------------------------- scenes
# Each scene draws on its own canvas of size (w, h) and returns the image.
# Hero scenes are rich (own visual identity); panel scenes are simpler.

def scene_reko(w, h):
    """#1 Reko Diq — desert mine camp at dawn, rescue forces, exploded gate."""
    img, dr = scene_canvas(w, h)
    vgrad(img, (0, 0, w, h), (38, 30, 70), (238, 128, 62))
    sun(dr, int(w * 0.72), int(h * 0.52), 11, (255, 214, 130), (240, 150, 90))
    cloud(dr, int(w * 0.08), int(h * 0.16), 7, (196, 130, 150))
    cloud(dr, int(w * 0.55), int(h * 0.10), 6, (180, 120, 145))
    # distant dunes
    dr.polygon([(0, int(h * 0.62)), (int(w * 0.3), int(h * 0.55)),
                (int(w * 0.6), int(h * 0.62)), (w, int(h * 0.56)), (w, h), (0, h)],
               fill=(168, 122, 84))
    # ground
    dr.polygon([(0, int(h * 0.66)), (w, int(h * 0.62)), (w, h), (0, h)],
               fill=(196, 152, 102))
    # mine headframe tower (left-mid)
    tx, ty = int(w * 0.16), int(h * 0.62)
    dr.polygon([(tx - 16, ty), (tx - 8, ty - 34), (tx + 8, ty - 34), (tx + 16, ty)],
               fill=(52, 40, 44))
    dr.rectangle([tx - 11, ty - 44, tx + 11, ty - 32], fill=(52, 40, 44))
    dr.line([(tx - 14, ty - 8), (tx + 14, ty - 30)], fill=(40, 30, 34), width=2)
    dr.line([(tx + 14, ty - 8), (tx - 14, ty - 30)], fill=(40, 30, 34), width=2)
    # camp buildings
    dr.rectangle([int(w * 0.38), int(h * 0.52), int(w * 0.52), int(h * 0.66)],
                 fill=(70, 54, 50))
    dr.rectangle([int(w * 0.54), int(h * 0.57), int(w * 0.64), int(h * 0.66)],
                 fill=(60, 46, 44))
    for bx in (0.40, 0.45, 0.50):
        dr.rectangle([int(w * bx), int(h * 0.56), int(w * bx) + 4, int(h * 0.60)],
                     fill=(255, 214, 130))
    # exploded gate (tilted, right)
    gx, gy = int(w * 0.78), int(h * 0.66)
    dr.polygon([(gx, gy), (gx + 26, gy - 22), (gx + 30, gy - 16), (gx + 4, gy + 4)],
               fill=(44, 34, 38))
    dr.polygon([(gx + 34, gy - 2), (gx + 44, gy - 2), (gx + 44, gy + 6), (gx + 34, gy + 6)],
               fill=(44, 34, 38))
    # rescue vehicles with headlight beams
    for vx in (0.30, 0.58):
        px, py = int(w * vx), int(h * 0.80)
        dr.rectangle([px, py - 6, px + 18, py + 2], fill=(214, 60, 44))
        dr.polygon([(px + 18, py - 4), (px + 34, py - 10), (px + 34, py + 2), (px + 18, py + 2)],
                   fill=(255, 226, 150))
        dr.ellipse([px + 3, py + 2, px + 8, py + 7], fill=(20, 20, 20))
        dr.ellipse([px + 11, py + 2, px + 16, py + 7], fill=(20, 20, 20))
    # rescue figures
    for fx in (0.70, 0.74, 0.68):
        px, py = int(w * fx), int(h * 0.86)
        dr.ellipse([px, py - 10, px + 4, py - 6], fill=(30, 28, 32))
        dr.rectangle([px, py - 6, px + 4, py + 2], fill=(30, 28, 32))
    # dust clouds near ground
    cloud(dr, int(w * 0.05), int(h * 0.78), 6, (214, 178, 140))
    cloud(dr, int(w * 0.82), int(h * 0.74), 5, (214, 178, 140))
    # fading dawn stars
    for (sx, sy) in ((0.05, 0.08), (0.14, 0.05), (0.24, 0.10), (0.34, 0.06),
                     (0.46, 0.09), (0.58, 0.05), (0.86, 0.06), (0.94, 0.11)):
        dr.ellipse([int(w * sx), int(h * sy), int(w * sx) + 2, int(h * sy) + 2],
                   fill=(235, 230, 245))
    # explosion flash + dark smoke at the breached gate
    gx2, gy2 = int(w * 0.84), int(h * 0.58)
    for (r, c) in ((22, (200, 60, 30)), (15, (255, 110, 30)), (9, (255, 180, 60)),
                   (5, (255, 235, 160))):
        dr.ellipse([gx2 - r, gy2 - r, gx2 + r, gy2 + r], fill=c)
    # flame tongues breaking the blast's round outline
    dr.polygon([(gx2 - 8, gy2 - 6), (gx2 - 2, gy2 - 28), (gx2 + 4, gy2 - 6)], fill=(255, 180, 60))
    dr.polygon([(gx2 - 2, gy2 - 10), (gx2 + 4, gy2 - 32), (gx2 + 12, gy2 - 8)], fill=(255, 140, 40))
    dr.polygon([(gx2 + 4, gy2 - 6), (gx2 + 14, gy2 - 24), (gx2 + 18, gy2 - 4)], fill=(255, 180, 60))
    for (sx, sy, s) in ((0.80, 0.26, 9), (0.87, 0.18, 11), (0.93, 0.28, 8)):
        cloud(dr, int(w * sx), int(h * sy), s, (58, 48, 50))
    # re-draw the breached gate in front of the blast
    dr.polygon([(gx, gy), (gx + 26, gy - 22), (gx + 30, gy - 16), (gx + 4, gy + 4)],
               fill=(44, 34, 38))
    dr.polygon([(gx + 34, gy - 2), (gx + 44, gy - 2), (gx + 44, gy + 6), (gx + 34, gy + 6)],
               fill=(44, 34, 38))
    # extra camp building with lit windows
    dr.rectangle([int(w * 0.66), int(h * 0.60), int(w * 0.74), int(h * 0.72)],
                 fill=(72, 56, 50))
    for bx in (0.68, 0.71):
        dr.rectangle([int(w * bx), int(h * 0.63), int(w * bx) + 4, int(h * 0.67)],
                     fill=(255, 214, 130))
    # third rescue vehicle
    px, py = int(w * 0.46), int(h * 0.84)
    dr.rectangle([px, py - 6, px + 18, py + 2], fill=(214, 60, 44))
    dr.polygon([(px + 18, py - 4), (px + 34, py - 10), (px + 34, py + 2), (px + 18, py + 2)],
               fill=(255, 226, 150))
    dr.ellipse([px + 3, py + 2, px + 8, py + 7], fill=(18, 18, 18))
    dr.ellipse([px + 11, py + 2, px + 16, py + 7], fill=(18, 18, 18))
    # stretcher carried by the rescue figures
    dr.rectangle([int(w * 0.68), int(h * 0.84), int(w * 0.80), int(h * 0.87)],
                 fill=(180, 170, 150))
    # foreground rocks
    dr.polygon([(0, h), (int(w * 0.08), int(h * 0.90)), (int(w * 0.18), h)], fill=(140, 104, 72))
    return img


def scene_fujairah(w, h):
    """#2 Fujairah — burning tanker at sea, black smoke, rescue ship."""
    img, dr = scene_canvas(w, h)
    vgrad(img, (0, 0, w, int(h * 0.55)), (28, 36, 68), (224, 110, 58))
    # sea
    vgrad(img, (0, int(h * 0.55), w, h), (44, 74, 104), (22, 44, 70))
    for yy, cc in ((0.60, (120, 150, 180)), (0.72, (90, 120, 155)), (0.86, (70, 100, 135))):
        y = int(h * yy)
        dr.line([(0, y), (w, y)], fill=cc, width=2)
        for xx in range(0, w, 46):
            dr.arc([xx, y - 3, xx + 22, y + 5], 180, 360, fill=cc, width=2)
    # tanker hull
    hx, hy = int(w * 0.08), int(h * 0.62)
    hw, hh = int(w * 0.78), int(h * 0.16)
    dr.polygon([(hx, hy), (hx + hw, hy), (hx + hw - 14, hy + hh), (hx + 8, hy + hh)],
               fill=(24, 24, 28))
    dr.rectangle([hx + 6, hy - 8, hx + hw - 6, hy], fill=(40, 40, 46))
    # superstructure
    dr.rectangle([int(w * 0.62), int(h * 0.38), int(w * 0.78), int(h * 0.62)],
                 fill=(214, 210, 200))
    for i in range(3):
        dr.rectangle([int(w * 0.64) + i * 12, int(h * 0.42), int(w * 0.64) + i * 12 + 7,
                      int(h * 0.47)], fill=(40, 60, 80))
    # fire on deck (mid-ship)
    fx, fy = int(w * 0.38), int(h * 0.60)
    for (dx, r, c) in ((-14, 12, (255, 120, 30)), (0, 17, (255, 170, 40)),
                       (14, 11, (255, 110, 26)), (4, 9, (255, 210, 90))):
        dr.ellipse([fx + dx - r, fy - r, fx + dx + r, fy + r], fill=c)
    dr.polygon([(fx - 22, fy + 4), (fx - 8, fy - 22), (fx + 2, fy + 4)], fill=(255, 190, 60))
    dr.polygon([(fx + 4, fy + 4), (fx + 16, fy - 18), (fx + 26, fy + 4)], fill=(255, 140, 40))
    # black smoke columns
    for (sx, sw) in ((0.36, 16), (0.42, 20), (0.48, 14)):
        x = int(w * sx)
        for i in range(4):
            yy = int(h * 0.55) - i * 12
            dr.ellipse([x - sw // 2 + (i % 2) * 6, yy - 8, x + sw // 2 + (i % 2) * 6, yy + 8],
                       fill=(30, 28, 30))
    # rescue boat
    bx, by = int(w * 0.86), int(h * 0.80)
    dr.polygon([(bx, by), (bx + 26, by), (bx + 22, by + 7), (bx + 4, by + 7)], fill=(232, 90, 40))
    dr.rectangle([bx + 8, by - 7, bx + 18, by], fill=(240, 240, 235))
    dr.line([(bx - 12, by + 8), (bx + 38, by + 8)], fill=(200, 220, 235), width=2)
    # dusk stars + low sun on the horizon
    for (sx, sy) in ((0.06, 0.08), (0.18, 0.05), (0.30, 0.10), (0.55, 0.06), (0.70, 0.09), (0.92, 0.07)):
        dr.ellipse([int(w * sx), int(h * sy), int(w * sx) + 2, int(h * sy) + 2],
                   fill=(235, 232, 245))
    sun(dr, int(w * 0.10), int(h * 0.50), 8, (255, 200, 120), (240, 130, 60))
    # flat fire glow on the deck, under the flames
    fx2, fy2 = int(w * 0.38), int(h * 0.64)
    dr.ellipse([fx2 - 34, fy2 - 6, fx2 + 34, fy2 + 6], fill=(255, 140, 50))
    dr.ellipse([fx2 - 20, fy2 - 4, fx2 + 20, fy2 + 4], fill=(255, 190, 80))
    # fire reflection streaks on the water below the hull
    for i in range(5):
        y = int(h * (0.80 + i * 0.04))
        dr.line([(fx2 - 14 + i * 2, y), (fx2 + 14 - i * 2, y)], fill=(255, 150, 60), width=2)
    # distant second ship silhouette on the horizon
    dx, dy = int(w * 0.88), int(h * 0.56)
    dr.rectangle([dx, dy - 8, dx + 34, dy], fill=(40, 44, 56))
    dr.rectangle([dx + 8, dy - 14, dx + 16, dy - 8], fill=(40, 44, 56))
    # floating debris + oil sheen near the hull
    dr.ellipse([int(w * 0.30), int(h * 0.78), int(w * 0.52), int(h * 0.82)], fill=(90, 60, 90))
    for (ox, oy) in ((0.20, 0.84), (0.26, 0.90), (0.56, 0.86)):
        dr.ellipse([int(w * ox), int(h * oy), int(w * ox) + 6, int(h * oy) + 3], fill=(30, 28, 30))
    return img


def scene_fujian(w, h):
    """#3 Fujian — smoky tunnel, burning truck, rescue team."""
    img, dr = scene_canvas(w, h)
    # tunnel mouth (dark arch on rock face)
    dr.rectangle([0, 0, w, h], fill=(74, 66, 60))
    dr.rectangle([0, 0, w, int(h * 0.10)], fill=(96, 88, 80))
    # arch opening
    ax0, ax1 = int(w * 0.14), int(w * 0.86)
    ay0, ay1 = int(h * 0.18), h
    dr.pieslice([ax0, ay0 - int(h * 0.30), ax1, ay1], 180, 360, fill=(16, 14, 18))
    dr.rectangle([ax0, int(h * 0.42), ax1, h], fill=(16, 14, 18))
    # tunnel inner glow (fire deep inside)
    gx, gy = int(w * 0.50), int(h * 0.62)
    for (r, c) in ((34, (120, 50, 20)), (24, (220, 90, 25)), (15, (255, 170, 60)), (8, (255, 220, 120))):
        dr.ellipse([gx - r, gy - r, gx + r, gy + r], fill=c)
    dr.polygon([(gx - 26, gy + 8), (gx - 8, gy - 18), (gx + 4, gy + 8)], fill=(255, 190, 70))
    dr.polygon([(gx + 2, gy + 8), (gx + 16, gy - 14), (gx + 28, gy + 8)], fill=(255, 140, 40))
    # truck silhouette in front of glow
    tx, ty = int(w * 0.30), int(h * 0.78)
    dr.rectangle([tx, ty - 16, tx + 34, ty + 2], fill=(8, 8, 10))
    dr.rectangle([tx + 34, ty - 10, tx + 46, ty + 2], fill=(8, 8, 10))
    dr.ellipse([tx + 4, ty + 2, tx + 10, ty + 8], fill=(4, 4, 5))
    dr.ellipse([tx + 24, ty + 2, tx + 30, ty + 8], fill=(4, 4, 5))
    dr.ellipse([tx + 38, ty + 2, tx + 44, ty + 8], fill=(4, 4, 5))
    # smoke billowing out of the arch
    for (sx, sy, s) in ((0.30, 0.22, 9), (0.50, 0.14, 11), (0.68, 0.24, 8), (0.60, 0.08, 7)):
        cloud(dr, int(w * sx), int(h * sy), s, (150, 146, 140))
    # road + lane lines
    dr.polygon([(0, h), (w, h), (w, int(h * 0.86)), (0, int(h * 0.92))], fill=(52, 50, 48))
    for i in range(4):
        x = int(w * (0.10 + i * 0.22))
        dr.polygon([(x, int(h * 0.97)), (x + 14, int(h * 0.97)), (x + 8, int(h * 0.90)),
                    (x - 4, int(h * 0.90))], fill=(220, 200, 90))
    # rescue figures with flashlights (right)
    for fx in (0.80, 0.86):
        px, py = int(w * fx), int(h * 0.88)
        dr.ellipse([px, py - 12, px + 5, py - 7], fill=(200, 40, 30))
        dr.rectangle([px, py - 7, px + 5, py + 3], fill=(200, 40, 30))
        dr.polygon([(px + 5, py - 5), (px + 16, py - 9), (px + 16, py - 3), (px + 5, py - 1)],
                   fill=(255, 240, 170))
    # rock strata + cracks on the tunnel face
    for (ry, c) in ((0.06, (88, 80, 72)), (0.12, (64, 56, 50))):
        dr.line([(0, int(h * ry)), (w, int(h * ry))], fill=c, width=2)
    dr.line([(int(w * 0.06), int(h * 0.10)), (int(w * 0.10), int(h * 0.30))], fill=(60, 54, 48), width=2)
    dr.line([(int(w * 0.92), int(h * 0.08)), (int(w * 0.88), int(h * 0.26))], fill=(60, 54, 48), width=2)
    # glowing rim light along the arch edge
    dr.arc([int(w * 0.14), int(h * 0.18) - int(h * 0.30), int(w * 0.86), h],
           180, 360, fill=(255, 150, 60), width=3)
    # tunnel wall lights along the arch
    for ax in (0.20, 0.32, 0.68, 0.80):
        dr.ellipse([int(w * ax) - 2, int(h * 0.30) - 2, int(w * ax) + 2, int(h * 0.30) + 2],
                   fill=(255, 220, 130))
    # wide firelight wash across the tunnel mouth
    gx2, gy2 = int(w * 0.50), int(h * 0.60)
    dr.ellipse([gx2 - 55, gy2 - 18, gx2 + 55, gy2 + 18], fill=(200, 80, 25))
    dr.ellipse([gx2 - 36, gy2 - 12, gx2 + 36, gy2 + 12], fill=(255, 150, 50))
    # re-draw the truck silhouette in front of the firelight
    tx, ty = int(w * 0.30), int(h * 0.78)
    dr.rectangle([tx, ty - 16, tx + 34, ty + 2], fill=(8, 8, 10))
    dr.rectangle([tx + 34, ty - 10, tx + 46, ty + 2], fill=(8, 8, 10))
    dr.ellipse([tx + 4, ty + 2, tx + 10, ty + 8], fill=(4, 4, 5))
    dr.ellipse([tx + 24, ty + 2, tx + 30, ty + 8], fill=(4, 4, 5))
    dr.ellipse([tx + 38, ty + 2, tx + 44, ty + 8], fill=(4, 4, 5))
    # bus silhouette behind the truck (passengers' bus) with lit windows
    bx2, by2 = int(w * 0.52), int(h * 0.80)
    dr.rectangle([bx2, by2 - 18, bx2 + 44, by2 + 2], fill=(10, 10, 12))
    for i in range(4):
        dr.rectangle([bx2 + 4 + i * 10, by2 - 14, bx2 + 10 + i * 10, by2 - 6],
                     fill=(255, 170, 60))
    # emergency vehicle with flashing lights (left)
    ex2, ey2 = int(w * 0.06), int(h * 0.86)
    dr.rectangle([ex2, ey2 - 8, ex2 + 22, ey2 + 2], fill=(220, 220, 220))
    dr.ellipse([ex2 + 4, ey2 - 12, ex2 + 10, ey2 - 6], fill=(255, 40, 40))
    dr.ellipse([ex2 + 12, ey2 - 12, ex2 + 18, ey2 - 6], fill=(40, 90, 255))
    return img

def scene_forthood(w, h):
    """#4 Fort Hood — base, flag, firing squad line."""
    img, dr = scene_canvas(w, h)
    vgrad(img, (0, 0, w, int(h * 0.62)), (52, 52, 96), (240, 150, 80))
    dr.rectangle([0, int(h * 0.62), w, h], fill=(150, 138, 110))
    # base buildings
    dr.rectangle([int(w * 0.06), int(h * 0.34), int(w * 0.30), int(h * 0.62)], fill=(120, 116, 108))
    dr.rectangle([int(w * 0.34), int(h * 0.44), int(w * 0.52), int(h * 0.62)], fill=(104, 100, 94))
    for bx in (0.10, 0.16, 0.22, 0.38, 0.44):
        dr.rectangle([int(w * bx), int(h * 0.42), int(w * bx) + 4, int(h * 0.48)], fill=(60, 66, 72))
    # flag pole + US flag
    fx = int(w * 0.60)
    dr.rectangle([fx, int(h * 0.12), fx + 2, int(h * 0.62)], fill=(70, 70, 70))
    dr.polygon([(fx + 2, int(h * 0.12)), (fx + 22, int(h * 0.17)), (fx + 2, int(h * 0.23))],
               fill=(178, 44, 44))
    dr.rectangle([fx + 2, int(h * 0.12), fx + 9, int(h * 0.17)], fill=(40, 60, 110))
    # firing squad line (small figures, right)
    for i in range(5):
        px = int(w * (0.72 + i * 0.045))
        py = int(h * 0.78)
        dr.ellipse([px, py - 9, px + 4, py - 5], fill=(40, 42, 38))
        dr.rectangle([px, py - 5, px + 4, py + 4], fill=(40, 42, 38))
        dr.line([(px + 4, py - 3), (px + 9, py - 6)], fill=(30, 30, 30), width=2)
    # fading dawn stars + rising sun
    for (sx, sy) in ((0.06, 0.10), (0.16, 0.06), (0.30, 0.12), (0.44, 0.07), (0.88, 0.08)):
        dr.ellipse([int(w * sx), int(h * sy), int(w * sx) + 2, int(h * sy) + 2],
                   fill=(235, 230, 245))
    sun(dr, int(w * 0.90), int(h * 0.52), 6, (255, 210, 130), (244, 140, 70))
    # proper US flag: red/white stripes + blue canton, on the pole
    fx = int(w * 0.60)
    dr.rectangle([fx + 2, int(h * 0.10), fx + 26, int(h * 0.24)], fill=(240, 240, 235))
    for i in (0, 2, 4):
        dr.rectangle([fx + 2, int(h * (0.10 + i * 0.028)), fx + 26, int(h * (0.10 + (i + 1) * 0.028))],
                     fill=(178, 44, 44))
    dr.rectangle([fx + 2, int(h * 0.10), fx + 11, int(h * 0.17)], fill=(40, 60, 110))
    # volley flash + smoke puff at the squad's rifles
    vx2, vy2 = int(w * 0.94), int(h * 0.68)
    for (r, c) in ((7, (255, 160, 60)), (4, (255, 220, 140)), (2, (255, 245, 200))):
        dr.ellipse([vx2 - r, vy2 - r, vx2 + r, vy2 + r], fill=c)
    cloud(dr, int(w * 0.90), int(h * 0.58), 4, (210, 208, 205))
    # extra base building with lit windows (left)
    dr.rectangle([int(w * 0.02), int(h * 0.44), int(w * 0.05), int(h * 0.62)], fill=(96, 92, 86))
    for wy in (0.48, 0.54):
        dr.rectangle([int(w * 0.028), int(h * wy), int(w * 0.028) + 3, int(h * wy) + 3],
                     fill=(255, 210, 120))
    # parade-ground fence line
    dr.line([(0, int(h * 0.70)), (w, int(h * 0.70))], fill=(90, 84, 72), width=1)
    return img


def scene_gambia(w, h):
    """#5 Banjul — voters dropping marbles into candidate drums."""
    img, dr = scene_canvas(w, h)
    vgrad(img, (0, 0, w, int(h * 0.55)), (70, 150, 215), (255, 205, 130))
    sun(dr, int(w * 0.82), int(h * 0.22), 6, (255, 220, 140), (250, 190, 100))
    dr.rectangle([0, int(h * 0.55), w, h], fill=(196, 164, 116))
    # three drums (candidate colours)
    cols = [(36, 90, 160), (30, 130, 70), (190, 60, 50)]
    for i, c in enumerate(cols):
        x0 = int(w * (0.12 + i * 0.27))
        x1 = x0 + int(w * 0.16)
        dr.rectangle([x0, int(h * 0.42), x1, int(h * 0.92)], fill=c)
        dr.ellipse([x0, int(h * 0.36), x1, int(h * 0.48)], fill=blend(c, (255, 255, 255), 0.35))
        dr.ellipse([x0 + 4, int(h * 0.38), x1 - 4, int(h * 0.46)], fill=(30, 28, 26))
    # hand + marble above middle drum
    hx, hy = int(w * 0.47), int(h * 0.30)
    dr.ellipse([hx, hy, hx + 7, hy + 7], fill=(210, 170, 130))
    dr.ellipse([hx - 8, hy - 2, hx - 2, hy + 4], fill=(210, 170, 130))
    dr.ellipse([hx + 2, hy + 12, hx + 8, hy + 18], fill=(240, 240, 240))
    # voter queue silhouettes (left)
    for fx in (0.02, 0.06):
        px, py = int(w * fx), int(h * 0.80)
        dr.ellipse([px, py - 10, px + 5, py - 5], fill=(60, 50, 44))
        dr.rectangle([px, py - 5, px + 5, py + 6], fill=(60, 50, 44))
    # sun with rays over the polling station
    sx2, sy2 = int(w * 0.82), int(h * 0.22)
    for ang in range(0, 360, 45):
        import math as _m
        ex = sx2 + int(12 * _m.cos(_m.radians(ang)))
        ey = sy2 + int(12 * _m.sin(_m.radians(ang)))
        dr.line([(sx2, sy2), (ex, ey)], fill=(255, 210, 110), width=2)
    # Gambian flag on a pole (red/blue/green stripes)
    gx2 = int(w * 0.90)
    dr.rectangle([gx2, int(h * 0.10), gx2 + 2, int(h * 0.55)], fill=(70, 70, 70))
    for (fy, c) in ((0.10, (200, 40, 40)), (0.16, (30, 80, 160)), (0.22, (30, 130, 70))):
        dr.rectangle([gx2 + 2, int(h * fy), gx2 + 20, int(h * (fy + 0.055))], fill=c)
    # more voters in colourful dress, queueing at the drums
    for (fx, c) in ((0.30, (200, 60, 50)), (0.55, (40, 90, 170)), (0.82, (30, 130, 70))):
        px, py = int(w * fx), int(h * 0.86)
        dr.ellipse([px, py - 10, px + 5, py - 5], fill=(60, 46, 38))
        dr.rectangle([px, py - 5, px + 5, py + 6], fill=c)
    # scattered marbles on the ground
    for (mx, my, c) in ((0.18, 0.94, (220, 60, 50)), (0.24, 0.90, (40, 90, 170)),
                        (0.62, 0.94, (240, 240, 240)), (0.70, 0.90, (30, 130, 70))):
        dr.ellipse([int(w * mx), int(h * my), int(w * mx) + 4, int(h * my) + 4], fill=c)
    # dirt path to the drums
    dr.polygon([(0, h), (int(w * 0.30), int(h * 0.92)), (int(w * 0.70), int(h * 0.92)), (w, h)],
               fill=(178, 146, 100))
    return img


def scene_gaza(w, h):
    """#6 Gaza — flooded tents, families bailing water (no casualty numbers)."""
    img, dr = scene_canvas(w, h)
    vgrad(img, (0, 0, w, int(h * 0.55)), (58, 68, 88), (150, 158, 172))
    # rain streaks
    for i in range(9):
        x = int(w * (0.05 + i * 0.11))
        dr.line([(x, int(h * 0.06)), (x - 3, int(h * 0.30))], fill=(150, 158, 168), width=1)
    # tents
    for i, (tx, tc) in enumerate(((0.08, (228, 224, 210)), (0.36, (206, 200, 186)), (0.64, (228, 224, 210)))):
        x0 = int(w * tx)
        x1 = x0 + int(w * 0.26)
        ym = int(h * 0.42)
        dr.polygon([(x0, int(h * 0.62)), ((x0 + x1) // 2, ym), (x1, int(h * 0.62))], fill=tc)
        dr.line([((x0 + x1) // 2, ym), ((x0 + x1) // 2, int(h * 0.62))], fill=(120, 114, 100), width=1)
    # flood water
    vgrad(img, (0, int(h * 0.62), w, h), (110, 140, 165), (70, 100, 130))
    for yy in (0.70, 0.82, 0.93):
        y = int(h * yy)
        dr.line([(0, y), (w, y)], fill=(170, 195, 215), width=1)
    # family bailing with bucket
    px, py = int(w * 0.86), int(h * 0.80)
    dr.ellipse([px, py - 11, px + 5, py - 6], fill=(50, 44, 40))
    dr.rectangle([px, py - 6, px + 5, py + 5], fill=(90, 70, 60))
    dr.polygon([(px + 6, py - 2), (px + 12, py - 6), (px + 12, py + 2), (px + 6, py + 4)],
               fill=(150, 120, 80))
    # denser diagonal rain
    for i in range(14):
        x = int(w * (0.03 + i * 0.07))
        dr.line([(x, int(h * 0.04)), (x - 4, int(h * 0.34))], fill=(170, 178, 190), width=1)
    # lightning bolt in the storm sky
    dr.polygon([(int(w * 0.72), int(h * 0.06)), (int(w * 0.68), int(h * 0.20)),
                (int(w * 0.72), int(h * 0.20)), (int(w * 0.66), int(h * 0.36)),
                (int(w * 0.70), int(h * 0.36)), (int(w * 0.74), int(h * 0.20)),
                (int(w * 0.70), int(h * 0.20)), (int(w * 0.76), int(h * 0.06))],
               fill=(255, 240, 150))
    # two more tents: a blue tarp and a tilted, half-collapsed one
    x0 = int(w * 0.22)
    x1 = x0 + int(w * 0.12)
    dr.polygon([(x0, int(h * 0.62)), ((x0 + x1) // 2, int(h * 0.48)), (x1, int(h * 0.62))],
               fill=(70, 110, 160))
    x0 = int(w * 0.78)
    x1 = x0 + int(w * 0.16)
    dr.polygon([(x0, int(h * 0.62)), ((x0 + x1) // 2, int(h * 0.52)), (x1, int(h * 0.66))],
               fill=(196, 188, 168))
    # floating debris in the flood water
    dr.rectangle([int(w * 0.30), int(h * 0.76), int(w * 0.38), int(h * 0.79)], fill=(150, 120, 80))
    dr.ellipse([int(w * 0.55), int(h * 0.88), int(w * 0.55) + 8, int(h * 0.88) + 4], fill=(40, 40, 44))
    dr.ellipse([int(w * 0.14), int(h * 0.86), int(w * 0.14) + 6, int(h * 0.86) + 5], fill=(200, 60, 50))
    # two more people wading and bailing
    for (fx, c) in ((0.40, (70, 90, 120)), (0.62, (120, 60, 50))):
        qx, qy = int(w * fx), int(h * 0.82)
        dr.ellipse([qx, qy - 11, qx + 5, qy - 6], fill=(50, 44, 40))
        dr.rectangle([qx, qy - 6, qx + 5, qy + 5], fill=c)
    # palm tree bent by the storm wind (left)
    tx2 = int(w * 0.04)
    dr.polygon([(tx2, int(h * 0.62)), (tx2 + 4, int(h * 0.62)), (tx2 + 8, int(h * 0.30)),
                (tx2 + 12, int(h * 0.30))], fill=(90, 70, 50))
    for (dx, dy) in ((6, -4), (14, -2), (18, 4)):
        dr.polygon([(tx2 + 10, int(h * 0.30)), (tx2 + 10 + dx, int(h * 0.30) + dy),
                    (tx2 + 12, int(h * 0.30) + 6)], fill=(50, 100, 60))
    return img


def scene_riyadh(w, h):
    """#7 Riyadh — night sky, interceptor missiles over the skyline."""
    img, dr = scene_canvas(w, h)
    vgrad(img, (0, 0, w, h), (14, 20, 40), (44, 52, 84))
    # stars
    for (sx, sy) in ((0.08, 0.14), (0.22, 0.08), (0.38, 0.18), (0.55, 0.10), (0.70, 0.16), (0.88, 0.08), (0.95, 0.24)):
        dr.ellipse([int(w * sx), int(h * sy), int(w * sx) + 2, int(h * sy) + 2], fill=(220, 224, 235))
    # skyline
    for (bx, bw, bh) in ((0.02, 0.12, 0.30), (0.16, 0.10, 0.42), (0.28, 0.14, 0.26), (0.44, 0.10, 0.36),
                         (0.56, 0.12, 0.30), (0.70, 0.10, 0.44), (0.82, 0.14, 0.28)):
        x0 = int(w * bx)
        dr.rectangle([x0, int(h * (0.98 - bh)), x0 + int(w * bw), h], fill=(22, 26, 44))
        for wy in range(3):
            for wx in range(2):
                if (hash((bx, wy, wx)) % 3) != 0:
                    dr.rectangle([x0 + 3 + wx * 8, int(h * (0.92 - bh)) + wy * 7,
                                  x0 + 6 + wx * 8, int(h * (0.92 - bh)) + wy * 7 + 3],
                                 fill=(255, 210, 120))
    # interceptor trails (bright arcs)
    for (x0, y0, x1, y1) in ((0.30, 0.78, 0.44, 0.30), (0.62, 0.80, 0.74, 0.34), (0.50, 0.82, 0.58, 0.44)):
        dr.arc([int(w * x0) - 30, int(h * y1) - 20, int(w * x1) + 30, int(h * y0) + 10],
               200, 340, fill=(255, 190, 90), width=2)
        dr.ellipse([int(w * x1) - 3, int(h * y1) - 3, int(w * x1) + 3, int(h * y1) + 3],
                   fill=(255, 220, 140))
    # explosion flash
    ex, ey = int(w * 0.58), int(h * 0.44)
    for (r, c) in ((10, (255, 120, 40)), (6, (255, 190, 90)), (3, (255, 240, 180))):
        dr.ellipse([ex - r, ey - r, ex + r, ey + r], fill=c)
    # crescent moon + more stars
    mx2, my2 = int(w * 0.92), int(h * 0.14)
    dr.ellipse([mx2 - 6, my2 - 6, mx2 + 6, my2 + 6], fill=(250, 244, 210))
    dr.ellipse([mx2 - 3, my2 - 7, mx2 + 8, my2 + 5], fill=(16, 22, 44))
    for (sx, sy) in ((0.12, 0.06), (0.30, 0.12), (0.48, 0.05), (0.66, 0.10), (0.80, 0.05)):
        dr.ellipse([int(w * sx), int(h * sy), int(w * sx) + 2, int(h * sy) + 2],
                   fill=(235, 238, 250))
    # Kingdom-style tower: twin pillars + top beam + arch
    tx2 = int(w * 0.86)
    dr.rectangle([tx2, int(h * 0.30), tx2 + 5, h], fill=(26, 30, 50))
    dr.rectangle([tx2 + 14, int(h * 0.30), tx2 + 19, h], fill=(26, 30, 50))
    dr.rectangle([tx2, int(h * 0.30), tx2 + 19, int(h * 0.36)], fill=(26, 30, 50))
    dr.rectangle([tx2 + 3, int(h * 0.44), tx2 + 6, int(h * 0.48)], fill=(255, 210, 120))
    dr.rectangle([tx2 + 13, int(h * 0.44), tx2 + 16, int(h * 0.48)], fill=(255, 210, 120))
    # two more interceptor trails with bright missile heads
    for (x0, y0, x1, y1) in ((0.10, 0.80, 0.22, 0.36), (0.80, 0.82, 0.88, 0.40)):
        dr.arc([int(w * x0) - 30, int(h * y1) - 20, int(w * x1) + 30, int(h * y0) + 10],
               200, 340, fill=(255, 190, 90), width=2)
        dr.ellipse([int(w * x1) - 3, int(h * y1) - 3, int(w * x1) + 3, int(h * y1) + 3],
                   fill=(255, 220, 140))
    # second, smaller explosion flash (right)
    ex2, ey2 = int(w * 0.86), int(h * 0.52)
    for (r, c) in ((7, (255, 120, 40)), (4, (255, 190, 90)), (2, (255, 240, 180))):
        dr.ellipse([ex2 - r, ey2 - r, ex2 + r, ey2 + r], fill=c)
    # warm city glow along the base
    dr.rectangle([0, int(h * 0.94), w, h], fill=(90, 70, 50))
    return img


def scene_hormuz(w, h):
    """#8 Hormuz — jet diving into the sea, drone rescue boat."""
    img, dr = scene_canvas(w, h)
    vgrad(img, (0, 0, w, int(h * 0.55)), (38, 58, 108), (240, 130, 80))
    cloud(dr, int(w * 0.10), int(h * 0.12), 6, (235, 238, 240))
    cloud(dr, int(w * 0.62), int(h * 0.08), 5, (235, 238, 240))
    vgrad(img, (0, int(h * 0.55), w, h), (52, 96, 132), (26, 60, 92))
    for yy in (0.62, 0.74, 0.88):
        y = int(h * yy)
        dr.line([(0, y), (w, y)], fill=(130, 165, 195), width=1)
    # diving jet silhouette
    jx, jy = int(w * 0.58), int(h * 0.34)
    dr.polygon([(jx - 26, jy - 6), (jx + 14, jy + 2), (jx - 26, jy + 8)], fill=(30, 32, 38))
    dr.polygon([(jx - 6, jy - 2), (jx + 2, jy - 14), (jx + 8, jy - 2)], fill=(30, 32, 38))
    dr.polygon([(jx - 14, jy + 4), (jx - 6, jy + 16), (jx + 0, jy + 4)], fill=(30, 32, 38))
    # smoke trail behind jet
    for i in range(3):
        xx = jx - 34 - i * 10
        dr.ellipse([xx, jy - 8 + i * 2, xx + 10, jy + 2 + i * 2], fill=(200, 200, 198))
    # splash where it will hit
    sx, sy = int(w * 0.66), int(h * 0.72)
    dr.polygon([(sx - 16, sy), (sx - 8, sy - 14), (sx - 2, sy), (sx + 6, sy - 10), (sx + 14, sy)],
               fill=(225, 236, 244))
    # drone boat
    bx, by = int(w * 0.14), int(h * 0.80)
    dr.polygon([(bx, by), (bx + 24, by), (bx + 20, by + 6), (bx + 4, by + 6)], fill=(200, 200, 195))
    dr.rectangle([bx + 8, by - 6, bx + 16, by], fill=(90, 100, 110))
    # low sun on the horizon + dusk clouds
    sun(dr, int(w * 0.88), int(h * 0.48), 7, (255, 200, 120), (240, 130, 60))
    cloud(dr, int(w * 0.08), int(h * 0.10), 6, (240, 170, 140))
    cloud(dr, int(w * 0.40), int(h * 0.06), 5, (235, 165, 135))
    # afterburner flame behind the diving jet
    jx2, jy2 = int(w * 0.58), int(h * 0.34)
    dr.polygon([(jx2 - 26, jy2 - 4), (jx2 - 40, jy2 + 2), (jx2 - 26, jy2 + 8)], fill=(255, 140, 40))
    dr.polygon([(jx2 - 26, jy2 - 2), (jx2 - 34, jy2 + 2), (jx2 - 26, jy2 + 6)], fill=(255, 210, 90))
    # taller splash column + spray droplets where it will hit
    sx2, sy2 = int(w * 0.66), int(h * 0.72)
    dr.polygon([(sx2 - 20, sy2), (sx2 - 10, sy2 - 20), (sx2 - 3, sy2), (sx2 + 6, sy2 - 14),
                (sx2 + 18, sy2)], fill=(225, 236, 244))
    for (dx, dy) in ((-22, -8), (20, -10), (24, -4)):
        dr.ellipse([sx2 + dx, sy2 + dy, sx2 + dx + 4, sy2 + dy + 4], fill=(230, 240, 248))
    # distant aircraft-carrier silhouette on the horizon
    cx2, cy2 = int(w * 0.06), int(h * 0.54)
    dr.rectangle([cx2, cy2, cx2 + 46, cy2 + 5], fill=(44, 48, 60))
    dr.rectangle([cx2 + 30, cy2 - 7, cx2 + 38, cy2], fill=(44, 48, 60))
    # drone-boat wake + mast light
    dr.line([(bx + 2, by + 6), (bx - 12, by + 10)], fill=(220, 235, 245), width=2)
    dr.line([(bx + 22, by + 6), (bx + 36, by + 10)], fill=(220, 235, 245), width=2)
    dr.rectangle([bx + 11, by - 12, bx + 13, by - 6], fill=(60, 66, 74))
    dr.ellipse([bx + 10, by - 14, bx + 14, by - 10], fill=(255, 220, 130))
    # more wave lines on the sea
    for yy in (0.68, 0.80, 0.92):
        y = int(h * yy)
        dr.line([(0, y), (w, y)], fill=(140, 175, 205), width=1)
    return img


def scene_court(w, h):
    """#9 New York — Manhattan federal courthouse with columns."""
    img, dr = scene_canvas(w, h)
    vgrad(img, (0, 0, w, int(h * 0.55)), (80, 150, 215), (205, 225, 240))
    # skyline behind
    for (bx, bw, bh) in ((0.02, 0.10, 0.30), (0.86, 0.12, 0.36)):
        dr.rectangle([int(w * bx), int(h * (0.62 - bh)), int(w * bx) + int(w * bw), int(h * 0.62)],
                     fill=(140, 150, 165))
    # courthouse
    cx0, cx1 = int(w * 0.20), int(w * 0.80)
    dr.rectangle([cx0, int(h * 0.34), cx1, int(h * 0.88)], fill=(224, 220, 208))
    dr.polygon([(cx0 - 6, int(h * 0.34)), ((cx0 + cx1) // 2, int(h * 0.16)), (cx1 + 6, int(h * 0.34))],
               fill=(200, 194, 178))
    for i in range(5):
        x = cx0 + 8 + i * int(w * 0.105)
        dr.rectangle([x, int(h * 0.40), x + 6, int(h * 0.82)], fill=(248, 246, 238))
    dr.rectangle([cx0, int(h * 0.82), cx1, int(h * 0.88)], fill=(180, 174, 160))
    # steps
    for i in range(2):
        dr.rectangle([cx0 - 8 - i * 4, int(h * (0.88 + i * 0.05)), cx1 + 8 + i * 4, int(h * (0.92 + i * 0.05))],
                     fill=(160, 154, 140))
    # white clouds + bright sun
    cloud(dr, int(w * 0.06), int(h * 0.10), 5, (250, 250, 250))
    cloud(dr, int(w * 0.70), int(h * 0.08), 4, (250, 250, 250))
    sun(dr, int(w * 0.88), int(h * 0.16), 5, (255, 230, 150), (250, 200, 110))
    # more skyline towers with windows behind the courthouse
    for (bx, bw, bh) in ((0.08, 0.08, 0.44), (0.82, 0.08, 0.48), (0.90, 0.06, 0.34)):
        x0 = int(w * bx)
        dr.rectangle([x0, int(h * (0.62 - bh)), x0 + int(w * bw), int(h * 0.62)],
                     fill=(120, 130, 148))
        for wy in range(3):
            dr.rectangle([x0 + 2, int(h * (0.58 - bh)) + wy * 6, x0 + 5,
                          int(h * (0.58 - bh)) + wy * 6 + 3], fill=(255, 220, 140))
    # US flag flying from the courthouse pediment
    fx2 = (cx0 + cx1) // 2
    dr.rectangle([fx2, int(h * 0.04), fx2 + 2, int(h * 0.16)], fill=(70, 70, 70))
    dr.rectangle([fx2 + 2, int(h * 0.05), fx2 + 18, int(h * 0.13)], fill=(240, 240, 235))
    for i in (0, 2):
        dr.rectangle([fx2 + 2, int(h * (0.05 + i * 0.027)), fx2 + 18, int(h * (0.05 + (i + 1) * 0.027))],
                     fill=(178, 44, 44))
    dr.rectangle([fx2 + 2, int(h * 0.05), fx2 + 8, int(h * 0.09)], fill=(40, 60, 110))
    # shadow side on the courthouse + trees flanking it
    dr.rectangle([int(w * 0.68), int(h * 0.34), cx1, int(h * 0.88)], fill=(200, 194, 178))
    for tx in (0.12, 0.88):
        x = int(w * tx)
        dr.polygon([(x, int(h * 0.60)), (x + 7, int(h * 0.74)), (x + 14, int(h * 0.60))],
                   fill=(50, 100, 60))
        dr.rectangle([x + 5, int(h * 0.74), x + 9, int(h * 0.86)], fill=(90, 66, 40))
    # people on the steps + a news camera on tripod
    for (fx, c) in ((0.30, (50, 50, 60)), (0.36, (120, 40, 40)), (0.66, (40, 70, 120))):
        qx, qy = int(w * fx), int(h * 0.94)
        dr.ellipse([qx, qy - 9, qx + 4, qy - 5], fill=(40, 38, 36))
        dr.rectangle([qx, qy - 5, qx + 4, qy + 3], fill=c)
    tx3, ty3 = int(w * 0.74), int(h * 0.92)
    dr.line([(tx3, ty3), (tx3 - 5, ty3 + 6)], fill=(40, 40, 40), width=2)
    dr.line([(tx3, ty3), (tx3 + 5, ty3 + 6)], fill=(40, 40, 40), width=2)
    dr.rectangle([tx3 - 4, ty3 - 6, tx3 + 4, ty3], fill=(30, 30, 34))
    return img


def scene_doha(w, h):
    """#10 Doha — forum stage, MI6 chief on big screen, audience."""
    img, dr = scene_canvas(w, h)
    vgrad(img, (0, 0, w, h), (52, 44, 66), (24, 22, 34))
    # big screen
    sx0, sx1 = int(w * 0.30), int(w * 0.70)
    sy0, sy1 = int(h * 0.10), int(h * 0.62)
    dr.rectangle([sx0 - 3, sy0 - 3, sx1 + 3, sy1 + 3], fill=(12, 12, 16))
    vgrad(img, (sx0, sy0, sx1, sy1), (70, 110, 160), (30, 50, 90))
    # figure on screen (head + shoulders)
    cx, cy = (sx0 + sx1) // 2, int(h * 0.32)
    dr.ellipse([cx - 7, cy - 8, cx + 7, cy + 8], fill=(220, 190, 160))
    dr.polygon([(cx - 14, sy1), (cx - 12, cy + 10), (cx + 12, cy + 10), (cx + 14, sy1)],
               fill=(40, 44, 54))
    dr.rectangle([cx - 2, cy + 10, cx + 2, sy1], fill=(120, 40, 40))
    # podium
    px = int(w * 0.14)
    dr.polygon([(px, int(h * 0.62)), (px + 16, int(h * 0.62)), (px + 13, int(h * 0.92)), (px + 3, int(h * 0.92))],
               fill=(120, 90, 60))
    dr.rectangle([px - 2, int(h * 0.58), px + 18, int(h * 0.63)], fill=(150, 116, 76))
    # stage lights
    for lx in (0.22, 0.78):
        dr.ellipse([int(w * lx) - 3, int(h * 0.08) - 3, int(w * lx) + 3, int(h * 0.08) + 3],
                   fill=(255, 230, 150))
        dr.polygon([(int(w * lx) - 2, int(h * 0.10)), (int(w * lx) + 2, int(h * 0.10)),
                    (int(w * lx) + 10, int(h * 0.60)), (int(w * lx) - 10, int(h * 0.60))],
                   fill=(255, 240, 180))
    # audience silhouettes
    for i in range(7):
        ax = int(w * (0.06 + i * 0.13))
        ay = int(h * 0.94)
        dr.ellipse([ax, ay - 10, ax + 7, ay - 3], fill=(10, 10, 14))
        dr.rectangle([ax - 1, ay - 3, ax + 8, ay + 4], fill=(10, 10, 14))
    # two more stage-light beams in warm + cool tones
    for (lx, c) in ((0.38, (255, 210, 130)), (0.62, (150, 190, 255))):
        dr.ellipse([int(w * lx) - 3, int(h * 0.06) - 3, int(w * lx) + 3, int(h * 0.06) + 3],
                   fill=(255, 235, 170))
        dr.polygon([(int(w * lx) - 2, int(h * 0.08)), (int(w * lx) + 2, int(h * 0.08)),
                    (int(w * lx) + 9, int(h * 0.58)), (int(w * lx) - 9, int(h * 0.58))],
                   fill=c)
    # phone screens glowing in the audience
    for (px, py) in ((0.12, 0.86), (0.34, 0.88), (0.58, 0.86), (0.80, 0.88), (0.92, 0.86)):
        dr.rectangle([int(w * px), int(h * py), int(w * px) + 4, int(h * py) + 6],
                     fill=(190, 220, 255))
    # flags flanking the stage (Qatar maroon + forum teal)
    for (fx, c) in ((0.04, (140, 30, 50)), (0.94, (30, 120, 120))):
        qx = int(w * fx)
        dr.rectangle([qx, int(h * 0.14), qx + 2, int(h * 0.60)], fill=(70, 70, 70))
        dr.rectangle([qx + 2, int(h * 0.16), qx + 16, int(h * 0.30)], fill=c)
    # faint Doha skyline behind the stage
    for (bx, bw, bh) in ((0.02, 0.08, 0.30), (0.90, 0.08, 0.36)):
        dr.rectangle([int(w * bx), int(h * (0.62 - bh)), int(w * bx) + int(w * bw), int(h * 0.62)],
                     fill=(40, 34, 52))
    # warm stage wash across the floor
    dr.rectangle([0, int(h * 0.92), w, h], fill=(90, 70, 90))
    return img


def scene_golf(w, h):
    """#11 Melbourne — Niemann mid-swing at Kingston Heath."""
    img, dr = scene_canvas(w, h)
    vgrad(img, (0, 0, w, int(h * 0.55)), (90, 150, 210), (255, 205, 130))
    sun(dr, int(w * 0.80), int(h * 0.18), 6, (255, 225, 150), (250, 195, 110))
    cloud(dr, int(w * 0.10), int(h * 0.12), 5, (240, 242, 245))
    # trees
    for tx in (0.06, 0.14, 0.90):
        x = int(w * tx)
        dr.polygon([(x, int(h * 0.28)), (x + 8, int(h * 0.46)), (x + 16, int(h * 0.28))],
                   fill=(40, 90, 50))
        dr.rectangle([x + 6, int(h * 0.46), x + 10, int(h * 0.56)], fill=(90, 66, 40))
    # fairway
    vgrad(img, (0, int(h * 0.55), w, h), (96, 160, 80), (60, 120, 55))
    dr.polygon([(0, int(h * 0.62)), (w, int(h * 0.58)), (w, h), (0, h)], fill=(110, 175, 92))
    # flag + hole
    fx = int(w * 0.78)
    dr.rectangle([fx, int(h * 0.60), fx + 2, int(h * 0.86)], fill=(240, 240, 240))
    dr.polygon([(fx + 2, int(h * 0.60)), (fx + 14, int(h * 0.64)), (fx + 2, int(h * 0.68))],
               fill=(220, 60, 50))
    dr.ellipse([fx - 5, int(h * 0.86), fx + 7, int(h * 0.90)], fill=(20, 30, 20))
    # golfer mid-swing
    gx, gy = int(w * 0.38), int(h * 0.82)
    dr.ellipse([gx, gy - 22, gx + 7, gy - 15], fill=(30, 30, 34))
    dr.polygon([(gx + 1, gy - 15), (gx + 6, gy - 15), (gx + 8, gy - 2), (gx - 1, gy - 2)],
               fill=(40, 70, 130))
    dr.polygon([(gx + 1, gy - 2), (gx + 4, gy - 2), (gx + 6, gy + 6), (gx + 0, gy + 6)],
               fill=(30, 30, 34))
    dr.line([(gx + 6, gy - 12), (gx + 20, gy - 24)], fill=(120, 100, 70), width=2)
    dr.ellipse([gx + 22, gy - 2, gx + 25, gy + 1], fill=(250, 250, 250))
    # bigger glowing sun + drifting clouds
    sun(dr, int(w * 0.80), int(h * 0.18), 8, (255, 225, 150), (250, 195, 110))
    cloud(dr, int(w * 0.10), int(h * 0.10), 5, (245, 245, 248))
    cloud(dr, int(w * 0.55), int(h * 0.08), 4, (245, 245, 248))
    # more trees along the fairway edge
    for tx in (0.06, 0.14, 0.22, 0.86, 0.94):
        x = int(w * tx)
        dr.polygon([(x, int(h * 0.26)), (x + 8, int(h * 0.46)), (x + 16, int(h * 0.26))],
                   fill=(40, 90, 50))
        dr.rectangle([x + 6, int(h * 0.46), x + 10, int(h * 0.56)], fill=(90, 66, 40))
    # fairway mowing stripes (alternating light/dark green bands)
    for i in range(4):
        y0 = int(h * (0.62 + i * 0.09))
        dr.rectangle([0, y0, w, y0 + int(h * 0.045)], fill=(104, 168, 88) if i % 2 == 0 else (88, 150, 74))
    # sand bunker near the flag
    dr.ellipse([int(w * 0.62), int(h * 0.78), int(w * 0.74), int(h * 0.88)], fill=(232, 214, 170))
    # ball in flight with a dotted trail from the club
    bx2, by2 = int(w * 0.62), int(h * 0.30)
    for i in range(6):
        t = i / 5
        dx = int(w * (0.44 + t * 0.18))
        dy = int(h * (0.62 - t * 0.34))
        dr.ellipse([dx - 1, dy - 1, dx + 1, dy + 1], fill=(250, 250, 250))
    dr.ellipse([bx2 - 2, by2 - 2, bx2 + 2, by2 + 2], fill=(255, 255, 255))
    # caddie with golf bag beside the golfer
    cx2, cy2 = int(w * 0.22), int(h * 0.82)
    dr.ellipse([cx2, cy2 - 20, cx2 + 6, cy2 - 14], fill=(30, 30, 34))
    dr.rectangle([cx2, cy2 - 14, cx2 + 6, cy2], fill=(200, 60, 50))
    dr.rectangle([cx2 + 8, cy2 - 16, cx2 + 14, cy2 + 2], fill=(40, 60, 40))
    # distant clubhouse silhouette
    hx2 = int(w * 0.46)
    dr.rectangle([hx2, int(h * 0.42), hx2 + 26, int(h * 0.55)], fill=(120, 100, 80))
    dr.polygon([(hx2 - 2, int(h * 0.42)), (hx2 + 13, int(h * 0.32)), (hx2 + 28, int(h * 0.42))],
               fill=(90, 70, 55))
    return img


SCENES = {1: scene_reko, 2: scene_fujairah, 3: scene_fujian, 4: scene_forthood,
          5: scene_gambia, 6: scene_gaza, 7: scene_riyadh, 8: scene_hormuz,
          9: scene_court, 10: scene_doha, 11: scene_golf}

# ---------------------------------------------------------------- story data
# Place labels are short English forms (country suffix dropped where the
# place alone is unambiguous; EN spellings). This keeps every supporter line
# on one line — the full "PLACE, COUNTRY" forms do not fit a 214px column
# even with an empty sentence (e.g. MALANG, INDONESIA alone is 222px).

HEROES = [
    dict(n=1, place="REKO DIQ, PAKISTAN", field="CONFLICT", region="ASIA",
         cert="CONFIRMED", title="Mine siege ends, 16 dead",
         sub="BLF gunmen storm Barrick mine; 1,000+ rescued",
         why="First attack on a major foreign-owned mine. Siege ended Saturday; 1,000+ rescued, 14 wounded.",
         src="Reuters · CNN · BBC · AP"),
    dict(n=2, place="FUJAIRAH, UAE", field="CONFLICT", region="MIDDLE EAST",
         cert="CONFIRMED", title="Tanker hit off Fujairah",
         sub="Desh Viraat struck 04:56 UTC; 33 crew safe",
         why="Four tankers hit in two days. One crew killed; Desh Viraat hit 04:56 UTC, 33 crew safe.",
         src="UKMTO · Reuters · AFP"),
    dict(n=3, place="FUJIAN, CHINA", field="DISASTER", region="ASIA",
         cert="CONFIRMED", title="Tunnel fire kills 26",
         sub="Truck blaze traps bus in Jikeng tunnel",
         why="Deadliest road tunnel fire in years. 26 bus passengers dead; 10 injured, five detained.",
         src="CCTV/Xinhua · Reuters · AFP"),
]

PANELS = [
    dict(n=4, place="FORT HOOD, TEXAS", field="JUSTICE", region="AMERICAS",
         cert="CONFIRMED", title="Firing squad executes Hasan",
         sub="First US military execution since 1961. First firing squad since 1945.",
         src="CNN · AP · Reuters · USA Today"),
    dict(n=5, place="BANJUL, GAMBIA", field="POLITICS", region="AFRICA",
         cert="CONFIRMED", title="Gambia votes with marbles",
         sub="Barrow wins third term, 39.25% of vote. 1,146,474 voters; only marble ballot in the world.",
         src="Reuters · AP · Afrikeye"),
    dict(n=6, place="GAZA", field="HUMANITARIAN", region="MIDDLE EAST",
         cert="CONFIRMED", title="Floods swamp Gaza camps",
         sub="12 camps flooded; meningitis spreads. 4,000+ affected; 570 meningitis cases since October.",
         src="Al Jazeera · WHO · AP"),
    dict(n=7, place="RIYADH", field="CONFLICT", region="MIDDLE EAST",
         cert="CONFIRMED", title="Riyadh intercepts missiles",
         sub="Saudi coalition downs Houthi drones. Missile stopped over Riyadh; coalition vows revenge.",
         src="Reuters · SPA"),
    dict(n=8, place="HORMUZ", field="CONFLICT", region="MIDDLE EAST",
         cert="CLAIM", title="Iran blames US for F-16 loss",
         sub="Tehran claims friendly fire downed jet. Iran says a US jet shot its own F-16; pilot survived.",
         src="Reuters · One Turn"),
    dict(n=9, place="NEW YORK", field="JUSTICE", region="AMERICAS",
         cert="CONFIRMED", title="Mangione seeks 25-year cap",
         sub="Sentencing set for 18 December. Mangione asks for 25-year cap in Saturday filing.",
         src="Reuters"),
    dict(n=10, place="DOHA, QATAR", field="CONFLICT", region="MIDDLE EAST",
         cert="CONFIRMED", title="MI6: 600,000 Russians dead",
         sub="Highest Western toll estimate yet. MI6: 1.6 million total casualties; 50,000 a month.",
         src="CNN · AP"),
    dict(n=11, place="MELBOURNE", field="SPORT", region="OCEANIA",
         cert="CONFIRMED", title="Niemann leads by four",
         sub="66, \u221213 at Australian Open. Niemann leads by four, McIlroy nine back.",
         src="Reuters · AFP"),
]

# supporters: (num, place, cert, sentence, source)
SUPPORTERS = [
    (12, "BEIJING", "CONFIRMED", "Tianwen-2 samples asteroid", "CNSA"),
    (13, "ABU DHABI", "REPORTED", "talks fail", "Nexus"),
    (14, "MOSCOW", "REPORTED", "summons", "One Turn"),
    (15, "ZAPORIZHZHIA", "CONFIRMED", "local truce begins", "TASS"),
    (16, "BEIRUT", "REPORTED", "tense protest", "One Turn"),
    (17, "PAPUA", "REPORTED", "riot toll hits 62", "BBC"),
    (18, "MALANG", "REPORTED", "bully probe", "Horizon"),
    (19, "LONDON", "CONFIRMED", "control AI or extinction", "BBC"),
    (20, "FARASAN", "CONFIRMED", "Houthi missile hits port", "SPA"),
    (21, "LONDON", "CONFIRMED", "Chelsea rout Liverpool 3\u20130", "Reuters"),
    (22, "USA", "REPORTED", "travel chaos hits US", "Nexus"),
    (23, "ENGLAND", "CONFIRMED", "Trump beats O'Sullivan", "BBC"),
    (24, "BAHAMAS", "CONFIRMED", "Woods shoots 75 in return", "AFP"),
    (25, "WALES", "CONFIRMED", "Rees-Zammit hurt, Wales worry", "BBC"),
    (26, "LONDON", "CONFIRMED", "Batman bike sells \u00a3567k", "BBC"),
    (27, "ENGLAND", "CONFIRMED", "Toone returns to England", "BBC"),
    (28, "AUSTRALIA", "CONFIRMED", "Bancroft in Test frame", "BBC"),
    (29, "NORWICH", "CONFIRMED", "Jackman buys into Norwich", "BBC"),
    (30, "S. AFRICA", "REPORTED", "ANC back", "BBC"),
    (31, "ITALY", "REPORTED", "limoncello probe", "BBC"),
    (32, "LONDON", "REPORTED", "Machina push", "BBC"),
    (33, "TEHRAN", "REPORTED", "summit opens", "GMV"),
    (34, "SEOUL", "REPORTED", "slur row erupts", "Jetcopter"),
    (35, "WASHINGTON", "CONFIRMED", "Trump backs Huang", "BBC"),
    (36, "NEW YORK", "CONFIRMED", "US stocks fall on AI fears", "Horizon"),
    (37, "SANAA", "REPORTED", "coalition bombs", "AP"),
    (38, "UK", "CONFIRMED", "heart surgeon sacked over 7 deaths", "BBC"),
    (39, "UK", "CONFIRMED", "pension sites back online", "BBC"),
    (40, "WASHINGTON", "REPORTED", "cuts", "Medium"),
    (41, "KYIV", "CONFIRMED", "Russia hits Kaniv dam; 12+ dead", "Reuters"),
]

PINS = ["REKO DIQ", "FUJAIRAH", "FUJIAN", "FORT HOOD", "BANJUL", "GAZA",
        "RIYADH", "HORMUZ", "NEW YORK", "DOHA", "MELBOURNE"]
PIN_LONLAT = [(62.2, 29.1), (56.3, 25.1), (118.0, 26.0), (-97.8, 31.1),
              (-16.6, 13.5), (34.5, 31.5), (46.7, 24.7), (56.5, 26.5),
              (-74.0, 40.7), (51.5, 25.3), (145.0, -37.8)]

TIMELINE = [
    ("00:30", "Reko Diq attack"),
    ("03:00", "Zaporizhzhia ceasefire"),
    ("04:56", "Tanker hit off Fujairah"),
    ("08:00", "Gambia polls open"),
    ("12:30", "Chelsea\u2013Liverpool kick-off"),
    ("19:17", "Hasan declared dead"),
]

STRIP = [
    ("600.000", "RUSSIAN SOLDIERS KILLED"),
    ("1.146.474", "GAMBIA VOTERS"),
    ("1.000+", "REKO DIQ RESCUED"),
    ("26", "FUJIAN DEAD"),
    ("1945", "FIRING SQUAD"),
    ("\u221213", "NIEMANN"),
]

DECK = ("Reko Diq mine attack kills 16 \u00b7 Fujairah tanker hit \u00b7 "
        "Fujian tunnel fire kills 26 \u00b7 Fort Hood firing squad executes Hasan")

# ---------------------------------------------------------------- cards
def draw_card(dr, img, x, y, w, h, story, hero):
    rounded(dr, [x, y, x + w, y + h], 4, outline=LINE, width=1)
    pad = 6
    ih = 115 if hero else 50
    ix, iy = x + pad, y + pad
    iw = w - 2 * pad
    scene = SCENES[story["n"]](iw, ih)
    img.paste(scene, (ix, iy))
    if hero:
        num_circle(dr, ix + 16, iy + 16, 11, story["n"])
    else:
        num_circle(dr, ix + 16, iy + 16, 11, story["n"])
    # location line + certainty chip (chip flush right, measured first)
    ly = iy + ih + 4 if hero else iy + ih + 3
    loc = story["place"] + " \u00b7 " + story["field"]
    dr.text((x + pad, ly), loc, font=fb(9), fill=REGION[story["region"]], anchor="la")
    cw = int(tw(fb(8), story["cert"])) + 10
    chip(dr, x + w - pad - cw, ly - 1, story["cert"], CERT[story["cert"]])
    # title
    ty = ly + 15 if hero else ly + 15
    dr.text((x + pad, ty), story["title"], font=fb(12) if hero else fb(10),
            fill=INK, anchor="la")
    # subtitle (1 line hero, 2 lines panel — natural greedy wrap)
    sy = ty + (15 if hero else 13)
    sfont = fr(9) if hero else fr(8)
    for i, ln in enumerate(wrap(sfont, story["sub"], iw)):
        dr.text((x + pad, sy + i * (12 if hero else 11)), ln, font=sfont,
                fill=INK, anchor="la")
    # why (heroes only, 2 lines — natural greedy wrap)
    if hero:
        wy = sy + 15
        for i, ln in enumerate(wrap(fr(9), story["why"], iw)):
            dr.text((x + pad, wy + i * 12), ln, font=fr(9), fill=INK, anchor="la")
    # source line, bottom-aligned
    dr.text((x + pad, y + h - pad - 10), story["src"], font=fr(8), fill=GREY, anchor="la")

# ---------------------------------------------------------------- masthead
def draw_masthead(dr):
    # row 1: title (left) + counts (right)
    dr.text((MX, 14), "THE WORLD IN ONE DAY", font=fb(18), fill=AKSEL, anchor="la")
    counts = "41 STORIES \u2022 6 REGIONS \u2022 13 FIELDS"
    dr.text((RX, 15), counts, font=fb(10), fill=INK, anchor="ra")
    # row 2: big date (main text colour — navy deleted), CENTERED
    dr.text(((MX + RX) / 2, 32), "SATURDAY 5 DECEMBER 2026", font=fb(30), fill=INK, anchor="ma")
    # deck (new): one line, regular 12, AKSEL, must fit 16..1008
    dw = tw(fr(12), DECK)
    if dw > 992:
        print("WARNING: deck too wide:", dw)
    dr.text(((MX + RX) / 2, 73), DECK, font=fr(12), fill=AKSEL, anchor="ma")
    # big-numbers strip: tinted band (41px, x=16..1008) + 6 items,
    # value (AKSEL bold) over label (GREY bold), centred in band
    dr.rectangle([MX, 92, RX, 133], fill=ZEBRA)
    # flexible horizontal layout: each item as wide as its content
    # (wider of value/label), equal gaps, spanning x=32..992 (16px inset
    # from the band edges so the outer items do not touch the borders)
    widths = [max(tw(fb(16), val), tw(fb(8), lab)) for val, lab in STRIP]
    gap = (960 - sum(widths)) / 5.0
    x = 32
    for (val, lab), w in zip(STRIP, widths):
        cx = x + w / 2
        dr.text((cx, 97), val, font=fb(16), fill=AKSEL, anchor="ma")
        dr.text((cx, 116), lab, font=fb(8), fill=GREY, anchor="ma")
        x += w + gap
    # timeline: thick AKSEL bar + label + 6 events, equal gaps
    ty = 139
    dr.rectangle([MX, ty, MX + 4, ty + 20], fill=AKSEL)
    lab = "SATURDAY"
    lx = MX + 12
    dr.text((lx, ty + 10), lab, font=fb(9), fill=INK, anchor="lm")
    lx += int(tw(fb(9), lab)) + 4
    dr.text((lx, ty + 10), "IN UTC", font=fb(9), fill=INK, anchor="lm")
    lx += int(tw(fb(9), "IN UTC")) + 14
    # flexible horizontal layout: each event as wide as its content
    # (time + 4 + desc), equal gaps, spanning lx..RX
    widths = [tw(fb(9), t) + 4 + tw(fr(8), desc) for t, desc in TIMELINE]
    gap = (RX - lx - sum(widths)) / 5.0
    ex = lx
    for (t, desc), w in zip(TIMELINE, widths):
        dr.text((ex, ty + 10), t, font=fb(9), fill=AKSEL, anchor="lm")
        tx = ex + tw(fb(9), t) + 4
        dr.text((tx, ty + 10), desc, font=fr(8), fill=INK, anchor="lm")
        ex += w + gap


# ---------------------------------------------------------------- map + band
def load_coast():
    with open(HERE / "coast.json") as fh:
        return json.load(fh)


def draw_map(dr, x, y, w, h):
    """Equirectangular world map, lon -180..180, lat 90..-60."""
    dr.rectangle([x, y, x + w, y + h], fill=MAP_OCEAN)
    for poly in load_coast():
        pts = [((lon + 180) / 360.0 * w + x, (90 - lat) / 150.0 * h + y)
               for lon, lat in poly]
        dr.polygon(pts, fill=MAP_LAND)
    # Pin positions (map coords), then iterative relaxation so the dense
    # Gulf cluster (#1 Reko Diq, #2 Fujairah, #7 Riyadh, #8 Hormuz,
    # #10 Doha — all within ~10px) does not hide any number. Pins are
    # pushed apart until >=13px from each other, capped at 20px drift
    # from the true position, so all 11 numbers stay readable.
    true_pos = []
    for lon, lat in PIN_LONLAT:
        true_pos.append(((lon + 180) / 360.0 * w + x, (90 - lat) / 150.0 * h + y))
    pts = [list(p) for p in true_pos]
    for _ in range(200):
        moved = False
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx = pts[i][0] - pts[j][0]
                dy = pts[i][1] - pts[j][1]
                d = (dx * dx + dy * dy) ** 0.5
                if d < 13 and d > 0.01:
                    push = (13 - d) / 2
                    ux, uy = dx / d, dy / d
                    pts[i][0] += ux * push
                    pts[i][1] += uy * push
                    pts[j][0] -= ux * push
                    pts[j][1] -= uy * push
                    moved = True
                elif d <= 0.01:
                    pts[j][0] += 5
                    pts[j][1] += 5
                    moved = True
        if not moved:
            break
    for i in range(len(pts)):
        tx, ty = true_pos[i]
        dx, dy = pts[i][0] - tx, pts[i][1] - ty
        d = (dx * dx + dy * dy) ** 0.5
        if d > 20:
            pts[i][0] = tx + dx / d * 20
            pts[i][1] = ty + dy / d * 20
    for i, (px, py) in enumerate(pts, start=1):
        dr.ellipse([px - 6, py - 6, px + 6, py + 6], fill=AKSEL)
        dr.text((px, py), str(i), font=fb(8), fill=PUTIH, anchor="mm")


def pin_list_lines(dr, size):
    """Greedy wrap of pin items into lines within 324px; returns (lines, total_w)."""
    fnum, fplace = fb(size), fr(size)
    items = []
    for i, name in enumerate(PINS, start=1):
        items.append((str(i), name))
    sep_w = tw(fplace, " \u00b7 ")
    lines, cur, cur_w = [], [], 0
    total = 0
    for num, name in items:
        iw = tw(fnum, num) + 3 + tw(fplace, name)
        add = iw if not cur else sep_w + iw
        if cur and cur_w + add > 324:
            lines.append(cur)
            cur, cur_w = [(num, name)], iw
        else:
            cur.append((num, name))
            cur_w += add
        total += iw
    if cur:
        lines.append(cur)
    total += sep_w * (len(items) - 1)
    return lines, total


def draw_pin_list(dr, x, y):
    # Always exactly 2 lines: drop to size 8 when size 9 wraps to 3 lines
    # (total-width rule alone is not sufficient — item boundaries matter).
    lines, total = pin_list_lines(dr, 9)
    size = 9
    if total > 648 or len(lines) > 2:
        lines, total = pin_list_lines(dr, 8)
        size = 8
    if len(lines) > 2:
        print("WARNING: pin list still >2 lines at size 8:", len(lines))
    fnum, fplace = fb(size), fr(size)
    cy = y
    for line in lines:
        cx = x
        for j, (num, name) in enumerate(line):
            if j:
                dr.text((cx, cy), " \u00b7 ", font=fplace, fill=INK, anchor="la")
                cx += tw(fplace, " \u00b7 ")
            dr.text((cx, cy), num, font=fnum, fill=AKSEL, anchor="la")
            cx += tw(fnum, num) + 3
            dr.text((cx, cy), name, font=fplace, fill=INK, anchor="la")
            cx += tw(fplace, name)
        cy += 12
    return cy

# ---------------------------------------------------------------- supporters + band
SUP_COLS = [(348, 214), (570, 214), (792, 216)]


def draw_supporter_row(dr, x, w, y, story):
    n, place, cert, sent, src = story
    base = y + 16  # shared baseline
    cx = x
    dr.text((cx, base), str(n), font=fb(9), fill=AKSEL, anchor="ls")
    cx += tw(fb(9), str(n)) + 3
    dr.text((cx, base), place, font=fb(9), fill=INK, anchor="ls")
    cx += tw(fb(9), place)
    if cert in ("REPORTED", "CLAIM"):
        dr.text((cx, base), " " + cert, font=fb(9), fill=CERT[cert], anchor="ls")
        cx += tw(fb(9), " " + cert)
    dr.text((cx, base), ": " + sent, font=fr(8), fill=INK, anchor="ls")
    cx += tw(fr(8), ": " + sent)
    dr.text((cx, base), " \u00b7 " + src, font=fr(8), fill=GREY, anchor="ls")


def supporter_line_width(story):
    n, place, cert, sent, src = story
    w = tw(fb(9), str(n)) + 3 + tw(fb(9), place)
    if cert in ("REPORTED", "CLAIM"):
        w += tw(fb(9), " " + cert)
    w += tw(fr(8), ": " + sent)
    w += tw(fr(8), " \u00b7 " + src)
    return w


def draw_band(dr):
    # titles (same baseline, y=663 top)
    dr.text((MX, 663), "WHERE IT HAPPENED", font=fb(12), fill=INK, anchor="la")
    tw1 = tw(fb(12), "WHERE IT HAPPENED")
    dr.text((MX + tw1, 674), " Pin mark #1 \u2013 11", font=fr(9), fill=GREY, anchor="ls")
    st = "ALSO ON SATURDAY 5 DECEMBER 2026"
    dr.text((348, 663), st, font=fb(12), fill=INK, anchor="la")
    dr.text((348 + tw(fb(12), st), 674), "  Each with its source", font=fr(9),
            fill=GREY, anchor="ls")
    # map
    draw_map(dr, MX, 682, 324, 185)
    # pin list (2 lines, starts 6px below map)
    end_y = draw_pin_list(dr, MX, 873)
    # "Other stories" — aligned with supporter #21 (row 10, baseline 914)
    dr.text((MX, 914), "Other stories #12 \u2013 41 \u2192", font=fb(9), fill=AKSEL, anchor="ls")
    # supporters: 3 columns x 10 rows of 24px, rows start y=682
    for ci, (cx, cw) in enumerate(SUP_COLS):
        for ri in range(10):
            story = SUPPORTERS[ci * 10 + ri]
            ry = 682 + ri * 24
            if story[0] % 2 == 0:
                dr.rectangle([cx, ry, cx + cw, ry + 24], fill=ZEBRA)
            draw_supporter_row(dr, cx, cw, ry, story)


# ---------------------------------------------------------------- mastfoot
def wrap_rich(segments, max_w):
    """Greedy word wrap over (text, font, color) segments.
    Returns list of lines; each line is a list of (word, font, color)."""
    words = []
    for text, font, color in segments:
        for wd in text.split(" "):
            if wd != "":
                words.append((wd, font, color))
    lines, cur, cur_w = [], [], 0
    space_w = {}
    for wd, font, color in words:
        ww = tw(font, wd)
        sw = tw(font, " ")
        add = ww if not cur else sw + ww
        if cur and cur_w + add > max_w:
            lines.append(cur)
            cur, cur_w = [(wd, font, color)], ww
        else:
            cur.append((wd, font, color))
            cur_w += add
    if cur:
        lines.append(cur)
    return lines


def draw_datecheck(dr):
    x0, y0, x1, y1 = MX, 927, RX, 978
    rounded(dr, [x0, y0, x1, y1], 2, outline=FRAME, width=1)
    F9, B9 = fr(9), fb(9)
    segs = [
        ("DATE CHECK", B9, AKSEL),
        (" ", F9, INK), ("IN", B9, INK),
        (" Saturday, 5 December 2026", F9, INK), (":", F9, INK),
        (" All 41 stories above (#1\u201341); Reko Diq and Fujian began overnight,"
         " their outcomes are 5 December. Other dates, leave ", F9, INK),
        ("OUT", B9, INK), (":", F9, INK), (" ", F9, INK),
        ("1 Dec", F9, AKSEL), (" \u2014 Buffett died", F9, INK), (" \u00b7 ", F9, INK),
        ("2 Dec", F9, AKSEL), (" \u2014 2\u00b0C record, Sarov blast, UBL proposal", F9, INK),
        (" \u00b7 ", F9, INK),
        ("3 Dec", F9, AKSEL), (" \u2014 Ethiopia constitution, UBL response", F9, INK),
        (" \u00b7 ", F9, INK),
        ("4 Dec", F9, AKSEL),
        (" \u2014 Waltz, Lagarde, Trump $1.5T speech, Artex report, Tunisia boat,"
         " Kyiv mall, F-16, jobs report, Bolton verdict, Billie Holiday pardon",
         F9, INK), (" \u00b7 ", F9, INK),
        ("19 Nov", F9, AKSEL), (" \u2014 Denmark/Greenland vote.", F9, INK),
    ]
    lines = wrap_rich(segs, (x1 - 9) - 25)
    if len(lines) > 3:
        print("WARNING: Date Check wraps to", len(lines), "lines (box fits 3)")
    lh = 12
    total_h = len(lines) * lh
    base0 = y0 + (51 - total_h) // 2 + 10
    for li, line in enumerate(lines):
        cx = 25
        base = base0 + li * lh
        for wd, font, color in line:
            dr.text((cx, base), wd, font=font, fill=color, anchor="ls")
            cx += tw(font, wd) + tw(font, " ")


def draw_howsure(dr):
    cy = 985 + 12  # vertical centre of the 25px band
    dr.rectangle([MX, 985, MX + 4, 1010], fill=AKSEL)
    cx = MX + 12
    dr.text((cx, cy), "HOW SURE", font=fb(10), fill=INK, anchor="lm")
    cx += int(tw(fb(10), "HOW SURE")) + 14
    descs = [("OFFICIAL", "authority's own record"),
             ("CONFIRMED", "two or more outlets"),
             ("REPORTED", "one outlet or witness"),
             ("CLAIM", "one side, unverified")]
    for name, desc in descs:
        cw = chip(dr, cx, cy - 7, name, CERT[name])
        cx += cw + 4
        dr.text((cx, cy), desc, font=fr(8), fill=INK, anchor="lm")
        cx += int(tw(fr(8), desc)) + 14
    dr.text((RX, cy), "Time UTC \u2022 Scenes are drawings, not photos",
            font=fr(8), fill=GREY, anchor="rm")


# ---------------------------------------------------------------- main draw
def draw():
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img)
    draw_masthead(dr)
    # heroes (3 across)
    hx = [(16, 326), (348, 327), (681, 327)]
    for (x, w), st in zip(hx, HEROES):
        draw_card(dr, img, x, 172, w, 212, st, hero=True)
    # panels (2 rows x 4)
    px = [(16, 243), (265, 244), (515, 243), (764, 244)]
    for i, st in enumerate(PANELS):
        x, w = px[i % 4]
        y = 390 if i < 4 else 523
        draw_card(dr, img, x, y, w, 127, st, hero=False)
    draw_band(dr)
    draw_datecheck(dr)
    draw_howsure(dr)
    return img


def main():
    img = draw()
    img.save(OUT, format="PNG")
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    main()
