#!/usr/bin/env python3
"""Draw the news-image-20261127 entry: a 1024x1024 broadsheet of Friday 27 November 2026.
Deterministic: no randomness, no clock, no network. PIL only.
Run: python3 draw.py  -> writes entry.png beside this file.
"""
from PIL import Image, ImageDraw, ImageFont
import math, os

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# ---------- palette ----------
INK      = (24, 28, 38)      # near-black blue
PAPER    = (250, 246, 236)   # warm paper
NAVY     = (16, 32, 64)
NAVY2    = (23, 48, 92)
RED      = (178, 34, 34)
GOLD     = (201, 148, 42)
TEAL     = (0, 110, 110)
GREEN    = (34, 120, 60)
GREY     = (90, 96, 108)
LGREY    = (214, 210, 198)
WHITE    = (255, 255, 255)
SKY      = (168, 200, 228)
SEA      = (52, 110, 160)

REGION_COLORS = {
    "EUROPE":    (31, 78, 160),
    "MIDDLE EAST": (176, 92, 20),
    "AFRICA":    (146, 44, 92),
    "ASIA":      (178, 34, 34),
    "AMERICAS":  (24, 110, 70),
    "OCEANIA":   (110, 60, 160),
    "GLOBAL":    (70, 76, 90),
}

# ---------- fonts ----------
FONT_DIRS = ["/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/truetype/liberation/",
             "/usr/share/fonts/truetype/noto/", "/usr/share/fonts/truetype/"]
def font(names, size):
    for d in FONT_DIRS:
        for n in names:
            p = d + n
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()

SERIF_B = ["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf", "NotoSerif-Bold.ttf"]
SERIF   = ["DejaVuSerif.ttf", "LiberationSerif-Regular.ttf", "NotoSerif-Regular.ttf"]
SANS_B  = ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "NotoSans-Bold.ttf"]
SANS    = ["DejaVuSans.ttf", "LiberationSans-Regular.ttf", "NotoSans-Regular.ttf"]
SANS_I  = ["DejaVuSans-Oblique.ttf", "LiberationSans-Italic.ttf", "NotoSans-Italic.ttf"]

def F(kind, size):
    return font({"serif_b": SERIF_B, "serif": SERIF, "sans_b": SANS_B,
                 "sans": SANS, "sans_i": SANS_I}[kind], size)

img = Image.new("RGB", (W, H), PAPER)
dr = ImageDraw.Draw(img)

def text(x, y, s, fnt, fill=INK, anchor="la"):
    dr.text((x, y), s, font=fnt, fill=fill, anchor=anchor)

def tw(s, fnt):
    return dr.textlength(s, font=fnt)

def wrap(s, fnt, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(t, fnt) <= maxw:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def para(x, y, s, fnt, maxw, fill=INK, leading=1.18, max_lines=99):
    lines = wrap(s, fnt, maxw)[:max_lines]
    lh = fnt.size * leading
    for ln in lines:
        text(x, y, ln, fnt, fill)
        y += lh
    return y

def rect(x0, y0, x1, y1, fill=None, outline=None, width=1):
    dr.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=width)

def chip(x, y, s, bg, fg=WHITE, fnt=None, pad=5):
    fnt = fnt or F("sans_b", 10)
    w = tw(s, fnt) + pad * 2
    rect(x, y, x + w, y + fnt.size + 7, fill=bg)
    text(x + pad, y + 3, s, fnt, fg)
    return x + w

def badge(x, y, s, bg):
    return chip(x, y, s, bg, WHITE, F("sans_b", 9), 4)

def panel(x, y, w, h, fill=WHITE):
    rect(x, y, x + w, y + h, fill=fill, outline=LGREY, width=1)

def story_head(x, y, num, place, tag, tagbg, w):
    """Numbered story header strip: number disc + place + tag chip."""
    dr.ellipse([x, y, x + 17, y + 17], fill=NAVY)
    text(x + 8.5, y + 2, str(num), F("sans_b", 11), WHITE, "ma")
    chip_w = tw(tag, F("sans_b", 9)) + 8 if tag else 0
    pf = F("sans_b", 11)
    avail = w - 21 - chip_w - 4
    orig = place
    while place and tw(place, pf) > avail:
        place = place[:-1]
    if place != orig and place:
        place = place[:-1] + "…"
    text(x + 21, y + 2, place, pf, INK)
    if tag:
        chip(x + w - chip_w, y, tag, tagbg, WHITE, F("sans_b", 9), 4)
    return y + 21

