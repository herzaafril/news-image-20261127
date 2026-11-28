#!/usr/bin/env python3
"""Draw the news-image-20261127 entry V2: a 1024x1024 broadsheet of Friday 27 November 2026.
48 date-verified stories, 10 regions, stats strip, 13 pictured stories with drawn scenes,
digest grouped by region, world map, DATE CHECK footer.
Deterministic: no clock, no network; the only randomness is a fixed-seed RNG for drone dots.
Run: python3 draw.py  -> writes entry.png beside this file.
"""
from PIL import Image, ImageDraw, ImageFont
import math, os, random

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# ---------- palette ----------
INK      = (24, 28, 38)
PAPER    = (250, 246, 236)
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
CREAM    = (252, 248, 238)

REGION_COLORS = {
    "EUROPE":        (31, 78, 160),
    "MIDDLE EAST":   (176, 92, 20),
    "AFRICA":        (146, 44, 92),
    "EAST ASIA":     (178, 34, 34),
    "SOUTH ASIA":    (200, 110, 30),
    "SE ASIA":       (190, 60, 60),
    "NORTH AMERICA": (24, 110, 70),
    "LATIN AMERICA": (20, 130, 110),
    "OCEANIA":       (110, 60, 160),
    "GLOBAL":        (70, 76, 90),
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

def panel(x, y, w, h, fill=WHITE):
    rect(x, y, x + w, y + h, fill=fill, outline=LGREY, width=1)

def banner(x, y, w, s, bg=NAVY, fg=WHITE, size=11):
    """Bold strip across the bottom of a scene."""
    fnt = F("sans_b", size)
    rect(x, y, x + w, y + size + 8, fill=bg)
    text(x + w / 2, y + 3, s, fnt, fg, "ma")
    return y + size + 8

def story_head(x, y, num, place, tag, tagbg, w):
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

# ---------- scene painters ----------
def scene_nz(x, y, w, h):
    """Beehive building + parliament seats arc + banner. All elements scale to h."""
    rect(x, y, x + w, y + h, fill=(214, 232, 244))
    grass_top = y + h - 19
    rect(x, grass_top, x + w, y + h, fill=(120, 170, 100))
    # Beehive (stepped cone), 4 steps sitting on the grass line
    bx = x + w * 0.16
    step_h = max(4, int((h - 24) / 5))
    for i in range(4):
        bw = 40 - i * 7
        rect(bx - bw / 2, grass_top - (i + 1) * step_h, bx + bw / 2, grass_top - i * step_h,
             fill=(196, 172, 128), outline=(150, 128, 92))
    # seats arc, radii scaled to fit between scene top and grass
    blocs = [(58, (90, 110, 180)), (7, (240, 180, 60)), (65, (60, 140, 90))]
    total = sum(b[0] for b in blocs)
    cx, cy = x + w * 0.66, grass_top - 2
    rows = 5
    r_max = max(16, h - 26)
    r_min = max(6, r_max * 0.35)
    weights = [1.0 + 0.35 * i for i in range(rows)]
    wsum = sum(weights)
    per_row = [max(1, round(total * wt / wsum)) for wt in weights]
    per_row[0] += total - sum(per_row)
    queue = []
    for n, c in blocs:
        queue += [c] * n
    qi = 0
    for r in range(rows):
        radius = r_min + (r_max - r_min) * r / (rows - 1)
        n = per_row[r]
        for i in range(n):
            ang = math.pi * (i + 0.5) / n
            px = cx + radius * math.cos(ang)
            py = cy - radius * math.sin(ang)
            col = queue[qi] if qi < len(queue) else GREY
            qi += 1
            dr.ellipse([px - 2.4, py - 2.4, px + 2.4, py + 2.4], fill=col)
    text(cx, cy - 8, "130", F("sans_b", 9), INK, "ma")
    banner(x, y + h - 19, w, "ONE SEAT SHORT", NAVY, WHITE, 11)

def scene_chart(x, y, w, h, pts, line_col=GREEN, fill_col=(200, 232, 205), label=None, skyline=False):
    rect(x, y, x + w, y + h, fill=(246, 248, 250), outline=LGREY)
    if skyline:
        # dark skyline silhouettes behind the chart
        heights = [0.42, 0.6, 0.5, 0.72, 0.55, 0.66, 0.48, 0.58]
        bw = w / len(heights)
        for i, hf in enumerate(heights):
            bx = x + i * bw
            rect(bx + 2, y + h - h * hf, bx + bw - 3, y + h, fill=(38, 52, 84))
            for wy in range(int(y + h - h * hf) + 5, int(y + h) - 4, 8):
                if (i * 5 + wy) % 3 == 0:
                    rect(bx + 5, wy, bx + 8, wy + 3, fill=(250, 220, 130))
        rect(x, y, x + w, y + h, outline=LGREY)
    pad = 7
    x0, y0, x1, y1 = x + pad, y + pad, x + w - pad, y + h - pad
    lo, hi = min(pts), max(pts)
    span = (hi - lo) or 1
    xy = []
    for i, p in enumerate(pts):
        px = x0 + (x1 - x0) * i / (len(pts) - 1)
        py = y1 - (y1 - y0) * (p - lo) / span
        xy.append((px, py))
    if not skyline:
        dr.polygon(xy + [(x1, y1), (x0, y1)], fill=fill_col)
    dr.line(xy, fill=line_col, width=3)
    for px, py in xy:
        dr.ellipse([px - 2.5, py - 2.5, px + 2.5, py + 2.5], fill=line_col)
    if label:
        text(x1, y0, label, F("sans_b", 13), line_col, "ra")

def scene_ship(x, y, w, h):
    rect(x, y, x + w, y + h, fill=SKY)
    rect(x, y + h * 0.62, x + w, y + h, fill=SEA)
    dr.ellipse([x + w - 30, y + 6, x + w - 10, y + 26], fill=(250, 210, 90))
    # jet silhouette
    jx, jy = x + w * 0.3, y + h * 0.22
    dr.polygon([(jx - 16, jy), (jx + 14, jy - 2), (jx + 18, jy + 1), (jx + 12, jy + 3), (jx - 14, jy + 3)], fill=(40, 44, 58))
    dr.polygon([(jx - 2, jy + 2), (jx + 3, jy + 2), (jx, jy + 9)], fill=(40, 44, 58))
    dr.polygon([(jx - 15, jy), (jx - 10, jy - 6), (jx - 7, jy + 1)], fill=(40, 44, 58))
    # tanker hull
    hy = y + h * 0.55
    dr.polygon([(x + 12, hy), (x + w - 26, hy), (x + w - 14, hy + 11), (x + 22, hy + 11)], fill=(60, 60, 70))
    rect(x + 28, hy - 9, x + w - 42, hy, fill=(150, 60, 50))
    rect(x + w - 40, hy - 15, x + w - 28, hy, fill=(90, 90, 100))
    # mine
    mx, my = x + w * 0.42, y + h * 0.78
    dr.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=INK)
    for a in range(0, 360, 45):
        dx, dy = 7 * math.cos(math.radians(a)), 7 * math.sin(math.radians(a))
        dr.line([mx, my, mx + dx, my + dy], fill=INK, width=2)
    for i in range(4):
        wy = y + h * 0.7 + i * 6
        dr.arc([x + 8 + i * 22, wy, x + 30 + i * 22, wy + 8], 0, 180, fill=WHITE, width=1)
    banner(x, y + h - 19, w, "PACIFIC ARCHER DISABLED", (140, 40, 40), WHITE, 10)

