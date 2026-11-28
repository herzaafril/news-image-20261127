#!/usr/bin/env python3
"""Draw the news-image-20261127 entry V3: a 1024x1024 broadsheet of Friday 27 November 2026.

32 date-verified stories in 7 regions: 13 pictured stories with large drawn scenes,
a "day in numbers" sidebar, a 19-story digest, a world map and a DATE CHECK footer.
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
YELLOW   = (250, 214, 110)

REGION_COLORS = {
    "EUROPE":      (31, 78, 160),
    "ASIA":        (178, 34, 34),
    "AMERICAS":    (24, 110, 70),
    "AFRICA":      (146, 44, 92),
    "OCEANIA":     (110, 60, 160),
    "MIDDLE EAST": (176, 92, 20),
    "GLOBAL":      (70, 76, 90),
}
REGION_ORDER = ["EUROPE", "ASIA", "AMERICAS", "AFRICA", "OCEANIA", "MIDDLE EAST", "GLOBAL"]
VERDICT_COLORS = {"OFFICIAL": GREEN, "REPORTED": NAVY2, "CLAIM": GOLD}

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

# ---------- scene painters (all scale to the given box) ----------
def scene_nz(x, y, w, h):
    """Wellington: Beehive + parliament seats arc."""
    rect(x, y, x + w, y + h, fill=(214, 232, 244))
    grass = y + h - 20
    rect(x, grass, x + w, y + h, fill=(120, 170, 100))
    bx = x + w * 0.15
    step_h = max(4, int((h - 26) / 5))
    for i in range(4):
        bw = 44 - i * 8
        rect(bx - bw / 2, grass - (i + 1) * step_h, bx + bw / 2, grass - i * step_h,
             fill=(196, 172, 128), outline=(150, 128, 92))
    blocs = [(58, (90, 110, 180)), (7, (240, 180, 60)), (65, (60, 140, 90))]
    total = sum(b[0] for b in blocs)
    cx, cy = x + w * 0.65, grass - 2
    rows = 5
    r_max = max(16, h - 28)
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
            px = cx - radius * math.cos(ang)
            py = cy - radius * math.sin(ang)
            dr.ellipse([px - 2.4, py - 2.4, px + 2.4, py + 2.4], fill=queue[qi])
            qi += 1
    banner(x, y + h - 19, w, "ONE SEAT SHORT", NAVY, WHITE, 11)

def scene_shanghai(x, y, w, h):
    """Shanghai skyline + rising chart."""
    rect(x, y, x + w, y + h, fill=(206, 226, 242))
    base = y + h - 16
    rect(x, base, x + w, y + h, fill=(70, 90, 120))
    towers = [(0.06, 0.42, 14), (0.16, 0.62, 12), (0.27, 0.38, 16), (0.55, 0.55, 13),
              (0.66, 0.72, 15), (0.78, 0.46, 12), (0.88, 0.60, 14)]
    for fx, fh, twd in towers:
        tx = x + w * fx
        th = (h - 22) * fh
        rect(tx, base - th, tx + twd, base, fill=(46, 70, 110))
        for wy in range(int(base - th) + 4, int(base) - 4, 7):
            for wx in range(int(tx) + 3, int(tx + twd) - 2, 5):
                dr.point((wx, wy), fill=(250, 224, 130))
    # Oriental Pearl tower: mast + two spheres
    px = x + w * 0.42
    dr.line([px, base, px, y + 8], fill=(120, 60, 90), width=3)
    dr.ellipse([px - 9, y + h * 0.30, px + 9, y + h * 0.30 + 18], fill=(200, 90, 110))
    dr.ellipse([px - 6, y + h * 0.52, px + 6, y + h * 0.52 + 12], fill=(200, 90, 110))
    # chart arrow
    pts = [(x + 8, base - 6), (x + w * 0.35, base - h * 0.30),
           (x + w * 0.62, base - h * 0.42), (x + w - 14, y + 10)]
    dr.line(pts, fill=RED, width=3)
    dr.polygon([(x + w - 14, y + 6), (x + w - 26, y + 10), (x + w - 15, y + 18)], fill=RED)
    banner(x, y + h - 19, w, "CSI 300 +4.2%", RED, WHITE, 11)

def scene_wallst(x, y, w, h):
    """New York skyline + rising line."""
    rect(x, y, x + w, y + h, fill=(216, 232, 246))
    base = y + h - 16
    rect(x, base, x + w, y + h, fill=(60, 80, 110))
    towers = [(0.05, 0.55, 15), (0.15, 0.78, 13), (0.26, 0.48, 17), (0.40, 0.66, 12),
              (0.52, 0.85, 14), (0.64, 0.58, 16), (0.76, 0.74, 13), (0.87, 0.50, 15)]
    for fx, fh, twd in towers:
        tx = x + w * fx
        th = (h - 22) * fh
        rect(tx, base - th, tx + twd, base, fill=(40, 62, 100))
        for wy in range(int(base - th) + 4, int(base) - 4, 7):
            for wx in range(int(tx) + 3, int(tx + twd) - 2, 5):
                dr.point((wx, wy), fill=(250, 224, 130))
    pts = [(x + 8, base - 8), (x + w * 0.30, base - h * 0.34),
           (x + w * 0.55, base - h * 0.30), (x + w - 12, y + 8)]
    dr.line(pts, fill=GREEN, width=3)
    dr.polygon([(x + w - 12, y + 4), (x + w - 24, y + 8), (x + w - 13, y + 16)], fill=GREEN)
    banner(x, y + h - 19, w, "S&P +1.60%", GREEN, WHITE, 11)

def scene_drones(x, y, w, h):
    """Night sky over Ukraine: drone dots + searchlight beams."""
    rect(x, y, x + w, y + h, fill=(22, 30, 56))
    rng = random.Random(20261127)
    for _ in range(46):
        px = x + rng.uniform(4, w - 4)
        py = y + rng.uniform(4, h - 30)
        dr.ellipse([px - 1.6, py - 1.6, px + 1.6, py + 1.6], fill=(250, 200, 90))
    for fx in (0.18, 0.5, 0.82):
        bx = x + w * fx
        dr.polygon([(bx - 3, y + h - 16), (bx + 3, y + h - 16), (bx + 14, y + 6), (bx - 14, y + 6)],
                   fill=(70, 84, 120))
    rect(x, y + h - 16, x + w, y + h, fill=(14, 18, 34))
    for fx in (0.10, 0.38, 0.66, 0.90):
        bx = x + w * fx
        rect(bx - 8, y + h - 30, bx + 8, y + h - 16, fill=(36, 44, 66))
    banner(x, y + h - 19, w, "155 DRONES", RED, WHITE, 11)

def scene_berlin(x, y, w, h):
    """Bundestag dome + euro coins."""
    rect(x, y, x + w, y + h, fill=(220, 234, 246))
    base = y + h - 16
    rect(x, base, x + w, y + h, fill=(110, 130, 110))
    bx0, bx1 = x + w * 0.16, x + w * 0.66
    bh = h * 0.36
    rect(bx0, base - bh, bx1, base, fill=(210, 200, 180), outline=(150, 140, 115))
    for i in range(6):
        cx = bx0 + 8 + i * ((bx1 - bx0 - 16) / 5)
        dr.line([cx, base - bh + 4, cx, base - 3], fill=(150, 140, 115), width=2)
    dcx = (bx0 + bx1) / 2
    dtop = base - bh
    dome_r = max(8, int(h * 0.22))
    dr.pieslice([dcx - dome_r, dtop - dome_r, dcx + dome_r, dtop + dome_r * 0.6], 180, 360, fill=(120, 170, 200))
    dr.line([dcx, dtop - dome_r, dcx, dtop - dome_r - 6], fill=(90, 90, 90), width=2)
    for i, (fx, fy) in enumerate([(0.74, 0.30), (0.84, 0.48), (0.76, 0.62)]):
        px, py = x + w * fx, y + h * fy
        dr.ellipse([px - 9, py - 9, px + 9, py + 9], fill=(240, 200, 80), outline=(190, 150, 40))
        text(px, py - 6, "€", F("sans_b", 12), (140, 105, 20), "ma")
    banner(x, y + h - 19, w, "€556bn BUDGET", NAVY, WHITE, 11)

def scene_ship(x, y, w, h):
    """Container ship + jet over the Gulf of Oman."""
    rect(x, y, x + w, y + h, fill=(196, 222, 240))
    sea_top = y + h * 0.60
    rect(x, sea_top, x + w, y + h, fill=SEA)
    for i in range(3):
        wy = sea_top + 3 + i * 4
        for wx in range(int(x) + 6, int(x + w) - 8, 16):
            dr.line([wx, wy, wx + 7, wy], fill=(120, 170, 210), width=1)
    hull_y = sea_top - h * 0.14
    dr.polygon([(x + 10, hull_y), (x + w - 16, hull_y), (x + w - 28, hull_y + h * 0.14), (x + 22, hull_y + h * 0.14)],
               fill=(40, 52, 74))
    cols = [(200, 80, 60), (60, 130, 190), (240, 180, 60), (80, 170, 110), (150, 90, 180)]
    cw = (w - 70) / 5
    ch = h * 0.16
    for i in range(5):
        rect(x + 16 + i * cw, hull_y - ch, x + 16 + (i + 1) * cw - 2, hull_y, fill=cols[i])
    rect(x + w - 40, hull_y - h * 0.30, x + w - 24, hull_y, fill=(230, 230, 224))
    jx, jy = x + w * 0.70, y + h * 0.10
    dr.polygon([(jx - 16, jy + 5), (jx + 4, jy), (jx + 18, jy + 2), (jx + 6, jy + 5),
                (jx + 10, jy + 10), (jx + 2, jy + 7), (jx - 10, jy + 10)], fill=(60, 70, 90))
    banner(x, y + h - 19, w, "SHIP DISABLED", NAVY, WHITE, 11)

def scene_skate(x, y, w, h):
    """Figure skater + score ring on ice."""
    rect(x, y, x + w, y + h, fill=(226, 238, 250))
    ice = y + h - 14
    rect(x, ice, x + w, y + h, fill=(190, 216, 240))
    for i in range(4):
        dr.line([x + 8 + i * (w / 4), ice + 4, x + 24 + i * (w / 4), ice + 4], fill=WHITE, width=1)
    sx, sy = x + w * 0.30, ice - 4
    fh = h * 0.62
    dr.ellipse([sx - 5, sy - fh, sx + 5, sy - fh + 10], fill=(230, 190, 160))
    dr.line([sx, sy - fh + 10, sx - 3, sy - fh * 0.45], fill=(120, 40, 90), width=4)
    dr.line([sx - 3, sy - fh * 0.45, sx - 14, sy - 2], fill=(40, 40, 60), width=3)
    dr.line([sx - 3, sy - fh * 0.45, sx + 12, sy - fh * 0.62], fill=(40, 40, 60), width=3)
    dr.line([sx, sy - fh + 12, sx - 13, sy - fh + 4], fill=(230, 190, 160), width=3)
    dr.line([sx, sy - fh + 12, sx + 13, sy - fh + 16], fill=(230, 190, 160), width=3)
    rx, ry = x + w * 0.78, y + h * 0.46
    dr.ellipse([rx - 19, ry - 19, rx + 19, ry + 19], outline=TEAL, width=3)
    text(rx, ry - 8, "114.81", F("sans_b", 13), TEAL, "ma")
    banner(x, y + h - 19, w, "WORLD RECORD", TEAL, WHITE, 11)

def scene_strike(x, y, w, h):
    """Picket line with placards."""
    rect(x, y, x + w, y + h, fill=(224, 234, 246))
    ground = y + h - 16
    rect(x, ground, x + w, y + h, fill=(150, 150, 140))
    fh = h * 0.52
    for i in range(5):
        px = x + w * (0.12 + i * 0.19)
        dr.ellipse([px - 4, ground - fh, px + 4, ground - fh + 8], fill=(230, 190, 160))
        rect(px - 5, ground - fh + 8, px + 5, ground - 8, fill=(70, 90, 150))
        dr.line([px, ground - 8, px - 4, ground], fill=(50, 50, 60), width=2)
        dr.line([px, ground - 8, px + 4, ground], fill=(50, 50, 60), width=2)
        if i % 2 == 0:
            dr.line([px + 4, ground - fh + 12, px + 10, ground - fh], fill=(230, 190, 160), width=2)
            rect(px + 3, ground - fh - 14, px + 17, ground - fh, fill=WHITE, outline=GREY)
            dr.line([px + 6, ground - fh - 9, px + 14, ground - fh - 9], fill=RED, width=2)
            dr.line([px + 6, ground - fh - 5, px + 14, ground - fh - 5], fill=INK, width=1)
    banner(x, y + h - 19, w, "40,000 ON STRIKE", GOLD, WHITE, 11)

def scene_lamp(x, y, w, h):
    """Temple lamp with flame."""
    rect(x, y, x + w, y + h, fill=(250, 240, 214))
    base = y + h - 16
    rect(x, base, x + w, y + h, fill=(160, 120, 80))
    cx = x + w * 0.5
    stem_top = base - h * 0.24
    rect(cx - 26, base - 8, cx + 26, base, fill=(120, 85, 45))
    rect(cx - 5, stem_top, cx + 5, base - 8, fill=(120, 85, 45))
    dr.ellipse([cx - 20, stem_top - 8, cx + 20, stem_top + 6], fill=(190, 140, 60), outline=(140, 100, 40))
    for r, c in [(11, (252, 226, 150)), (8, (250, 200, 90)), (5, (246, 160, 50))]:
        dr.ellipse([cx - r, stem_top - 8 - r * 1.2, cx + r, stem_top - 8 + r * 0.4], fill=c)
    dr.polygon([(cx - 4, stem_top - 6), (cx, stem_top - 18), (cx + 4, stem_top - 6)], fill=(240, 120, 30))
    banner(x, y + h - 19, w, "LAMP LIT", NAVY2, WHITE, 11)

def scene_plane(x, y, w, h):
    """Parked airliner on a grey apron."""
    rect(x, y, x + w, y + h, fill=(216, 228, 240))
    ground = y + h - 16
    rect(x, ground, x + w, y + h, fill=(140, 144, 150))
    py = ground - h * 0.30
    dr.ellipse([x + 12, py - 8, x + w - 18, py + 8], fill=WHITE, outline=(120, 130, 145))
    dr.polygon([(x + w - 34, py - 5), (x + w - 20, py - h * 0.34), (x + w - 14, py - h * 0.30), (x + w - 22, py - 3)],
               fill=(180, 60, 60))
    dr.polygon([(x + w * 0.42, py + 4), (x + w * 0.55, py + 14), (x + w * 0.60, py + 14), (x + w * 0.52, py + 2)],
               fill=(170, 178, 190))
    for i in range(9):
        wx = x + 26 + i * ((w - 80) / 8)
        dr.ellipse([wx - 2, py - 3, wx + 2, py + 1], fill=(90, 130, 170))
    dr.line([x + 20, py + 6, x + 20, ground], fill=(90, 90, 90), width=2)
    dr.line([x + w * 0.55, py + 8, x + w * 0.55, ground], fill=(90, 90, 90), width=2)
    banner(x, y + h - 19, w, "BANKRUPT", RED, WHITE, 11)

def scene_race(x, y, w, h):
    """F1 car side profile."""
    rect(x, y, x + w, y + h, fill=(240, 226, 200))
    ground = y + h - 16
    rect(x, ground, x + w, y + h, fill=(90, 90, 96))
    for i in range(6):
        dr.line([x + 6 + i * (w / 6), ground + 6, x + 16 + i * (w / 6), ground + 6], fill=WHITE, width=2)
    cy = ground - h * 0.26
    dr.polygon([(x + 8, cy), (x + w * 0.30, cy - 7), (x + w * 0.52, cy - 9),
                (x + w * 0.72, cy - 5), (x + w - 10, cy - 2), (x + w - 10, cy + 4), (x + 8, cy + 4)],
               fill=(30, 90, 150))
    dr.polygon([(x + w * 0.44, cy - 9), (x + w * 0.50, cy - h * 0.30), (x + w * 0.60, cy - h * 0.30), (x + w * 0.64, cy - 7)],
               fill=(20, 60, 110))
    dr.ellipse([x + w * 0.50, cy - h * 0.30, x + w * 0.50 + 9, cy - h * 0.30 + 9], fill=(240, 200, 60))
    dr.polygon([(x + w - 16, cy - 4), (x + w - 6, cy - h * 0.34), (x + w - 2, cy - h * 0.34), (x + w - 8, cy - 2)],
               fill=(30, 90, 150))
    for fx in (0.20, 0.80):
        wx = x + w * fx
        dr.ellipse([wx - 11, ground - 11, wx + 11, ground + 11], fill=(24, 24, 28))
        dr.ellipse([wx - 5, ground - 5, wx + 5, ground + 5], fill=(170, 170, 170))
    banner(x, y + h - 19, w, "P1 · P2", RED, WHITE, 11)

def scene_scales(x, y, w, h):
    """Scales of justice."""
    rect(x, y, x + w, y + h, fill=(238, 230, 214))
    base = y + h - 16
    rect(x, base, x + w, y + h, fill=(150, 120, 85))
    cx = x + w * 0.5
    dr.line([cx, y + 12, cx, base - 6], fill=(120, 95, 50), width=4)
    dr.line([cx - w * 0.30, y + 18, cx + w * 0.30, y + 18], fill=(120, 95, 50), width=3)
    dr.ellipse([cx - 5, y + 7, cx + 5, y + 17], fill=(160, 125, 60))
    rect(cx - 16, base - 6, cx + 16, base, fill=(120, 95, 50))
    for sgn in (-1, 1):
        px = cx + sgn * w * 0.30
        dr.line([px, y + 18, px - 13, y + 40], fill=(120, 95, 50), width=1)
        dr.line([px, y + 18, px + 13, y + 40], fill=(120, 95, 50), width=1)
        dr.pieslice([px - 16, y + 34, px + 16, y + 52], 0, 180, fill=(190, 150, 70))
    banner(x, y + h - 19, w, "GUILTY", RED, WHITE, 11)

def scene_ballot(x, y, w, h):
    """Ballot box with a paper going in."""
    rect(x, y, x + w, y + h, fill=(222, 234, 246))
    base = y + h - 16
    rect(x, base, x + w, y + h, fill=(120, 140, 120))
    bx0, bx1 = x + w * 0.28, x + w * 0.72
    bh = h * 0.30
    rect(bx0, base - bh, bx1, base, fill=(60, 90, 140), outline=(40, 64, 104))
    rect(bx0 - 3, base - bh - 5, bx1 + 3, base - bh, fill=(40, 64, 104))
    dr.line([bx0 + 8, base - bh - 3, bx1 - 8, base - bh - 3], fill=INK, width=2)
    px = (bx0 + bx1) / 2
    rect(px - 11, base - bh - 15, px + 11, base - bh - 5, fill=WHITE, outline=GREY)
    dr.line([px - 6, base - bh - 11, px + 6, base - bh - 11], fill=GREY, width=1)
    dr.line([px - 6, base - bh - 8, px + 6, base - bh - 8], fill=GREY, width=1)
    text(px, base - bh + 4, "VOTE", F("sans_b", 11), WHITE, "ma")
    banner(x, y + h - 19, w, "VOTE SUNDAY", NAVY2, WHITE, 11)

def world_map(x, y, w, h, pins):
    """Stylised world map: continent blobs on a sea panel, numbered pins."""
    rect(x, y, x + w, y + h, fill=(186, 214, 234), outline=LGREY)
    land = (150, 186, 130)
    # North America
    dr.polygon([(x + w*0.04, y + h*0.28), (x + w*0.10, y + h*0.12), (x + w*0.24, y + h*0.10),
                (x + w*0.30, y + h*0.24), (x + w*0.26, y + h*0.38), (x + w*0.18, y + h*0.44),
                (x + w*0.10, y + h*0.40)], fill=land)
    # South America
    dr.polygon([(x + w*0.20, y + h*0.50), (x + w*0.28, y + h*0.52), (x + w*0.30, y + h*0.66),
                (x + w*0.24, y + h*0.84), (x + w*0.19, y + h*0.66)], fill=land)
    # Europe
    dr.polygon([(x + w*0.44, y + h*0.26), (x + w*0.48, y + h*0.14), (x + w*0.56, y + h*0.16),
                (x + w*0.56, y + h*0.28), (x + w*0.48, y + h*0.32)], fill=land)
    # Africa
    dr.polygon([(x + w*0.46, y + h*0.38), (x + w*0.58, y + h*0.36), (x + w*0.60, y + h*0.52),
                (x + w*0.54, y + h*0.72), (x + w*0.48, y + h*0.56)], fill=land)
    # Asia
    dr.polygon([(x + w*0.56, y + h*0.14), (x + w*0.78, y + h*0.10), (x + w*0.90, y + h*0.20),
                (x + w*0.86, y + h*0.34), (x + w*0.74, y + h*0.46), (x + w*0.64, y + h*0.40),
                (x + w*0.58, y + h*0.28)], fill=land)
    # SE Asia islands
    for fx, fy in [(0.76, 0.52), (0.82, 0.56), (0.70, 0.56)]:
        dr.ellipse([x + w*fx - 5, y + h*fy - 3, x + w*fx + 5, y + h*fy + 3], fill=land)
    # Australia + NZ
    dr.polygon([(x + w*0.78, y + h*0.64), (x + w*0.90, y + h*0.62), (x + w*0.92, y + h*0.76),
                (x + w*0.80, y + h*0.78)], fill=land)
    dr.ellipse([x + w*0.93, y + h*0.80, x + w*0.97, y + h*0.86], fill=land)
    for fx, fy, n in pins:
        px, py = x + w * fx, y + h * fy
        dr.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED, outline=WHITE, width=1)
        text(px, py - 5, str(n), F("sans_b", 8), WHITE, "ma")

# ---------- story data (all date-verified Friday 27 Nov 2026; see verified-stories.md) ----------
# Pictured: (num, place, tag, tagbg, scene_fn, region, field, headline, body, source, verdict, why)
PICTURED = [
    (1, "WELLINGTON", "65 OF 130", NAVY2, scene_nz,
     "OCEANIA", "ELECTION", "Final count leaves coalition one seat short",
     "National, ACT and NZ First hold 65 of 130 seats; the Opportunity Party's 7 MPs decide.",
     "Electoral Commission · RNZ", "OFFICIAL", "Another election is possible."),
    (2, "SHANGHAI", "+4.2%", RED, scene_shanghai,
     "ASIA", "MARKETS", "Beijing's pledge sends Chinese shares soaring",
     "A State Council pledge lifts the CSI 300 4.2%, its best day since October 2024.",
     "Reuters · CNBC", "OFFICIAL", "Beijing backs its market."),
    (3, "NEW YORK", "S&P +1.60%", GREEN, scene_wallst,
     "AMERICAS", "MARKETS", "Wall St rally caps best week in 19 months",
     "S&P 500 +1.60% to 7,297.49 in a half-day session; the week gained 5.6%.",
     "AP · NYSE", "OFFICIAL", "Strongest week since April 2025."),
    (4, "UKRAINE", "155 DRONES", RED, scene_drones,
     "EUROPE", "WAR", "Russian drones hit rail and power",
     "110 of 155 downed by 08:00; hits at 27 locations.",
     "Ukrainian Air Force · Ukrinform", "OFFICIAL", ""),
    (5, "BERLIN", "317–260", NAVY2, scene_berlin,
     "EUROPE", "BUDGET", "Germany's parliament backs a €556bn budget",
     "Passed 317–260; new borrowing €210.4bn, defence €109.7bn.",
     "Reuters · Bundestag", "OFFICIAL", ""),
    (6, "GULF OF OMAN", "CLAIM", GOLD, scene_ship,
     "MIDDLE EAST", "WAR", "US says it disabled Iran blockade runner",
     "Jets hit Pacific Archer Thu; Iran claims a mine.",
     "CENTCOM · Reuters · AP", "CLAIM", ""),
    (7, "TOKYO", "114.81", TEAL, scene_skate,
     "ASIA", "SPORT", "Malinin skates to a world-record 114.81",
     "His short programme beats Nathan Chen's 113.97 from 2022.",
     "Reuters · ISU", "OFFICIAL", ""),
    (8, "SEOUL", "STRIKE", GOLD, scene_strike,
     "ASIA", "LABOUR", "40,000 school workers strike",
     "One-day nationwide strike; higher pay demanded.",
     "Yonhap · KBS", "REPORTED", ""),
    (9, "MADURAI", "COURT", NAVY2, scene_lamp,
     "ASIA", "COURTS", "Court orders temple lamp lit",
     "Lamp lit Saturday; trustees suspended, contempt notices.",
     "Live Law · Bar and Bench", "OFFICIAL", ""),
    (10, "OSLO", "BANKRUPT", RED, scene_plane,
     "EUROPE", "AVIATION", "Norse Atlantic files for bankruptcy",
     "All flights off; lessors reclaim 12 Boeing 787s.",
     "Reuters", "REPORTED", ""),
    (11, "LUSAIL", "P1 + P2", RED, scene_race,
     "MIDDLE EAST", "SPORT", "Antonelli fastest in Qatar GP practice",
     "Mercedes 1–2 in both sessions; FP2 best 1:23.077.",
     "Formula1.com · FIA", "OFFICIAL", ""),
    (12, "MOMBASA", "GUILTY", RED, scene_scales,
     "AFRICA", "JUSTICE", "Cult leader guilty over 123 deaths",
     "Manslaughter verdict; already serving 200 years.",
     "Reuters · AP", "OFFICIAL", ""),
    (13, "MADRID", "VOTE SUN", NAVY2, scene_ballot,
     "EUROPE", "ELECTION", "Spain's campaign ends; vote Sunday",
     "Final rallies Friday; PP ~31%, PSOE ~29% in last polls.",
     "Reuters", "REPORTED", ""),
]
# Digest: (num, region, field, text) — ordered by region
DIGEST = [
    (14, "EUROPE", "POLITICS", "Kyiv — Zelensky tells BBC: Putin 'can't be a friend'; press Moscow harder"),
    (15, "EUROPE", "MARKETS", "London — FTSE 100 +0.8% to 10,698.81, biggest weekly gain in ~8 months"),
    (16, "EUROPE", "ECONOMY", "Paris — France in technical recession: Q3 GDP −0.2%, third straight fall"),
    (17, "EUROPE", "RELIGION", "Rome — Pope Leo starts Advent parish visits at Sant'Andrea delle Fratte"),
    (18, "EUROPE", "DEFENCE", "Tallinn — Estonia and Latvia scramble NATO jets over drone warnings"),
    (19, "ASIA", "MARKETS", "Seoul — Kospi +4.34% to 4,915.68; Samsung and SK hynix lead chip rally"),
    (20, "ASIA", "MARKETS", "Tokyo — Nikkei +2.11% to 58,711; core inflation 2.9%, a 16-month high"),
    (21, "ASIA", "POLITICS", "Taipei — Campaign ends; 30 Chinese warplanes, 26 cross the median line"),
    (22, "ASIA", "POLITICS", "New Delhi — Cabinet clears bigger parliament, 33% women's quota bill"),
    (23, "ASIA", "DISASTER", "Bogor — Search called off for 14 missing miners; 13 bodies identified"),
    (24, "AMERICAS", "COURTS", "Ottawa — Supreme Court upholds Quebec's Bill 21 secularism law"),
    (25, "AMERICAS", "DIPLOMACY", "Mexico City — Mexico files formal complaint over US DEA tip lines"),
    (26, "AMERICAS", "ECONOMY", "Rio — Brazil jobless rate matches record low 5.1%; 103.7m in work"),
    (27, "AFRICA", "WAR", "Darfur — RSF raids kill 14 in Darfur and Kordofan, rights group says"),
    (28, "AFRICA", "HEALTH", "Kampala — Africa's first mRNA Ebola vaccine trial begins in Uganda"),
    (29, "OCEANIA", "SPORT", "Melbourne — North Melbourne win AFLW three-peat, beat Melbourne 44–18"),
    (30, "OCEANIA", "ENERGY", "Canberra — Gas reservation law passes: up to 20% of LNG kept for home use"),
    (31, "MIDDLE EAST", "POLITICS", "Jerusalem — Eisenkot aims to form a cabinet within 8 days"),
    (32, "GLOBAL", "HEALTH", "Rome — UN agencies warn of 16 hunger hotspots, 10 of them in Africa"),
]
NUMBERS = [
    ("65 of 130", "coalition seats; 66 needed"),
    ("+4.2%", "CSI 300 in one day"),
    ("155", "drones fired; 110 downed"),
    ("€556bn", "Germany's 2027 budget"),
    ("114.81", "Malinin's world record"),
    ("16", "hunger hotspots, up from 13"),
]
TIMELINE = [
    ("01:00", "NZ final count"),
    ("07:00", "Shanghai close"),
    ("11:35", "Malinin record"),
    ("16:30", "FTSE close"),
    ("18:00", "Wall St close"),
]
LEADS_LINE = "NZ coalition loses its majority · China stocks leap 4.2% · Wall St caps best week in 19 months"
DATE_LEFT_OUT = ("EU budget summit Thu 26 Nov · Kuwait drone strike Thu 26 Nov · Thanksgiving storm peak Thu 26 Nov · "
                 "Depardieu trial Thu 26 Nov · Ibiza tanker Thu 26 Nov · SAP job cuts Thu 26 Nov · "
                 "Cairo tanker fire Wed 25 Nov · Musk SpaceX gift Wed 25 Nov.")
DATE_NOT_YET = "Taiwan local elections Sat 28 · Spain's general election Sun 29 · NZ coalition talks ahead."

def draw_pictured(x, y, w, h, s, headline_size=17, body_size=11, scene_frac=0.34):
    num, place, tag, tagbg, scene_fn, region, field, headline, body, source, verdict, why = s
    panel(x, y, w, h)
    yy = story_head(x + 6, y + 5, num, place, tag, tagbg, w - 12)
    scene_h = int(h * scene_frac)
    if scene_fn:
        scene_fn(x + 6, yy, w - 12, scene_h)
        yy += scene_h + 4
    text(x + 6, yy, f"{region} · {field}", F("sans_b", 9.5), REGION_COLORS[region])
    yy += 13
    yy = para(x + 6, yy, headline, F("serif_b", headline_size), w - 12, INK, 1.12, 2)
    yy += 2
    src_y = y + h - 14
    why_y = src_y - 15 if why else src_y
    bf = F("sans", body_size)
    max_body = max(0, int((why_y - 3 - yy) / (bf.size * 1.16)))
    if max_body:
        para(x + 6, yy, body, bf, w - 12, (52, 58, 70), 1.16, max_body)
    if why:
        wf = F("sans_b", 10)
        text(x + 6, why_y, "WHY IT MATTERS ", wf, RED)
        text(x + 6 + tw("WHY IT MATTERS ", wf), why_y, why, F("sans", 10), (52, 58, 70))
    vf = F("sans_b", 8.5)
    vw = tw(verdict, vf) + 8
    src = source
    sf = F("sans_i", 9)
    while src and tw(src, sf) > w - 18 - vw:
        src = src[:-1]
    if src != source and src:
        src = src[:-1] + "…"
    text(x + 6, src_y, src, sf, GREY)
    chip(x + w - 6 - vw, src_y - 1, verdict, VERDICT_COLORS[verdict], WHITE, vf, 4)

def build():
    n_total = len(PICTURED) + len(DIGEST)
    fields = {s[6] for s in PICTURED} | {d[2] for d in DIGEST}
    counts = {}
    for s in PICTURED:
        counts[s[5]] = counts.get(s[5], 0) + 1
    for d in DIGEST:
        counts[d[1]] = counts.get(d[1], 0) + 1

    # ----- top bar -----
    rect(0, 0, W, 24, fill=NAVY)
    text(12, 4, "THE WORLD IN ONE DAY", F("sans_b", 12), WHITE)
    text(W - 12, 4, f"{n_total} STORIES · 7 REGIONS · {len(fields)} FIELDS · EVERY ONE DATE-CHECKED",
         F("sans_b", 11), YELLOW, "ra")

    # ----- masthead -----
    text(W / 2, 26, "Friday 27 November 2026", F("serif_b", 48), INK, "ma")
    text(W / 2, 74, LEADS_LINE, F("serif", 14.5), RED, "ma")

    # ----- region chips -----
    labels = [f"{r} {counts.get(r, 0)}" for r in REGION_ORDER]
    fnt = F("sans_b", 10)
    total_w = sum(tw(l, fnt) + 12 for l in labels) + 5 * (len(labels) - 1)
    cx = (W - total_w) / 2
    for r, l in zip(REGION_ORDER, labels):
        cx = chip(cx, 96, l, REGION_COLORS[r], WHITE, fnt, 6) + 5

    # ----- UTC timeline -----
    rect(0, 120, W, 142, fill=INK)
    text(10, 125, "FRIDAY IN UTC", F("sans_b", 11), YELLOW)
    tx = 118
    tf = F("sans", 10.5)
    for t, lab in TIMELINE:
        s = f"{t} {lab}"
        if tx + tw(s, tf) > W - 12:
            break
        text(tx, 126, s, tf, WHITE)
        tx += tw(s, tf) + 16
        if tx < W - 30:
            text(tx - 11, 125, "·", F("sans_b", 11), YELLOW)

    # ----- lead row: 3 big cards + DAY IN NUMBERS sidebar -----
    y = 150
    side_w = 196
    lead_h = 216
    lw = (W - 24 - side_w - 24) / 3
    for i in range(3):
        draw_pictured(12 + i * (lw + 8), y, lw, lead_h, PICTURED[i], 18, 11, 0.34)
    sx = W - 12 - side_w
    rect(sx, y, sx + side_w, y + lead_h, fill=NAVY)
    text(sx + 10, y + 7, "THE DAY IN NUMBERS", F("sans_b", 12), YELLOW)
    ny = y + 26
    for big, small in NUMBERS:
        text(sx + 10, ny, big, F("serif_b", 17), WHITE)
        ny += 20
        text(sx + 10, ny, small, F("sans", 9), (200, 212, 232))
        ny += 11
    y += lead_h + 8

    # ----- rows 2 and 3: 5 panels each -----
    mw = (W - 24 - 32) / 5
    for i in range(5):
        draw_pictured(12 + i * (mw + 8), y, mw, 168, PICTURED[3 + i], 14, 10, 0.28)
    y += 176
    for i in range(5):
        draw_pictured(12 + i * (mw + 8), y, mw, 168, PICTURED[8 + i], 14, 10, 0.28)
    y += 176

    # ----- digest + map -----
    text(12, y + 1, "ALSO ON FRIDAY 27 NOVEMBER — 19 MORE STORIES, BY REGION", F("sans_b", 12.5), NAVY)
    y += 20
    map_w, map_h = 252, 140
    col_w = (W - 24 - map_w - 24) / 3
    col_x = [12, 12 + col_w + 8, 12 + 2 * (col_w + 8)]
    df = F("sans", 9)
    # split digest into 3 balanced columns by wrapped height (max 2 lines per item)
    def item_lines(txt):
        lines = wrap(txt, df, col_w - 16)
        if len(lines) > 2:
            lines = lines[:2]
            lines[1] = lines[1].rstrip(" ,;:—-") + "…"
        return lines
    def item_h(txt):
        return len(item_lines(txt)) * 10 + 1.5
    total_h = sum(item_h(d[3]) for d in DIGEST)
    target = total_h / 3
    cols, cur, cur_h = [], [], 0
    for d in DIGEST:
        hh = item_h(d[3])
        if cur and cur_h + hh > target and len(cols) < 2:
            cols.append(cur)
            cur, cur_h = [], 0
        cur.append(d)
        cur_h += hh
    cols.append(cur)
    for ci in range(3):
        cy = y
        for num, region, field, txt in cols[ci]:
            dr.ellipse([col_x[ci], cy, col_x[ci] + 12, cy + 12], fill=REGION_COLORS[region])
            text(col_x[ci] + 6, cy + 1, str(num), F("sans_b", 7.5), WHITE, "ma")
            ly = cy
            for ln in item_lines(txt):
                text(col_x[ci] + 16, ly, ln, df, INK)
                ly += 10
            cy = ly + 1.5
    pins = [(0.95, 0.80, 1), (0.82, 0.30, 2), (0.17, 0.28, 3), (0.55, 0.20, 4),
            (0.50, 0.17, 5), (0.61, 0.34, 6), (0.85, 0.28, 7), (0.84, 0.27, 8),
            (0.71, 0.40, 9), (0.49, 0.16, 10), (0.59, 0.36, 11), (0.56, 0.55, 12),
            (0.46, 0.24, 13)]
    world_map(W - 12 - map_w, y, map_w, map_h, pins)
    text(W - 12 - map_w, y + map_h + 4, "WHERE IT HAPPENED — pins = pictured stories 1–13", F("sans_b", 9), GREY)

    # ----- date check footer -----
    fy = H - 108
    rect(12, fy, W - 12, fy + 58, fill=(252, 240, 238), outline=RED, width=2)
    text(20, fy + 5, "DATE CHECK", F("sans_b", 12), RED)
    para(20, fy + 21, "Every story on this page happened or was first reported on Friday 27 November 2026 (any time zone). "
                      "Left out because they happened on an earlier day: " + DATE_LEFT_OUT +
                      " Left out, not yet happened: " + DATE_NOT_YET,
         F("sans", 10.5), W - 40, INK, 1.16, 3)

    # ----- how-sure line -----
    hy = fy + 64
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