# ---------- scene painters (small drawn illustrations) ----------
def scene_seats(x, y, w, h, blocs):
    """Parliament semicircle. blocs: list of (seats, color)."""
    total = sum(b[0] for b in blocs)
    cx, cy = x + w / 2, y + h - 4
    rows = 5
    # distribute seats over rows (outer rows hold more)
    weights = [1.0 + 0.35 * i for i in range(rows)]
    wsum = sum(weights)
    per_row = [max(1, round(total * wt / wsum)) for wt in weights]
    per_row[0] += total - sum(per_row)
    # flatten bloc seats into a queue of colors
    queue = []
    for n, c in blocs:
        queue += [c] * n
    qi = 0
    for r in range(rows):
        radius = 14 + r * ((min(w, 2 * h) / 2 - 16) / max(rows - 1, 1))
        n = per_row[r]
        for i in range(n):
            ang = math.pi * (i + 0.5) / n
            px = cx + radius * math.cos(ang)
            py = cy - radius * math.sin(ang)
            col = queue[qi] if qi < len(queue) else GREY
            qi += 1
            dr.ellipse([px - 2.6, py - 2.6, px + 2.6, py + 2.6], fill=col)

def scene_chart(x, y, w, h, pts, line_col=GREEN, fill_col=(200, 232, 205), label=None):
    rect(x, y, x + w, y + h, fill=(246, 248, 250), outline=LGREY)
    pad = 6
    x0, y0, x1, y1 = x + pad, y + pad, x + w - pad, y + h - pad
    lo, hi = min(pts), max(pts)
    span = (hi - lo) or 1
    xy = []
    for i, p in enumerate(pts):
        px = x0 + (x1 - x0) * i / (len(pts) - 1)
        py = y1 - (y1 - y0) * (p - lo) / span
        xy.append((px, py))
    dr.polygon(xy + [(x1, y1), (x0, y1)], fill=fill_col)
    dr.line(xy, fill=line_col, width=2)
    for px, py in xy:
        dr.ellipse([px - 2, py - 2, px + 2, py + 2], fill=line_col)
    if label:
        text(x1, y0, label, F("sans_b", 11), line_col, "ra")

def scene_ship(x, y, w, h):
    rect(x, y, x + w, y + h, fill=SKY)
    rect(x, y + h * 0.62, x + w, y + h, fill=SEA)
    # sun
    dr.ellipse([x + w - 26, y + 6, x + w - 10, y + 22], fill=(250, 210, 90))
    # tanker hull
    hy = y + h * 0.55
    dr.polygon([(x + 14, hy), (x + w - 30, hy), (x + w - 18, hy + 10), (x + 24, hy + 10)], fill=(60, 60, 70))
    rect(x + 30, hy - 8, x + w - 44, hy, fill=(150, 60, 50))
    rect(x + w - 42, hy - 14, x + w - 30, hy, fill=(90, 90, 100))
    # mine
    mx, my = x + w * 0.42, y + h * 0.78
    dr.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=INK)
    for a in range(0, 360, 45):
        dx, dy = 7 * math.cos(math.radians(a)), 7 * math.sin(math.radians(a))
        dr.line([mx, my, mx + dx, my + dy], fill=INK, width=2)
    # waves
    for i in range(4):
        wy = y + h * 0.7 + i * 6
        dr.arc([x + 8 + i * 22, wy, x + 30 + i * 22, wy + 8], 0, 180, fill=WHITE, width=1)

def scene_drones(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(20, 26, 52))
    # skyline
    for i, bh in enumerate([26, 40, 30, 46, 24, 36, 28]):
        bx = x + 6 + i * (w - 12) / 7
        rect(bx, y + h - bh, bx + (w - 12) / 7 - 3, y + h, fill=(8, 10, 20))
        for wy in range(int(y + h - bh) + 4, int(y + h) - 4, 7):
            if (i * 7 + wy) % 3 == 0:
                rect(bx + 3, wy, bx + 6, wy + 3, fill=(250, 214, 110))
    # drone silhouettes + tracers
    import random as _r
    rng = _r.Random(27)
    for _ in range(9):
        dx = x + rng.uniform(8, w - 14)
        dy = y + rng.uniform(6, h * 0.45)
        dr.line([dx - 5, dy, dx + 5, dy], fill=(200, 210, 230), width=2)
        dr.line([dx, dy - 3, dx, dy + 3], fill=(200, 210, 230), width=2)
        dr.ellipse([dx - 1.5, dy - 1.5, dx + 1.5, dy + 1.5], fill=(255, 120, 90))
    for i in range(5):
        sx = x + 12 + i * (w - 24) / 4
        dr.line([sx, y + h - 8, sx + 16, y + h * 0.35], fill=(255, 170, 80), width=1)

def scene_ballot(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(240, 242, 246))
    bx, by = x + w * 0.3, y + h * 0.45
    rect(bx, by, bx + w * 0.4, by + h * 0.4, fill=NAVY2)
    rect(bx + 4, by + 5, bx + w * 0.4 - 4, by + 8, fill=INK)
    # paper
    px = bx + w * 0.1
    rect(px, by - h * 0.3, px + w * 0.2, by + 4, fill=WHITE, outline=GREY)
    dr.line([px + 3, by - h * 0.3 + 5, px + 7, by - h * 0.3 + 10], fill=GREEN, width=2)
    dr.line([px + 7, by - h * 0.3 + 10, px + w * 0.2 - 3, by - h * 0.3 + 3], fill=GREEN, width=2)