def scene_drones(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(20, 26, 52))
    for i, bh in enumerate([26, 40, 30, 46, 24, 36, 28]):
        bx = x + 6 + i * (w - 12) / 7
        rect(bx, y + h - bh, bx + (w - 12) / 7 - 3, y + h, fill=(8, 10, 20))
        for wy in range(int(y + h - bh) + 4, int(y + h) - 4, 7):
            if (i * 7 + wy) % 3 == 0:
                rect(bx + 3, wy, bx + 6, wy + 3, fill=(250, 214, 110))
    rng = random.Random(27)
    for _ in range(11):
        dx = x + rng.uniform(8, w - 14)
        dy = y + rng.uniform(6, h * 0.45)
        dr.line([dx - 5, dy, dx + 5, dy], fill=(200, 210, 230), width=2)
        dr.line([dx, dy - 3, dx, dy + 3], fill=(200, 210, 230), width=2)
        dr.ellipse([dx - 1.5, dy - 1.5, dx + 1.5, dy + 1.5], fill=(255, 120, 90))
    for i in range(6):
        sx = x + 10 + i * (w - 20) / 5
        dr.line([sx, y + h - 8, sx + 18, y + h * 0.3], fill=(255, 170, 80), width=1)

def scene_ballot(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(240, 242, 246))
    bx, by = x + w * 0.28, y + h * 0.48
    rect(bx, by, bx + w * 0.44, by + h * 0.38, fill=NAVY2)
    rect(bx + 4, by + 5, bx + w * 0.44 - 4, by + 8, fill=INK)
    px = bx + w * 0.12
    rect(px, by - h * 0.32, px + w * 0.2, by + 4, fill=WHITE, outline=GREY)
    dr.line([px + 3, by - h * 0.32 + 5, px + 7, by - h * 0.32 + 10], fill=GREEN, width=2)
    dr.line([px + 7, by - h * 0.32 + 10, px + w * 0.2 - 3, by - h * 0.32 + 3], fill=GREEN, width=2)
    banner(x, y + h - 19, w, "VOTE SUNDAY", NAVY2, WHITE, 10)