def scene_bank(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(238, 240, 244))
    cx = x + w / 2
    dr.polygon([(cx - w * 0.36, y + h * 0.3), (cx + w * 0.36, y + h * 0.3), (cx, y + h * 0.08)], fill=NAVY2)
    for i in range(4):
        cxx = x + w * 0.2 + i * w * 0.2
        rect(cxx, y + h * 0.34, cxx + 6, y + h * 0.78, fill=(120, 130, 150))
    rect(x + w * 0.14, y + h * 0.78, x + w * 0.86, y + h * 0.86, fill=NAVY2)
    # coins
    for i, (ox, oy) in enumerate([(0.72, 0.55), (0.8, 0.62), (0.76, 0.7)]):
        dr.ellipse([x + w * ox, y + h * oy, x + w * ox + 11, y + h * oy + 11], fill=(250, 205, 80), outline=GOLD)

def scene_scales(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(246, 242, 230))
    cx = x + w / 2
    dr.line([cx, y + 8, cx, y + h - 10], fill=(120, 90, 40), width=3)
    dr.line([cx - w * 0.32, y + 14, cx + w * 0.32, y + 14], fill=(120, 90, 40), width=3)
    for sx in (cx - w * 0.32, cx + w * 0.32):
        dr.line([sx, y + 14, sx - 9, y + 30], fill=(120, 90, 40), width=1)
        dr.line([sx, y + 14, sx + 9, y + 30], fill=(120, 90, 40), width=1)
        dr.arc([sx - 11, y + 26, sx + 11, y + 40], 0, 180, fill=(160, 120, 50), width=3)
    dr.ellipse([cx - 4, y + 4, cx + 4, y + 12], fill=(160, 120, 50))
    rect(cx - 12, y + h - 10, cx + 12, y + h - 6, fill=(120, 90, 40))

def scene_plane(x, y, w, h):
    rect(x, y, x + w, y + h, fill=SKY)
    rect(x, y + h * 0.78, x + w, y + h, fill=(120, 130, 140))
    # jet silhouette
    cx, cy = x + w / 2, y + h * 0.45
    dr.polygon([(cx - 30, cy + 4), (cx + 26, cy - 2), (cx + 34, cy + 2), (cx + 26, cy + 6), (cx - 30, cy + 8)], fill=WHITE)
    dr.polygon([(cx - 4, cy + 6), (cx + 6, cy + 6), (cx - 2, cy + 18)], fill=(200, 210, 220))
    dr.polygon([(cx - 30, cy + 4), (cx - 22, cy - 8), (cx - 16, cy + 2)], fill=RED)
    # CANCELLED stamp
    dr.rectangle([x + w - 52, y + 6, x + w - 6, y + 20], outline=RED, width=2)
    text(x + w - 29, y + 8, "CANCELLED", F("sans_b", 8), RED, "ma")

def scene_football(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(52, 140, 70))
    dr.line([x + w / 2, y, x + w / 2, y + h], fill=WHITE, width=2)
    dr.ellipse([x + w / 2 - 14, y + h / 2 - 14, x + w / 2 + 14, y + h / 2 + 14], outline=WHITE, width=2)
    rect(x + 2, y + h * 0.3, x + 14, y + h * 0.7, outline=WHITE, width=2)
    rect(x + w - 14, y + h * 0.3, x + w - 2, y + h * 0.7, outline=WHITE, width=2)
    # oval ball
    bx, by = x + w * 0.62, y + h * 0.55
    dr.ellipse([bx - 9, by - 5, bx + 9, by + 5], fill=(150, 90, 40), outline=(110, 60, 25))
    dr.line([bx - 4, by, bx + 4, by], fill=WHITE, width=1)

def scene_lamp(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(30, 26, 48))
    # hill
    dr.polygon([(x, y + h), (x + w * 0.5, y + h * 0.35), (x + w, y + h)], fill=(70, 60, 90))
    # lamp pillar + flame
    cx = x + w / 2
    rect(cx - 3, y + h * 0.32, cx + 3, y + h * 0.55, fill=(200, 180, 120))
    dr.ellipse([cx - 5, y + h * 0.18, cx + 5, y + h * 0.32], fill=(255, 170, 40))
    dr.ellipse([cx - 2.5, y + h * 0.22, cx + 2.5, y + h * 0.31], fill=(255, 230, 150))
    for i in range(6):
        sx = x + 8 + i * (w - 16) / 5
        sy = y + 6 + (i % 3) * 7
        dr.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)

def scene_skate(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(225, 238, 250))
    rect(x, y + h * 0.8, x + w, y + h, fill=WHITE)
    cx, cy = x + w / 2, y + h * 0.42
    # skater figure (simple)
    dr.ellipse([cx - 4, cy - 16, cx + 4, cy - 8], fill=(240, 200, 160))
    dr.line([cx, cy - 8, cx - 2, cy + 6], fill=NAVY2, width=3)
    dr.line([cx - 2, cy + 6, cx - 12, cy + 16], fill=NAVY2, width=3)
    dr.line([cx - 2, cy + 6, cx + 10, cy + 12], fill=NAVY2, width=3)
    dr.line([cx, cy - 6, cx + 12, cy - 14], fill=NAVY2, width=2)
    dr.line([cx, cy - 6, cx - 12, cy - 2], fill=NAVY2, width=2)
    dr.arc([cx - 20, cy + 14, cx + 18, cy + 26], 0, 180, fill=(150, 190, 220), width=2)

def scene_mine(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(120, 96, 70))
    # shaft
    dr.polygon([(x + w * 0.3, y + h), (x + w * 0.45, y + h * 0.3), (x + w * 0.55, y + h * 0.3), (x + w * 0.7, y + h)], fill=(60, 45, 30))
    # water line
    rect(x, y + h * 0.72, x + w, y + h, fill=(52, 110, 160))
    # headframe
    dr.line([x + w * 0.38, y + h * 0.3, x + w * 0.5, y + 6], fill=(50, 38, 24), width=3)
    dr.line([x + w * 0.62, y + h * 0.3, x + w * 0.5, y + 6], fill=(50, 38, 24), width=3)
    dr.ellipse([x + w * 0.5 - 4, y + 3, x + w * 0.5 + 4, y + 11], outline=(50, 38, 24), width=2)

def scene_ferry(x, y, w, h):
    rect(x, y, x + w, y + h, fill=SKY)
    rect(x, y + h * 0.66, x + w, y + h, fill=SEA)
    hy = y + h * 0.58
    dr.polygon([(x + 10, hy), (x + w - 14, hy), (x + w - 24, hy + 9), (x + 18, hy + 9)], fill=(240, 240, 245))
    rect(x + 22, hy - 9, x + w - 30, hy, fill=(200, 60, 60))
    # dry dock wall
    rect(x + w - 12, y + h * 0.3, x + w, y + h * 0.66, fill=(90, 95, 105))

def scene_gas(x, y, w, h):
    rect(x, y, x + w, y + h, fill=SKY)
    rect(x, y + h * 0.7, x + w, y + h, fill=SEA)
    # LNG tanker spheres
    hy = y + h * 0.6
    dr.polygon([(x + 8, hy), (x + w - 10, hy), (x + w - 20, hy + 9), (x + 16, hy + 9)], fill=(70, 75, 85))
    for i in range(3):
        sx = x + 20 + i * (w - 44) / 2.4
        dr.ellipse([sx, hy - 16, sx + 18, hy + 2], fill=(235, 240, 245), outline=(150, 160, 170))

def scene_treaty(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(244, 240, 228))
    # table + flags
    rect(x + w * 0.15, y + h * 0.62, x + w * 0.85, y + h * 0.7, fill=(120, 90, 60))
    for i, c in enumerate([(31, 78, 160), (178, 34, 34), (24, 110, 70)]):
        fx = x + w * (0.25 + i * 0.22)
        dr.line([fx, y + h * 0.62, fx, y + h * 0.22], fill=(90, 70, 40), width=2)
        dr.polygon([(fx, y + h * 0.22), (fx + 14, y + h * 0.27), (fx, y + h * 0.32)], fill=c)

def scene_race(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(40, 44, 58))
    rect(x, y + h * 0.72, x + w, y + h, fill=(24, 26, 34))
    # F1 car silhouette
    cx, cy = x + w / 2, y + h * 0.62
    dr.polygon([(cx - 30, cy + 6), (cx - 18, cy - 2), (cx + 6, cy - 4), (cx + 30, cy + 2), (cx + 32, cy + 6)], fill=(180, 30, 30))
    dr.polygon([(cx - 32, cy - 6), (cx - 24, cy - 6), (cx - 22, cy + 4), (cx - 30, cy + 4)], fill=(220, 220, 225))
    dr.polygon([(cx + 28, cy - 2), (cx + 34, cy - 8), (cx + 36, cy + 2)], fill=(220, 220, 225))
    for wx in (cx - 20, cx + 20):
        dr.ellipse([wx - 6, cy + 2, wx + 6, cy + 14], fill=(15, 15, 18), outline=(200, 200, 205))
    # floodlights
    for i in range(3):
        lx = x + 10 + i * (w - 20) / 2
        dr.ellipse([lx - 3, y + 6, lx + 3, y + 12], fill=(255, 240, 180))

def scene_church(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(240, 234, 220))
    cx = x + w / 2
    rect(cx - w * 0.22, y + h * 0.45, cx + w * 0.22, y + h * 0.9, fill=(200, 180, 150))
    dr.polygon([(cx - w * 0.26, y + h * 0.45), (cx + w * 0.26, y + h * 0.45), (cx, y + h * 0.2)], fill=(150, 60, 50))
    dr.line([cx, y + h * 0.08, cx, y + h * 0.2], fill=(120, 90, 40), width=2)
    dr.line([cx - 4, y + h * 0.12, cx + 4, y + h * 0.12], fill=(120, 90, 40), width=2)
    dr.arc([cx - 6, y + h * 0.6, cx + 6, y + h * 0.9], 180, 360, fill=(90, 70, 50), width=6)