def scene_bank(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(238, 240, 244))
    cx = x + w / 2
    dr.polygon([(cx - w * 0.36, y + h * 0.3), (cx + w * 0.36, y + h * 0.3), (cx, y + h * 0.08)], fill=NAVY2)
    for i in range(4):
        cxx = x + w * 0.2 + i * w * 0.2
        rect(cxx, y + h * 0.34, cxx + 6, y + h * 0.76, fill=(120, 130, 150))
    rect(x + w * 0.14, y + h * 0.76, x + w * 0.86, y + h * 0.84, fill=NAVY2)
    for (ox, oy) in [(0.7, 0.5), (0.79, 0.58), (0.74, 0.66)]:
        dr.ellipse([x + w * ox, y + h * oy, x + w * ox + 12, y + h * oy + 12], fill=(250, 205, 80), outline=GOLD)
    text(cx, y + h * 0.13, "€", F("serif_b", 13), WHITE, "ma")

def scene_scales(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(246, 242, 230))
    cx = x + w / 2
    dr.line([cx, y + 8, cx, y + h - 24], fill=(120, 90, 40), width=3)
    dr.line([cx - w * 0.32, y + 14, cx + w * 0.32, y + 14], fill=(120, 90, 40), width=3)
    for sx in (cx - w * 0.32, cx + w * 0.32):
        dr.line([sx, y + 14, sx - 9, y + 30], fill=(120, 90, 40), width=1)
        dr.line([sx, y + 14, sx + 9, y + 30], fill=(120, 90, 40), width=1)
        dr.arc([sx - 11, y + 26, sx + 11, y + 40], 0, 180, fill=(160, 120, 50), width=3)
    dr.ellipse([cx - 4, y + 4, cx + 4, y + 12], fill=(160, 120, 50))
    rect(cx - 12, y + h - 24, cx + 12, y + h - 20, fill=(120, 90, 40))
    banner(x, y + h - 19, w, "GUILTY", RED, WHITE, 11)

def scene_plane(x, y, w, h):
    rect(x, y, x + w, y + h, fill=SKY)
    rect(x, y + h * 0.78, x + w, y + h, fill=(120, 130, 140))
    cx, cy = x + w / 2, y + h * 0.42
    dr.polygon([(cx - 34, cy + 4), (cx + 28, cy - 2), (cx + 38, cy + 2), (cx + 28, cy + 6), (cx - 34, cy + 8)], fill=WHITE)
    dr.polygon([(cx - 4, cy + 6), (cx + 7, cy + 6), (cx - 2, cy + 20)], fill=(200, 210, 220))
    dr.polygon([(cx - 34, cy + 4), (cx - 25, cy - 9), (cx - 18, cy + 2)], fill=RED)
    for wx in (cx - 18, cx + 2, cx + 22):
        dr.ellipse([wx - 2, cy + 1, wx + 2, cy + 5], fill=NAVY2)
    banner(x, y + h - 19, w, "BANKRUPT — ALL FLIGHTS OFF", RED, WHITE, 9)

def scene_lamp(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(30, 26, 48))
    dr.polygon([(x, y + h), (x + w * 0.5, y + h * 0.35), (x + w, y + h)], fill=(70, 60, 90))
    cx = x + w / 2
    # glow
    for r, col in [(22, (120, 90, 50)), (15, (180, 130, 60)), (9, (230, 170, 70))]:
        dr.ellipse([cx - r, y + h * 0.25 - r * 0.7, cx + r, y + h * 0.25 + r * 0.7], fill=col)
    rect(cx - 3, y + h * 0.32, cx + 3, y + h * 0.55, fill=(200, 180, 120))
    dr.ellipse([cx - 5, y + h * 0.16, cx + 5, y + h * 0.32], fill=(255, 170, 40))
    dr.ellipse([cx - 2.5, y + h * 0.2, cx + 2.5, y + h * 0.31], fill=(255, 230, 150))
    for i in range(8):
        sx = x + 8 + i * (w - 16) / 7
        sy = y + 6 + (i % 3) * 7
        dr.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)