def scene_factory(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(232, 236, 240))
    rect(x + 8, y + h * 0.5, x + w - 8, y + h * 0.92, fill=(140, 150, 165))
    dr.polygon([(x + 8, y + h * 0.5), (x + w * 0.3, y + h * 0.34), (x + w * 0.5, y + h * 0.5)], fill=(110, 120, 135))
    dr.polygon([(x + w * 0.5, y + h * 0.5), (x + w * 0.72, y + h * 0.34), (x + w - 8, y + h * 0.5)], fill=(110, 120, 135))
    rect(x + w * 0.62, y + h * 0.16, x + w * 0.7, y + h * 0.5, fill=(90, 100, 115))
    dr.ellipse([x + w * 0.6, y + h * 0.06, x + w * 0.74, y + h * 0.18], fill=(200, 205, 212))
    # strikers (dots with placards)
    for i in range(4):
        px = x + 14 + i * (w - 28) / 3
        dr.ellipse([px - 3, y + h * 0.78, px + 3, y + h * 0.78 + 6], fill=(240, 200, 160))
        rect(px - 5, y + h * 0.62, px + 5, y + h * 0.72, fill=WHITE, outline=GREY)

# ---------- world map (stylised continents) ----------
def world_map(x, y, w, h, pins):
    rect(x, y, x + w, y + h, fill=(222, 234, 244), outline=LGREY)
    # graticule
    for i in range(1, 6):
        gx = x + w * i / 6
        dr.line([gx, y, gx, y + h], fill=(200, 216, 232), width=1)
    for i in range(1, 4):
        gy = y + h * i / 4
        dr.line([x, gy, x + w, gy], fill=(200, 216, 232), width=1)
    # rough continent blobs (normalised coords)
    conts = [
        [(0.04,0.22),(0.14,0.12),(0.24,0.16),(0.26,0.30),(0.20,0.42),(0.14,0.40),(0.08,0.32)],  # N America
        [(0.20,0.52),(0.28,0.50),(0.31,0.62),(0.27,0.80),(0.22,0.86),(0.19,0.66)],              # S America
        [(0.44,0.14),(0.54,0.10),(0.58,0.20),(0.54,0.28),(0.47,0.30),(0.44,0.22)],              # Europe
        [(0.46,0.36),(0.56,0.34),(0.60,0.48),(0.55,0.66),(0.50,0.72),(0.45,0.54)],              # Africa
        [(0.58,0.12),(0.78,0.08),(0.90,0.16),(0.88,0.30),(0.76,0.38),(0.66,0.44),(0.60,0.30)],  # Asia
        [(0.74,0.40),(0.80,0.40),(0.82,0.50),(0.76,0.56),(0.73,0.48)],                          # SE Asia
        [(0.80,0.62),(0.90,0.60),(0.93,0.72),(0.86,0.80),(0.80,0.74)],                          # Oceania
    ]
    for c in conts:
        dr.polygon([(x + px * w, y + py * h) for px, py in c], fill=(176, 196, 168), outline=(140, 165, 135))
    for (px, py, n) in pins:
        cx, cy = x + px * w, y + py * h
        dr.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=NAVY, outline=WHITE, width=1)
        text(cx, cy - 5, str(n), F("sans_b", 9), WHITE, "ma")

# ---------- story data (all dates verified against primary sources) ----------
# Pictured stories: (num, place, tag, tagbg, scene_fn, region_line, headline, body, source)
# Digest stories: (num, region, text)
PICTURED = [
    (1, "WELLINGTON", "66 NEEDED", RED, lambda x, y, w, h: scene_seats(x, y, w, h,
        [(58, (90, 110, 180)), (7, (240, 180, 60)), (65, (60, 140, 90))]),
     "OCEANIA · ELECTION", "NZ coalition falls one seat short in final count",
     "National, ACT and NZ First hold 65 of 130 seats; the Opportunity Party's 7 MPs hold the balance.",
     "Electoral Commission · AP · RNZ"),
    (2, "SHANGHAI", "CSI 300 +4.2%", GREEN, lambda x, y, w, h: scene_chart(x, y, w, h,
        [3.1, 3.0, 2.9, 3.0, 3.3, 3.8, 4.2], GREEN, (200, 232, 205), "+4.2%"),
     "ASIA · MARKETS", "China stocks leap 4.2%, best day in two years",
     "Beijing signalled a bigger role for the state 'national team' fund. STAR 50 +15%.",
     "Reuters · Korea Exchange"),
    (3, "NEW YORK", "S&P +1.60%", NAVY2, lambda x, y, w, h: scene_chart(x, y, w, h,
        [1.0, 1.08, 1.05, 1.22, 1.38, 1.52, 1.6], NAVY2, (200, 216, 240), "+1.60%"),
     "AMERICAS · MARKETS", "Wall St rally caps best week in 19 months",
     "Half-day: S&P +1.60% to 7,297.49, Nasdaq +2.31%. Week: S&P +5.6%, best since Apr 2025.",
     "AP · NYSE close"),
    (4, "KYIV", "155 DRONES", RED, scene_drones,
     "EUROPE · WAR", "Russia fires 155 drones at Ukraine overnight",
     "83 jet-powered Shaheds; 110 downed by 08:00 Friday, hits at 27 locations.",
     "Ukrainian Air Force · Ukrinform"),
    (5, "BERLIN", "317–260", NAVY2, scene_bank,
     "EUROPE · POLITICS", "Bundestag passes €556bn 2027 budget",
     "New borrowing €210.4bn; core defence spending €109.7bn as Germany rearms.",
     "Reuters · dpa"),
    (6, "GULF OF OMAN", "CLAIM", GOLD, scene_ship,
     "MIDDLE EAST · WAR", "US says it disabled Iran blockade runner",
     "CENTCOM: jets hit Pacific Archer's stern Thu. Iran claims a mine — unverified.",
     "CENTCOM · Reuters · AP"),
    (7, "TOKYO", "114.81", TEAL, scene_skate,
     "ASIA · SPORT", "Malinin breaks world record at NHK Trophy",
     "114.81 beats Nathan Chen's 113.97 from the 2022 Olympics.",
     "Reuters · AP"),
    (8, "MADURAI", "COURT", NAVY2, scene_lamp,
     "ASIA · COURTS", "Court: lamp lit, trustees suspended",
     "Lamp lit Sat under CRPF guard; contempt notice out.",
     "Live Law · Bar and Bench"),
    (9, "OSLO", "BANKRUPT", RED, scene_plane,
     "EUROPE · AVIATION", "Norse Atlantic files for bankruptcy",
     "All flights cancelled; lessors reclaimed 12 Boeing 787s.",
     "Reuters"),
    (10, "LUSAIL", "P1 + P2", RED, scene_race,
     "MIDDLE EAST · F1", "Antonelli fastest in Qatar GP practice",
     "World champion topped both sessions; Mercedes 1–2.",
     "Formula1.com · FIA"),
    (11, "SEOUL", "STRIKE", GOLD, scene_factory,
     "ASIA · LABOUR", "40,000 school workers strike across South Korea",
     "Higher pay demanded; a third of school meals hit.",
     "Yonhap · KBS"),
    (12, "MOMBASA", "GUILTY", RED, scene_scales,
     "AFRICA · JUSTICE", "Cult leader guilty: 123 deaths",
     "Manslaughter verdict; already serving 200 years.",
     "Reuters · AP"),
    (13, "MADRID", "VOTE SUN", NAVY2, scene_ballot,
     "EUROPE · ELECTION", "Spain campaign ends; vote Sunday",
     "Closing rallies Friday; PP ~31%, PSOE ~29%, Vox ~18%.",
     "Reuters"),
]
DIGEST = [
    (14, "EUROPE", "Kyiv — Zelensky tells BBC: Putin 'can't be a friend'; press Moscow harder (broadcast Friday)"),
    (15, "EUROPE", "London — FTSE 100 +0.8% to 10,698.81, biggest weekly gain in ~8 months"),
    (16, "EUROPE", "Paris — France in technical recession: Q3 GDP −0.2%, third straight fall (INSEE)"),
    (17, "EUROPE", "Rome — Pope Leo starts Advent parish visits at Sant'Andrea delle Fratte"),
    (18, "EUROPE", "Tallinn — Estonia and Latvia scramble NATO jets over drones, early Friday"),
    (19, "EUROPE", "Belgrade — Students name professor Saicic for 27 December presidential vote"),
    (20, "MIDDLE EAST", "Jerusalem — Eisenkot aims to form a cabinet within 8 days"),
    (21, "ASIA", "Seoul — Kospi +4.34% to 4,915.68; Samsung and SK hynix lead the chip rally"),
    (22, "ASIA", "Tokyo — Nikkei +2.11% to 58,711; core inflation 2.9%, a 16-month high"),
    (23, "ASIA", "Seoul — Six North Korean fishermen sent home; a seventh chooses to stay"),
    (24, "ASIA", "Mumbai — India-US trade deal 'close to culmination', says minister Goyal"),
    (25, "ASIA", "Taipei — Campaign ends; 30 Chinese warplanes, 26 cross the median line"),
    (26, "ASIA", "Manila — VP Duterte rules out resigning ahead of impeachment verdict"),
    (27, "ASIA", "New Delhi — Cabinet clears bigger parliament, 33% women's quota bill"),
    (28, "ASIA", "Bogor — Search called off for 14 missing miners; 13 bodies identified"),
    (29, "OCEANIA", "Melbourne — North Melbourne win AFLW three-peat, beat Melbourne 44–18"),
    (30, "OCEANIA", "Christchurch — Test day 1: New Zealand 246-5 against India"),
    (31, "OCEANIA", "Canberra — Gas reservation law passes: up to 20% of LNG kept for home use"),
    (32, "AMERICAS", "Ottawa — Supreme Court upholds Quebec's Bill 21 secularism law"),
    (33, "AMERICAS", "Mexico City — Mexico files formal complaint over US DEA tip lines"),
    (34, "AMERICAS", "Rio — Brazil jobless rate matches record low 5.1%; 103.7m in work"),
    (35, "AMERICAS", "Niterói — Lula: no cuts to benefits for the poor; 200 more institutes"),
    (36, "AMERICAS", "San Jose — OpenAI countersues Apple over trade secrets"),
    (37, "AFRICA", "Darfur — RSF raids kill 14 in Darfur and Kordofan, rights group says"),
    (38, "AFRICA", "Kampala — Africa's first mRNA Ebola vaccine trial begins in Uganda"),
    (39, "AFRICA", "Johannesburg — Council elects Herman Mashaba mayor, 170 votes to 97"),
    (40, "AFRICA", "Vaal Dam — Second floodgate opens as dam hits 113% of capacity"),
    (41, "GLOBAL", "Rome — UN agencies warn of 16 hunger hotspots, 10 of them in Africa"),
]
TIMELINE = [
    ("01:00", "NZ final count"),
    ("06:30", "China stocks surge"),
    ("08:00", "Ukraine drone tally"),
    ("12:00", "Bundestag budget"),
    ("14:43", "Antonelli P1"),
    ("16:30", "FTSE close"),
    ("18:00", "Wall St half-day close"),
    ("23:00", "Spain campaign ends"),
]
LEADS_LINE = "NZ coalition loses its majority · China stocks leap 4.2% · Wall St caps best week in 19 months"
DATE_LEFT_OUT = ("EU budget summit Thu 26 Nov · Kuwait drone strike Thu 26 Nov · Thanksgiving storm peak Thu 26 Nov · "
                 "Depardieu trial Thu 26 Nov · Ibiza tanker Thu 26 Nov · Gaza strikes Thu 26 Nov · SAP job cuts Thu 26 Nov · "
                 "Cairo tanker fire Wed 25 Nov · Musk SpaceX gift Wed 25 Nov · Sarkozy referral Tue 24 Nov · Al-Sheib crossing Oct 2026.")