def scene_skate(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(225, 238, 250))
    rect(x, y + h * 0.8, x + w, y + h, fill=WHITE)
    cx, cy = x + w * 0.42, y + h * 0.42
    dr.ellipse([cx - 5, cy - 20, cx + 5, cy - 10], fill=(240, 200, 160))
    dr.line([cx, cy - 10, cx - 2, cy + 7], fill=NAVY2, width=4)
    dr.line([cx - 2, cy + 7, cx - 14, cy + 19], fill=NAVY2, width=4)
    dr.line([cx - 2, cy + 7, cx + 12, cy + 14], fill=NAVY2, width=4)
    dr.line([cx, cy - 8, cx + 14, cy - 17], fill=NAVY2, width=3)
    dr.line([cx, cy - 8, cx - 14, cy - 2], fill=NAVY2, width=3)
    dr.arc([cx - 24, cy + 16, cx + 22, cy + 30], 0, 180, fill=(150, 190, 220), width=2)
    # score ring
    rx, ry = x + w * 0.8, y + h * 0.36
    dr.ellipse([rx - 21, ry - 21, rx + 21, ry + 21], outline=TEAL, width=3)
    text(rx, ry - 9, "114.81", F("sans_b", 11), TEAL, "ma")
    text(rx, ry + 4, "RECORD", F("sans_b", 7), TEAL, "ma")

def scene_race(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(40, 44, 58))
    rect(x, y + h * 0.72, x + w, y + h, fill=(24, 26, 34))
    cx, cy = x + w / 2, y + h * 0.6
    dr.polygon([(cx - 34, cy + 6), (cx - 20, cy - 2), (cx + 7, cy - 4), (cx + 34, cy + 2), (cx + 36, cy + 6)], fill=(180, 30, 30))
    dr.polygon([(cx - 36, cy - 7), (cx - 27, cy - 7), (cx - 25, cy + 4), (cx - 34, cy + 4)], fill=(220, 220, 225))
    dr.polygon([(cx + 31, cy - 2), (cx + 38, cy - 9), (cx + 40, cy + 2)], fill=(220, 220, 225))
    for wx in (cx - 22, cx + 22):
        dr.ellipse([wx - 7, cy + 2, wx + 7, cy + 16], fill=(15, 15, 18), outline=(200, 200, 205))
    for i in range(3):
        lx = x + 12 + i * (w - 24) / 2
        dr.ellipse([lx - 3, y + 6, lx + 3, y + 12], fill=(255, 240, 180))
    banner(x, y + h - 19, w, "FASTEST IN PRACTICE", (180, 30, 30), WHITE, 10)

def scene_factory(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(232, 236, 240))
    rect(x + 8, y + h * 0.5, x + w - 8, y + h * 0.92, fill=(140, 150, 165))
    dr.polygon([(x + 8, y + h * 0.5), (x + w * 0.3, y + h * 0.34), (x + w * 0.5, y + h * 0.5)], fill=(110, 120, 135))
    dr.polygon([(x + w * 0.5, y + h * 0.5), (x + w * 0.72, y + h * 0.34), (x + w - 8, y + h * 0.5)], fill=(110, 120, 135))
    rect(x + w * 0.62, y + h * 0.16, x + w * 0.7, y + h * 0.5, fill=(90, 100, 115))
    dr.ellipse([x + w * 0.6, y + h * 0.06, x + w * 0.74, y + h * 0.18], fill=(200, 205, 212))
    for i in range(4):
        px = x + 14 + i * (w - 28) / 3
        dr.ellipse([px - 3, y + h * 0.78, px + 3, y + h * 0.78 + 6], fill=(240, 200, 160))
        rect(px - 5, y + h * 0.62, px + 5, y + h * 0.72, fill=WHITE, outline=GREY)
    banner(x, y + h - 19, w, "40,000 ON STRIKE", GOLD, INK, 10)

# ---------- world map ----------
def world_map(x, y, w, h, pins):
    rect(x, y, x + w, y + h, fill=(222, 234, 244), outline=LGREY)
    for i in range(1, 6):
        gx = x + w * i / 6
        dr.line([gx, y, gx, y + h], fill=(200, 216, 232), width=1)
    for i in range(1, 4):
        gy = y + h * i / 4
        dr.line([x, gy, x + w, gy], fill=(200, 216, 232), width=1)
    conts = [
        [(0.04,0.22),(0.14,0.12),(0.24,0.16),(0.26,0.30),(0.20,0.42),(0.14,0.40),(0.08,0.32)],
        [(0.20,0.52),(0.28,0.50),(0.31,0.62),(0.27,0.80),(0.22,0.86),(0.19,0.66)],
        [(0.44,0.14),(0.54,0.10),(0.58,0.20),(0.54,0.28),(0.47,0.30),(0.44,0.22)],
        [(0.46,0.36),(0.56,0.34),(0.60,0.48),(0.55,0.66),(0.50,0.72),(0.45,0.54)],
        [(0.58,0.12),(0.78,0.08),(0.90,0.16),(0.88,0.30),(0.76,0.38),(0.66,0.44),(0.60,0.30)],
        [(0.74,0.40),(0.80,0.40),(0.82,0.50),(0.76,0.56),(0.73,0.48)],
        [(0.80,0.62),(0.90,0.60),(0.93,0.72),(0.86,0.80),(0.80,0.74)],
    ]
    for c in conts:
        dr.polygon([(x + px * w, y + py * h) for px, py in c], fill=(176, 196, 168), outline=(140, 165, 135))
    for (px, py, n) in pins:
        cx, cy = x + px * w, y + py * h
        dr.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=NAVY, outline=WHITE, width=1)
        text(cx, cy - 5, str(n), F("sans_b", 9), WHITE, "ma")