def draw_pictured(x, y, w, h, s, headline_size=17, body_size=11.5, scene_frac=0.24):
    num, place, tag, tagbg, scene_fn, region_line, headline, body, source = s
    panel(x, y, w, h)
    yy = story_head(x + 6, y + 5, num, place, tag, tagbg, w - 12)
    scene_h = int(h * scene_frac)
    if scene_fn:
        scene_fn(x + 6, yy, w - 12, scene_h)
        yy += scene_h + 4
    text(x + 6, yy, region_line, F("sans_b", 9.5), GREY)
    yy += 13
    yy = para(x + 6, yy, headline, F("serif_b", headline_size), w - 12, INK, 1.12, 2)
    yy += 2
    src_y = y + h - 14
    bf = F("sans", body_size)
    max_body = max(0, int((src_y - 3 - yy) / (bf.size * 1.16)))
    if max_body:
        para(x + 6, yy, body, bf, w - 12, (52, 58, 70), 1.16, max_body)
    text(x + 6, src_y, source, F("sans_i", 9), GREY)

def build():
    # ----- top bar -----
    rect(0, 0, W, 24, fill=NAVY)
    text(12, 4, "THE WORLD IN ONE DAY", F("sans_b", 12), WHITE)
    n_total = len(PICTURED) + len(DIGEST)
    text(W - 12, 4, f"{n_total} STORIES · 7 REGIONS · EVERY ONE DATE-CHECKED", F("sans_b", 11), (250, 214, 110), "ra")

    # ----- masthead -----
    text(W / 2, 28, "Friday 27 November 2026", F("serif_b", 54), INK, "ma")
    text(W / 2, 86, LEADS_LINE, F("serif", 15), RED, "ma")

    # ----- region chips -----
    counts = {}
    for s in PICTURED:
        counts[s[5].split(" ·")[0]] = counts.get(s[5].split(" ·")[0], 0) + 1
    for d in DIGEST:
        counts[d[1]] = counts.get(d[1], 0) + 1
    order = ["EUROPE", "MIDDLE EAST", "AFRICA", "ASIA", "AMERICAS", "OCEANIA", "GLOBAL"]
    labels = [f"{r} {counts.get(r, 0)}" for r in order]
    fnt = F("sans_b", 11)
    total_w = sum(tw(l, fnt) + 14 for l in labels) + 6 * (len(labels) - 1)
    cx = (W - total_w) / 2
    for r, l in zip(order, labels):
        cx = chip(cx, 106, l, REGION_COLORS[r], WHITE, fnt, 7) + 6

    # ----- UTC timeline -----
    rect(0, 132, W, 154, fill=INK)
    text(10, 137, "UTC", F("sans_b", 11), (250, 214, 110))
    tx = 52
    tf = F("sans", 10)
    for t, lab in TIMELINE:
        s = f"{t} {lab}"
        if tx + tw(s, tf) > W - 12:
            break
        text(tx, 138, s, tf, WHITE)
        tx += tw(s, tf) + 14
        if tx < W - 30:
            text(tx - 9, 137, "·", F("sans_b", 11), (250, 214, 110))

    # ----- lead row: 3 panels -----
    y = 160
    lw = (W - 24 - 16) / 3
    for i in range(3):
        draw_pictured(12 + i * (lw + 8), y, lw, 172, PICTURED[i], 18, 11.5, 0.24)
    y += 180

    # ----- second row: 4 panels -----
    mw = (W - 24 - 24) / 4
    for i in range(4):
        draw_pictured(12 + i * (mw + 8), y, mw, 148, PICTURED[3 + i], 14, 10.5, 0.20)
    y += 156

    # ----- third row: 6 panels -----
    sw = (W - 24 - 40) / 6
    for i in range(6):
        draw_pictured(12 + i * (sw + 8), y, sw, 146, PICTURED[7 + i], 13, 10, 0.20)
    y += 154

    # ----- digest + map -----
    text(12, y + 2, "ALSO ON FRIDAY 27 NOVEMBER", F("sans_b", 13), NAVY)
    y += 20
    map_w = 260
    col_w = (W - 24 - map_w - 24) / 3
    col_x = [12, 12 + col_w + 8, 12 + 2 * (col_w + 8)]
    per_col = (len(DIGEST) + 2) // 3
    df = F("sans", 9)
    for ci in range(3):
        cy = y
        for d in DIGEST[ci * per_col:(ci + 1) * per_col]:
            num, region, txt = d
            dr.ellipse([col_x[ci], cy, col_x[ci] + 14, cy + 14], fill=REGION_COLORS[region])
            text(col_x[ci] + 7, cy + 1.5, str(num), F("sans_b", 9), WHITE, "ma")
            while len(wrap(txt, df, col_w - 18)) > 2 and " " in txt:
                txt = txt.rsplit(" ", 1)[0]
            if len(wrap(txt, df, col_w - 18)) > 2:
                txt = txt[:40]
            if txt != d[2]:
                txt = txt.rstrip(" ,;:—-") + "…"
            cy = para(col_x[ci] + 18, cy, txt, df, col_w - 18, INK, 1.12, 2) + 2
    # map pins for pictured stories 1..13 (rough lon/lat -> normalised)
    pins = [(0.93, 0.78, 1), (0.80, 0.30, 2), (0.16, 0.28, 3), (0.53, 0.20, 4),
            (0.49, 0.18, 5), (0.60, 0.34, 6), (0.84, 0.28, 7), (0.70, 0.38, 8),
            (0.48, 0.17, 9), (0.58, 0.36, 10), (0.83, 0.27, 11), (0.56, 0.55, 12),
            (0.46, 0.24, 13)]
    world_map(W - 12 - map_w, y, map_w, 130, pins)
    text(W - 12 - map_w, y + 134, "WHERE IT HAPPENED — pins = pictured stories 1–13", F("sans_b", 9), GREY)

    # ----- date check footer -----
    fy = H - 120
    rect(12, fy, W - 12, fy + 62, fill=(252, 240, 238), outline=RED, width=2)
    text(20, fy + 6, "DATE CHECK", F("sans_b", 12), RED)
    para(20, fy + 23, "Every story on this page happened or was first reported on Friday 27 November 2026 (any time zone). "
                      "Left out because they happened on an earlier day: " + DATE_LEFT_OUT,
         F("sans", 10.5), W - 40, INK, 1.16, 3)

    # ----- how-sure line -----
    hy = fy + 68
    text(12, hy, "HOW SURE:", F("sans_b", 10), NAVY)
    x = 12 + tw("HOW SURE: ", F("sans_b", 10))
    for lab, desc, col in [("OFFICIAL", "an authority's own count or statement", GREEN),
                           ("REPORTED", "carried by the named wire", NAVY2),
                           ("CLAIM", "one side's account, labelled as such", GOLD)]:
        x = chip(x, hy - 1, lab, col, WHITE, F("sans_b", 8.5), 4) + 4
        text(x, hy, desc, F("sans", 9.5), GREY)
        x += tw(desc, F("sans", 9.5)) + 14
    text(12, hy + 18, "Scenes are drawn illustrations, not photographs. Sources named under every story.",
         F("sans_i", 9.5), GREY)

    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT}: {os.path.getsize(OUT)} bytes")

if __name__ == "__main__":
    build()