# ---------- story data (all dates verified against primary sources) ----------
# Pictured: (num, place, tag, tagbg, scene_fn, region_line, headline, body, source, verdict)
PICTURED = [
    (1, "WELLINGTON", "66 NEEDED", RED, scene_nz,
     "OCEANIA · ELECTION", "NZ coalition falls one seat short in final count",
     "National, ACT and NZ First hold 65 of 130 seats; the Opportunity Party's 7 MPs hold the balance.",
     "Electoral Commission · AP · RNZ", "OFFICIAL"),
    (2, "SHANGHAI", "CSI 300 +4.2%", GREEN, lambda x, y, w, h: scene_chart(x, y, w, h,
        [3.1, 3.0, 2.9, 3.0, 3.3, 3.8, 4.2], (120, 230, 140), None, "+4.2%", skyline=True),
     "EAST ASIA · MARKETS", "China stocks leap 4.2%, best day in two years",
     "Beijing signalled a bigger role for the state 'national team' fund. STAR 50 +15%.",
     "Reuters · Korea Exchange", "REPORTED"),
    (3, "NEW YORK", "S&P +1.60%", NAVY2, lambda x, y, w, h: scene_chart(x, y, w, h,
        [1.0, 1.08, 1.05, 1.22, 1.38, 1.52, 1.6], NAVY2, (200, 216, 240), "+1.60%"),
     "NORTH AMERICA · MARKETS", "Wall St rally caps best week in 19 months",
     "Half-day: S&P +1.60% to 7,297.49, Nasdaq +2.31%. Week: S&P +5.6%, best since Apr 2025.",
     "AP · NYSE close", "REPORTED"),
    (4, "KYIV", "155 DRONES", RED, scene_drones,
     "EUROPE · WAR", "Russia fires 155 drones overnight",
     "83 jet-powered Shaheds; 110 downed by 08:00 Fri.",
     "Ukrainian Air Force · Ukrinform", "OFFICIAL"),
    (5, "BERLIN", "317–260", NAVY2, scene_bank,
     "EUROPE · POLITICS", "Bundestag passes €556bn 2027 budget",
     "New borrowing €210.4bn; defence €109.7bn.",
     "Reuters · dpa", "OFFICIAL"),
    (6, "GULF OF OMAN", "CLAIM", GOLD, scene_ship,
     "MIDDLE EAST · WAR", "US says it disabled Iran blockade runner",
     "Jets hit Pacific Archer Thu; Iran claims a mine.",
     "CENTCOM · Reuters · AP", "CLAIM"),
    (7, "TOKYO", "114.81", TEAL, scene_skate,
     "EAST ASIA · SPORT", "Malinin breaks world record",
     "114.81 beats Chen's 113.97 from 2022.",
     "Reuters · AP", "OFFICIAL"),
    (8, "SEOUL", "STRIKE", GOLD, scene_factory,
     "EAST ASIA · LABOUR", "40,000 school workers strike",
     "Higher pay demanded; school meals hit.",
     "Yonhap · KBS", "REPORTED"),
    (9, "MADURAI", "COURT", NAVY2, scene_lamp,
     "SOUTH ASIA · COURTS", "Court: lamp lit, trustees suspended",
     "Lamp lit Sat under CRPF guard.",
     "Live Law · Bar and Bench", "OFFICIAL"),
    (10, "OSLO", "BANKRUPT", RED, scene_plane,
     "EUROPE · AVIATION", "Norse Atlantic files for bankruptcy",
     "All flights off; 12 Boeing 787s reclaimed.",
     "Reuters", "REPORTED"),
    (11, "LUSAIL", "P1 + P2", RED, scene_race,
     "MIDDLE EAST · F1", "Antonelli fastest in Qatar GP practice",
     "World champion topped both sessions.",
     "Formula1.com · FIA", "OFFICIAL"),
    (12, "MOMBASA", "GUILTY", RED, scene_scales,
     "AFRICA · JUSTICE", "Cult leader guilty: 123 deaths",
     "Manslaughter verdict; serving 200 years.",
     "Reuters · AP", "OFFICIAL"),
    (13, "MADRID", "VOTE SUN", NAVY2, scene_ballot,
     "EUROPE · ELECTION", "Spain campaign ends; vote Sunday",
     "Closing rallies Friday; PP ~31%, PSOE ~29%.",
     "Reuters", "REPORTED"),
]
# Digest grouped by region, in display order: (region, [(num, text), ...])
DIGEST_GROUPS = [
    ("EUROPE", [
        (14, "Kyiv — Zelensky tells BBC: Putin 'can't be a friend'; press Moscow harder"),
        (15, "London — FTSE 100 +0.8% to 10,698.81, biggest weekly gain in ~8 months"),
        (16, "Paris — France in technical recession: Q3 GDP −0.2%, third straight fall"),
        (17, "Rome — Pope Leo starts Advent parish visits at Sant'Andrea delle Fratte"),
        (18, "Tallinn — Estonia and Latvia scramble NATO jets over drones"),
        (19, "Belgrade — Students name professor Saicic for 27 December presidential vote"),
        (20, "Ankara — Turkey summons Georgia's envoy over Beşiktaş fan clashes"),
        (21, "Paris/Madrid — France inflation 2.9%, Spain 4.1%: both cool in November"),
    ]),
    ("MIDDLE EAST", [
        (22, "Jerusalem — Eisenkot aims to form a cabinet within 8 days"),
    ]),
    ("AFRICA", [
        (23, "Darfur — RSF raids kill 14 in Darfur and Kordofan, rights group says"),
        (24, "Kampala — Africa's first mRNA Ebola vaccine trial begins in Uganda"),
        (25, "Johannesburg — Council elects Herman Mashaba mayor, 170 votes to 97"),
        (26, "Vaal Dam — Second floodgate opens as dam hits 113% of capacity"),
    ]),
    ("EAST ASIA", [
        (27, "Seoul — Kospi +4.34% to 4,915.68; Samsung and SK hynix lead chip rally"),
        (28, "Tokyo — Nikkei +2.11% to 58,711; core inflation 2.9%, a 16-month high"),
        (29, "Seoul — Six North Korean fishermen sent home; a seventh chooses to stay"),
        (30, "Taipei — Campaign ends; 30 Chinese warplanes, 26 cross the median line"),
    ]),
    ("SOUTH ASIA", [
        (31, "Mumbai — India-US trade deal 'close to culmination', says minister Goyal"),
        (32, "New Delhi — Cabinet clears bigger parliament, 33% women's quota bill"),
        (33, "Islamabad — ADB approves $468m in concessional loans for Pakistan"),
    ]),
    ("SE ASIA", [
        (34, "Bogor — Search called off for 14 missing miners; 13 bodies identified"),
        (35, "Manila — VP Duterte rules out resigning ahead of impeachment verdict"),
        (36, "Hanoi — CPTPP opens accession talks with UAE, Indonesia, Philippines"),
        (37, "Bangkok — Thai–Cambodia sea-border conciliation ends, joint group set up"),
    ]),
    ("NORTH AMERICA", [
        (38, "Ottawa — Supreme Court upholds Quebec's Bill 21 secularism law"),
        (39, "Mexico City — Mexico files formal complaint over US DEA tip lines"),
        (40, "San Jose — OpenAI countersues Apple over trade secrets"),
        (41, "New York — Gold rebounds to ~$3,670/oz from a 15-month low"),
        (42, "Washington — Air Force Cloud One breach reported Friday (Reuters)"),
    ]),
    ("LATIN AMERICA", [
        (43, "Rio — Brazil jobless rate matches record low 5.1%; 103.7m in work"),
        (44, "Niterói — Lula: no cuts to benefits for the poor; 200 more institutes"),
    ]),
    ("OCEANIA", [
        (45, "Melbourne — North Melbourne win AFLW three-peat, beat Melbourne 44–18"),
        (46, "Christchurch — Test day 1: New Zealand 246-5 against India"),
        (47, "Canberra — Gas reservation law passes: up to 20% of LNG kept for home use"),
    ]),
    ("GLOBAL", [
        (48, "Rome — UN agencies warn of 16 hunger hotspots, 10 of them in Africa"),
    ]),
]
STATS = [
    ("65/130", "NZ coalition seats: one short"),
    ("+4.2%", "China's CSI 300: best day in 2 years"),
    ("155", "drones fired at Ukraine overnight"),
    ("114.81", "Malinin's skating world record"),
    ("€556bn", "German 2027 budget passed"),
    ("123", "deaths in Kenyan cult verdict"),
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
VERDICT_COLORS = {"OFFICIAL": GREEN, "REPORTED": NAVY2, "CLAIM": GOLD}

def draw_pictured(x, y, w, h, s, headline_size=17, body_size=11, scene_frac=0.30):
    num, place, tag, tagbg, scene_fn, region_line, headline, body, source, verdict = s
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
    # verdict chip bottom-right
    vf = F("sans_b", 8.5)
    vw = tw(verdict, vf) + 8
    chip(x + w - 6 - vw, src_y - 1, verdict, VERDICT_COLORS[verdict], WHITE, vf, 4)

def build():
    # ----- top bar -----
    rect(0, 0, W, 24, fill=NAVY)
    text(12, 4, "THE WORLD IN ONE DAY", F("sans_b", 12), WHITE)
    n_total = len(PICTURED) + sum(len(g[1]) for g in DIGEST_GROUPS)
    text(W - 12, 4, f"{n_total} STORIES · 10 REGIONS · EVERY ONE DATE-CHECKED", F("sans_b", 11), (250, 214, 110), "ra")

    # ----- masthead -----
    text(W / 2, 26, "Friday 27 November 2026", F("serif_b", 48), INK, "ma")
    text(W / 2, 74, LEADS_LINE, F("serif", 14.5), RED, "ma")

    # ----- stats strip -----
    sy = 92
    rect(0, sy, W, sy + 46, fill=NAVY)
    sw = W / len(STATS)
    for i, (big, small) in enumerate(STATS):
        sx = i * sw
        if i:
            dr.line([sx, sy + 6, sx, sy + 40], fill=(70, 90, 130), width=1)
        text(sx + sw / 2, sy + 4, big, F("serif_b", 21), (250, 214, 110), "ma")
        # small caption, wrapped to cell width, max 2 lines
        lines = wrap(small, F("sans", 8.5), sw - 12)[:2]
        ly = sy + 28
        for ln in lines:
            text(sx + sw / 2, ly, ln, F("sans", 8.5), (210, 220, 238), "ma")
            ly += 10

    # ----- region chips -----
    counts = {}
    for s in PICTURED:
        counts[s[5].split(" ·")[0]] = counts.get(s[5].split(" ·")[0], 0) + 1
    for region, items in DIGEST_GROUPS:
        counts[region] = counts.get(region, 0) + len(items)
    order = ["EUROPE", "MIDDLE EAST", "AFRICA", "EAST ASIA", "SOUTH ASIA", "SE ASIA",
             "NORTH AMERICA", "LATIN AMERICA", "OCEANIA", "GLOBAL"]
    labels = [f"{r} {counts.get(r, 0)}" for r in order]
    fnt = F("sans_b", 10)
    total_w = sum(tw(l, fnt) + 12 for l in labels) + 5 * (len(labels) - 1)
    cx = (W - total_w) / 2
    for r, l in zip(order, labels):
        cx = chip(cx, 142, l, REGION_COLORS[r], WHITE, fnt, 6) + 5

    # ----- UTC timeline -----
    rect(0, 166, W, 188, fill=INK)
    text(10, 171, "UTC", F("sans_b", 11), (250, 214, 110))
    tx = 52
    tf = F("sans", 10)
    for t, lab in TIMELINE:
        s = f"{t} {lab}"
        if tx + tw(s, tf) > W - 12:
            break
        text(tx, 172, s, tf, WHITE)
        tx += tw(s, tf) + 14
        if tx < W - 30:
            text(tx - 9, 171, "·", F("sans_b", 11), (250, 214, 110))

    # ----- lead row: 3 panels -----
    y = 194
    lw = (W - 24 - 16) / 3
    for i in range(3):
        draw_pictured(12 + i * (lw + 8), y, lw, 186, PICTURED[i], 18, 11, 0.30)
    y += 194

    # ----- rows 2 and 3: 5 panels each -----
    mw = (W - 24 - 32) / 5
    for i in range(5):
        draw_pictured(12 + i * (mw + 8), y, mw, 156, PICTURED[3 + i], 14, 10, 0.24)
    y += 164
    for i in range(5):
        draw_pictured(12 + i * (mw + 8), y, mw, 156, PICTURED[8 + i], 14, 10, 0.24)
    y += 164

    # ----- digest + map -----
    text(12, y + 1, "ALSO ON FRIDAY 27 NOVEMBER — BY REGION", F("sans_b", 12.5), NAVY)
    y += 18
    map_w = 252
    map_h = 150
    col_w = (W - 24 - map_w - 24) / 3
    col_x = [12, 12 + col_w + 8, 12 + 2 * (col_w + 8)]
    # build display lines: ("H", region) headers and ("I", region, num, text) items
    lines = []
    for region, items in DIGEST_GROUPS:
        lines.append(("H", region, None, None))
        for num, txt in items:
            lines.append(("I", region, num, txt))
    HEAD_H, ITEM_H = 13, 11
    total_h = sum(HEAD_H if l[0] == "H" else ITEM_H for l in lines)
    target = total_h / 3
    cols, cur, cur_h = [], [], 0
    for l in lines:
        lh = HEAD_H if l[0] == "H" else ITEM_H
        if cur and cur_h + lh > target and len(cols) < 2:
            cols.append(cur)
            cur, cur_h = [], 0
        cur.append(l)
        cur_h += lh
    cols.append(cur)
    df = F("sans", 8.5)
    hf = F("sans_b", 8.5)
    for ci in range(3):
        cy = y
        for kind, region, num, txt in cols[ci]:
            if kind == "H":
                rect(col_x[ci], cy, col_x[ci] + col_w, cy + 11, fill=REGION_COLORS[region])
                text(col_x[ci] + 4, cy + 1, region, hf, WHITE)
                cy += HEAD_H
            else:
                dr.ellipse([col_x[ci], cy, col_x[ci] + 11, cy + 11], fill=REGION_COLORS[region])
                text(col_x[ci] + 5.5, cy + 0.5, str(num), F("sans_b", 7.5), WHITE, "ma")
                t = txt
                while tw(t, df) > col_w - 15 and " " in t:
                    t = t.rsplit(" ", 1)[0]
                if t != txt:
                    t = t.rstrip(" ,;:—-") + "…"
                text(col_x[ci] + 14, cy, t, df, INK)
                cy += ITEM_H
    pins = [(0.93, 0.78, 1), (0.80, 0.30, 2), (0.16, 0.28, 3), (0.53, 0.20, 4),
            (0.49, 0.18, 5), (0.60, 0.34, 6), (0.84, 0.28, 7), (0.83, 0.27, 8),
            (0.70, 0.38, 9), (0.48, 0.17, 10), (0.58, 0.36, 11), (0.56, 0.55, 12),
            (0.46, 0.24, 13)]
    world_map(W - 12 - map_w, y, map_w, map_h, pins)
    text(W - 12 - map_w, y + map_h + 4, "WHERE IT HAPPENED — pins = pictured stories 1–13", F("sans_b", 9), GREY)

    # ----- date check footer -----
    fy = H - 112
    rect(12, fy, W - 12, fy + 62, fill=(252, 240, 238), outline=RED, width=2)
    text(20, fy + 6, "DATE CHECK", F("sans_b", 12), RED)
    para(20, fy + 23, "Every story on this page happened or was first reported on Friday 27 November 2026 (any time zone). "
                      "Left out because they happened on an earlier day: " + DATE_LEFT_OUT,
         F("sans", 10.5), W - 40, INK, 1.16, 3)

    # ----- how-sure line -----
    hy = fy + 68
    text(12, hy, "HOW SURE:", F("sans_b", 10), NAVY)
    x = 12 + tw("HOW SURE: ", F("sans_b", 10))
    for lab, desc in [("OFFICIAL", "an authority's own count or statement"),
                      ("REPORTED", "carried by the named wire"),
                      ("CLAIM", "one side's account, labelled as such")]:
        x = chip(x, hy - 1, lab, VERDICT_COLORS[lab], WHITE, F("sans_b", 8.5), 4) + 4
        text(x, hy, desc, F("sans", 9.5), GREY)
        x += tw(desc, F("sans", 9.5)) + 14
    text(12, hy + 18, "Scenes are drawn illustrations, not photographs. Sources named under every story.",
         F("sans_i", 9.5), GREY)

    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT}: {os.path.getsize(OUT)} bytes")

if __name__ == "__main__":
    build()
