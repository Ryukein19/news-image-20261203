#!/usr/bin/env python3
"""News-image 20261203 v3: Thursday 3 December 2026, the world in one image.

Pure standard library. Draws a 1024x1024 front page: date masthead, THURSDAY
IN NUMBERS strip, UTC strip, 3 hero cards with drawn scenes, 10 medium cards
with drawn mini-scenes and big-number badges, 35 one-liner briefs (48 stories,
10 regions, 13 fields), dotted world map with numbered pins, compact DATE
CHECK. All lettering is a hand-built vector stroke font (smooth lines, no
bitmap pixels). Writes /output/entry.png. Deterministic: no clock, no
randomness, no network.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER   = (246, 241, 227)   # bright cream newsprint
PAPER2  = (238, 231, 210)   # slightly deeper cream
INK     = (25, 21, 18)      # near-black ink
INKSOFT = (74, 68, 60)      # secondary ink
RED     = (166, 43, 31)     # masthead red
NAVY    = (30, 58, 95)      # stat band
NAVY2   = (24, 46, 76)
GOLD    = (185, 138, 29)
CREAMTX = (246, 241, 227)   # text on navy
GREEN   = (46, 107, 46)
TEAL    = (20, 101, 90)
OCHRE   = (122, 90, 18)
PURPLE  = (122, 46, 107)
CYANB   = (46, 122, 138)
SLATE   = (74, 74, 85)
ORANGE  = (198, 93, 31)
HAIR    = (203, 194, 172)   # hairline rules
DOTC    = (107, 101, 88)    # map dots
UPC     = (127, 212, 138)   # green on navy
DNC     = (255, 138, 122)   # red on navy
DCBG    = (243, 218, 213)   # date-check band
CONF    = (20, 101, 90)     # CONFIRMED tag
REPC    = (122, 110, 96)    # REPORTED tag

REGION_COLORS = {
    "N. AMERICA": RED, "S. AMERICA": ORANGE, "EUROPE": NAVY,
    "MIDDLE EAST": TEAL, "AFRICA": OCHRE, "S. ASIA": GOLD,
    "E. ASIA": GREEN, "SE ASIA": PURPLE, "OCEANIA": CYANB,
    "SPACE/GLOBAL": SLATE,
}

# ------------------------------------------- vector stroke font (own work)
# Each glyph: strokes on a 5-wide x 7-tall grid (x 0..4, y 0..6, origin
# top-left). A stroke is "xy-xy-..." points. Same cell metrics as the old
# bitmap face (advance 6 units, height 7 units), so every layout call is
# unchanged — but diagonals and curves now draw as smooth lines instead
# of stepped blocks, which is what makes the lettering look like type.
# Every glyph below was hand-drawn for this page; no published font data.
V = {
    "A": ("06-20", "46-20", "13-33"),
    "B": ("00-06", "00-30-41-32-02", "02-32-43-35-16-06"),
    "C": ("40-30-10-01-02-05-06-16-36-46",),
    "D": ("00-06", "00-30-41-45-36-16-06"),
    "E": ("00-06", "00-40", "03-33", "06-46"),
    "F": ("00-06", "00-40", "03-33"),
    "G": ("40-30-10-01-02-05-06-16-36-46", "24-44-46"),
    "H": ("00-06", "40-46", "03-43"),
    "I": ("00-40", "20-26", "06-46"),
    "J": ("10-40", "30-36-16"),
    "K": ("00-06", "40-23", "23-46"),
    "L": ("00-06", "06-46"),
    "M": ("00-06", "00-22-40", "40-46"),
    "N": ("00-06", "00-46", "40-46"),
    "O": ("10-30-41-45-36-16-05-01-10",),
    "P": ("00-06", "00-30-41-32-02"),
    "Q": ("10-30-41-45-36-16-05-01-10", "34-46"),
    "R": ("00-06", "00-30-41-32-02", "23-46"),
    "S": ("41-31-11-02-03-13-33-43-44-35-16-06",),
    "T": ("00-40", "20-26"),
    "U": ("00-06-16-36-46-40",),
    "V": ("00-26-40",),
    "W": ("00-16-22-36-40",),
    "X": ("00-44", "40-04"),
    "Y": ("00-22-40", "22-26"),
    "Z": ("00-40", "40-06", "06-46"),
    "0": ("10-30-41-45-36-16-05-01-10", "04-40"),
    "1": ("12-22", "22-26", "06-46"),
    "2": ("01-10-30-41-42-24-06-46",),
    "3": ("01-31-42-33-22", "22-32-43-35-16-06"),
    "4": ("30-03", "03-43", "32-36"),
    "5": ("40-00-02-32-43-35-16-06",),
    "6": ("31-11-02-05-16-36-44-43-32-12",),
    "7": ("00-40", "40-26"),
    "8": ("11-31-41-32-22-12-01-11", "13-33-43-45-35-15-03-13"),
    "9": ("11-31-41-42-33-23-13-03", "43-46"),
    " ": (),
    ".": ("26-36",),
    ",": ("25-35", "25-16"),
    "-": ("03-43",),
    "+": ("21-25", "03-43"),
    "%": ("00-10-11-01-00", "33-43-44-34-33", "40-04"),
    "$": ("41-31-11-02-03-13-33-43-44-35-16-06", "20-26"),
    "/": ("04-40",),
    "(": ("31-12-15-36",),
    ")": ("13-32-35-16",),
    "!": ("22-25", "26-36"),
    "?": ("10-30-41-32-23", "26-36"),
    ";": ("21-31", "25-35", "25-16"),
    ":": ("21-31", "24-34"),
    "&": ("31-11-02-13-24-34-43-32-22-11", "13-44"),
    "=": ("02-42", "04-44"),
    "*": ("21-25", "01-45", "41-05"),
    "·": ("22-32",),
    "°": ("11-31-32-12-11",),
    "↑": ("02-20-42", "22-26"),
    "↓": ("04-26-44", "20-24"),
    "<": ("41-23-45",),
    "→": ("03-43", "32-43-34"),
    "'": ("22-11",),
}


def _strokes(glyph):
    out = []
    for s in glyph:
        pts = [(int(tok[0]), int(tok[1])) for tok in s.split("-")]
        out.append(pts)
    return out


V2 = {ch: _strokes(g) for ch, g in V.items()}

# ---------------------------------------------------------------- raster
buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def fill_rect(x0, y0, x1, y1, c):
    x0 = max(0, x0); y0 = max(0, y0)
    x1 = min(W, x1); y1 = min(H, y1)
    r, g, b = c
    for y in range(y0, y1):
        base = (y * W + x0) * 3
        for x in range(x0, x1):
            i = base + (x - x0) * 3
            buf[i], buf[i + 1], buf[i + 2] = r, g, b


def hline(x0, x1, y, c):
    for x in range(max(0, x0), min(W, x1)):
        px(x, y, c)


def vline(x, y0, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        px(x, y, c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0); dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def disc(cx, cy, r, c):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        for x in range(cx - dx, cx + dx + 1):
            px(x, cy + dy, c)


def ring(cx, cy, r, c):
    # circle outline via midpoint steps
    x = 0; y = r; d = 1 - r
    while x <= y:
        for sx, sy in ((x, y), (y, x), (-x, y), (-y, x),
                       (x, -y), (y, -x), (-x, -y), (-y, -x)):
            px(cx + sx, cy + sy, c)
        if d < 0:
            d += 2 * x + 3
        else:
            d += 2 * (x - y) + 5
            y -= 1
        x += 1


def fill_poly(pts, c):
    # scanline fill for a simple polygon (list of (x, y))
    ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / float(y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                px(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for dy in range(-ry, ry + 1):
        dx = int(rx * (1 - (dy * dy) / float(ry * ry)) ** 0.5)
        for x in range(cx - dx, cx + dx + 1):
            px(x, cy + dy, c)


# ------------------------------------------------------------------- text
def text_w(s, scale):
    # advance 6 units per character, same as the stroke face's cell
    return len(s) * 6 * scale - scale


def _pen_line(x0, y0, x1, y1, c, w):
    # Bresenham line; each step paints a w x w square (pen extends
    # right/down, so ink stays inside the glyph's 6x7 cell)
    dx = abs(x1 - x0); dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        fill_rect(x0, y0, x0 + w, y0 + w, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def draw_text(x, y, s, scale, c, bold=False):
    s = s.upper()
    cx = x
    w = scale + 1 if bold else scale
    for ch in s:
        g = V2.get(ch)
        if g:
            for pts in g:
                for i in range(len(pts) - 1):
                    (ax, ay), (bx, by) = pts[i], pts[i + 1]
                    _pen_line(cx + ax * scale, y + ay * scale,
                              cx + bx * scale, y + by * scale, c, w)
        cx += 6 * scale
    return cx


def text_center(y, s, scale, c, bold=False, x0=0, x1=W):
    w = text_w(s, scale)
    draw_text(x0 + (x1 - x0 - w) // 2, y, s, scale, c, bold)


def draw_super(x, y, s, c):
    # small superscript digits, raised above the baseline y
    return draw_text(x, y - 5, s, 1, c, bold=True)


def wrap(s, max_chars):
    words = s.split(" ")
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# -------------------------------------------------------------------- png
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", ihdr)
    data += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    data += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(data)
    return len(data)

# ------------------------------------------------------- world map (own work)
# Rough continent outlines in (lon, lat); equirectangular projection.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 76),
     (-75, 72), (-65, 60), (-55, 52), (-60, 47), (-70, 42), (-75, 35),
     (-80, 32), (-85, 30), (-90, 21), (-97, 16), (-105, 20), (-115, 28),
     (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    # Greenland
    [(-58, 64), (-45, 60), (-30, 68), (-20, 70), (-30, 76), (-55, 76)],
    # South America
    [(-80, 10), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45), (-70, -52),
     (-73, -50), (-73, -37), (-70, -20), (-77, -12), (-80, -5)],
    # Africa
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (28, -33), (20, -35),
     (15, -27), (12, -18), (9, -1), (9, 4), (-8, 5)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (30, 60), (28, 65), (32, 68),
     (40, 68), (55, 69), (70, 72), (85, 74), (100, 77), (115, 74), (130, 72),
     (150, 70), (170, 67), (178, 65), (170, 60), (162, 56), (158, 52),
     (142, 50), (140, 40), (135, 35), (130, 33), (122, 30), (115, 22),
     (108, 12), (105, 8), (100, 6), (98, 10), (92, 16), (88, 22), (80, 13),
     (77, 8), (72, 20), (66, 25), (60, 25), (57, 26), (52, 26), (50, 29),
     (48, 30), (44, 29), (40, 31), (36, 36), (30, 36), (26, 38), (23, 36),
     (19, 40), (15, 44), (12, 44), (8, 44), (3, 43), (-2, 37), (-6, 36)],
    # Australia
    [(114, -22), (114, -30), (115, -35), (120, -34), (129, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -27), (150, -22), (146, -19),
     (142, -11), (136, -12), (132, -12), (126, -14), (122, -17)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 41), (143, 42),
     (145, 44), (142, 44), (140, 40), (139, 37), (136, 35), (132, 33)],
    # Indonesia
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -9),
     (125, -8), (130, -3), (135, -4), (140, -8), (138, -7), (130, -2),
     (120, 0), (110, 2), (100, 5)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (46, -25), (44, -22),
     (43, -18)],
    # New Zealand
    [(167, -45), (170, -42), (174, -38), (177, -38), (175, -40), (172, -43),
     (168, -46)],
]


def in_poly(lon, lat, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > lat) != (yj > lat)) and \
                (lon < (xj - xi) * (lat - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    for poly in CONTINENTS:
        if in_poly(lon, lat, poly):
            return True
    return False


# ------------------------------------------------------- field pictograms
# Each icon is drawn with primitives inside a 14x14 box at (x, y).
def icon_war(x, y, c):
    # explosion star
    disc(x + 7, y + 7, 3, c)
    for (dx, dy) in ((0, -6), (5, -4), (6, 0), (5, 4), (0, 6), (-5, 4),
                     (-6, 0), (-5, -4)):
        line(x + 7, y + 7, x + 7 + dx, y + 7 + dy, c)


def icon_politics(x, y, c):
    # flag on a pole
    vline(x + 3, y + 1, y + 13, c)
    fill_rect(x + 4, y + 1, x + 12, y + 6, c)
    hline(x + 1, x + 6, y + 13, c)


def icon_diplomacy(x, y, c):
    # two linked rings
    ring(x + 5, y + 7, 4, c)
    ring(x + 9, y + 7, 4, c)


def icon_tech(x, y, c):
    # chip
    fill_rect(x + 3, y + 3, x + 11, y + 11, c)
    fill_rect(x + 5, y + 5, x + 9, y + 9, PAPER)
    for px_ in (4, 7, 10):
        hline(x + px_, x + px_ + 1, y + 1, c)
        hline(x + px_, x + px_ + 1, y + 12, c)
        vline(x + 1, y + px_, y + px_ + 1, c)
        vline(x + 12, y + px_, y + px_ + 1, c)


def icon_markets(x, y, c):
    # bar chart
    fill_rect(x + 1, y + 9, x + 4, y + 13, c)
    fill_rect(x + 6, y + 6, x + 9, y + 13, c)
    fill_rect(x + 11, y + 2, x + 14, y + 13, c)


def icon_crypto(x, y, c):
    # coin
    disc(x + 7, y + 7, 6, c)
    disc(x + 7, y + 7, 4, PAPER)
    vline(x + 7, y + 4, y + 11, c)
    fill_rect(x + 5, y + 5, x + 10, y + 6, c)
    fill_rect(x + 5, y + 8, x + 10, y + 9, c)


def icon_climate(x, y, c):
    # sun
    disc(x + 7, y + 7, 4, c)
    for (dx, dy) in ((0, -6), (4, -4), (6, 0), (4, 4), (0, 6), (-4, 4),
                     (-6, 0), (-4, -4)):
        line(x + 7, y + 7, x + 7 + dx, y + 7 + dy, c)


def icon_disaster(x, y, c):
    # warning triangle
    line(x + 7, y + 1, x + 13, y + 12, c)
    line(x + 13, y + 12, x + 1, y + 12, c)
    line(x + 1, y + 12, x + 7, y + 1, c)
    vline(x + 7, y + 5, y + 9, c)
    px(x + 7, y + 10, c)


def icon_space(x, y, c):
    # four-point star + orbit dot
    disc(x + 7, y + 7, 2, c)
    line(x + 7, y + 1, x + 7, y + 13, c)
    line(x + 1, y + 7, x + 13, y + 7, c)
    px(x + 12, y + 3, c)
    px(x + 11, y + 2, c)


def icon_health(x, y, c):
    # cross
    fill_rect(x + 5, y + 1, x + 9, y + 13, c)
    fill_rect(x + 1, y + 5, x + 13, y + 9, c)


def icon_law(x, y, c):
    # pillar
    fill_rect(x + 2, y + 1, x + 12, y + 3, c)
    fill_rect(x + 5, y + 3, x + 9, y + 11, c)
    fill_rect(x + 2, y + 11, x + 12, y + 13, c)


def icon_culture(x, y, c):
    # music note
    disc(x + 4, y + 10, 3, c)
    vline(x + 7, y + 2, y + 10, c)
    line(x + 7, y + 2, x + 12, y + 4, c)


def icon_sports(x, y, c):
    # ball
    disc(x + 7, y + 7, 6, c)
    ring(x + 7, y + 7, 6, PAPER)
    line(x + 1, y + 7, x + 13, y + 7, PAPER)
    line(x + 7, y + 1, x + 7, y + 13, PAPER)


ICONS = {
    "WAR": icon_war, "POLITICS": icon_politics, "DIPLOMACY": icon_diplomacy,
    "TECH/AI": icon_tech, "MARKETS": icon_markets, "CRYPTO": icon_crypto,
    "CLIMATE": icon_climate, "DISASTER": icon_disaster, "SPACE": icon_space,
    "HEALTH": icon_health, "LAW": icon_law, "CULTURE": icon_culture,
    "SPORTS": icon_sports,
}


def draw_icon(field, x, y, c):
    fn = ICONS.get(field)
    if fn:
        fn(x, y, c)

# ------------------------------------------------------------------- data
# Every number below is the ONE consistent figure from the research file
# (or, for the leaders-corroborated additions, the figure all top entries agree on).
# THURSDAY IN NUMBERS: (big number, caption, story number for the superscript)
NUMBERS = [
    ("4+", "KYIV MALL KILLED", "1"),
    ("181,000", "US JOBLESS CLAIMS", "4"),
    ("3,915", "NEPAL MISSING DEAD", "10"),
    ("550\u2192850", "INDIA SEAT CAP", "8"),
    ("+2.05\u00b0C", "NOVEMBER VS 1850-1900", "16"),
    ("22,500", "GAZA TENTS FLOODED", "3"),
]
# Markets, shrunk to the footer: Dec 3 closes (Ainance / live2finance).
MARKETS_LINE = ("MARKETS 3 DEC CLOSE: BTC $52,530 \u2193 11.94%  \u00b7  "
                "GOLD $3,770.70 \u2191 2.48%  \u00b7  BRENT $92.79 \u2193 2.66%")

# UTC day strip (hour, label, story number for the superscript).
UTC_EVENTS = [
    (2.0, "02:00 OVERNIGHT \u00b7 RIYADH DEBRIS", "13"),
    (6.0, "06:00 MORNING \u00b7 KYIV MALL HIT", "1"),
    (13.0, "13:00 BTC < $52,000", "2"),
    (15.0, "15:00 HUANG TESTIFIES", "5"),
    (20.23, "20:14 EUROPA FLYBY", "9"),
    (22.0, "EVE KYIV TOLL 6", "1"),
]

# Regions in legend order: (name, story count, pin lon/lat or None)
REGIONS = [
    ("N. AMERICA", 12, (-77, 39)),
    ("S. AMERICA", 2, (-67, 10)),
    ("EUROPE", 7, (30, 50)),
    ("MIDDLE EAST", 8, (57, 26)),
    ("AFRICA", 2, (24, 12)),
    ("S. ASIA", 3, (85, 28)),
    ("E. ASIA", 2, (116, 40)),
    ("SE ASIA", 3, (141, -4)),
    ("OCEANIA", 2, (-155, -12)),
    ("SPACE/GLOBAL", 7, None),
]

# Map pins: (story number, lon, lat) for the 11 drawn stories with a place.
# Stories 2 (Bitcoin) and 9 (Europa Clipper) are global / space: no pin.
# Three Washington stories (4, 5, 6) and India/Nepal (8, 10) are fanned out
# a few degrees so their pins do not merge on a 440 px map.
PINS = [
    (1, 30.5, 50.5), (3, 34.5, 31.5), (4, -77, 39), (5, -66, 44),
    (6, -86, 32), (7, 57, 26), (8, 77, 28.6), (10, 90, 36),
    (11, 149, -21), (12, -47.9, -15.8), (13, 46.7, 24.6),
]

# Fields in legend order with story counts.
FIELDS = [
    ("WAR", 10), ("POLITICS", 6), ("TECH/AI", 8), ("DIPLOMACY", 2),
    ("MARKETS", 3), ("CRYPTO", 1), ("CLIMATE", 3), ("DISASTER", 5),
    ("SPACE", 1), ("HEALTH", 1), ("LAW", 5), ("CULTURE", 1),
    ("SPORTS", 2),
]

# Heroes: (no, headline, field, region, tag, deck1, deck2, why, outlet,
#          badge, scene). Tag: C = CONFIRMED, R = REPORTED.
HEROES = [
    (1, "KYIV MALL STRIKE KILLS 4", "WAR", "EUROPE", "C",
     "MORNING RAID: 4 DEAD AT THE OBOLON MALL.",
     "FRIDAY IS A DAY OF MOURNING IN KYIV.",
     "WHY IT MATTERS: ZELENSKYY PRESSES FOR INTERCEPTORS; "
     "60 PATRIOTS AWAIT US APPROVAL.",
     "BBC \u00b7 REUTERS", "4 KILLED", "kyiv"),
    (2, "BITCOIN CRASHES TO 2-YEAR LOW", "CRYPTO", "SPACE/GLOBAL", "C",
     "-11.94% TO $52,530 AS NSA + 8 TECH GIANTS WARN",
     "AI THREATENS CURRENT ENCRYPTION.",
     "WHY IT MATTERS: THE LOCKS ON BANKING, MESSAGING AND "
     "CRYPTO WALLETS MAY NEED REPLACING.",
     "INVESTOPEDIA \u00b7 AINANCE", "-11.94%", "bitcoin"),
    (3, "STORM FLOODS 22,500 TENTS", "DISASTER", "MIDDLE EAST", "R",
     "WINTER STORM FLOODS 67 TENT CAMPS;",
     "A 5-YEAR-OLD BOY DROWNED.",
     "WHY IT MATTERS: HOSPITALS WARN FUEL IS RUNNING OUT, "
     "PUTTING PATIENTS' CARE AT RISK.",
     "AL JAZEERA \u00b7 UN", "22,500", "gaza"),
]

# Medium cards: (no, big number/badge, headline, field, region, tag,
#                 key number line, outlet)
MEDIUM = [
    (4, "181,000", "US JOBLESS CLAIMS FALL TO 181,000", "MARKETS",
     "N. AMERICA", "C", "LOWEST SINCE 1969", "LABOR DEPT \u00b7 AP"),
    (5, "AI CHIPS", "HUANG: NVIDIA CHIPS SMUGGLED TO CHINA", "TECH/AI",
     "N. AMERICA", "C", "RECORDS BACK TO 2023", "AP \u00b7 REUTERS"),
    (6, "8 FIRMS", "NSA + 8 TECH GIANTS: GO POST-QUANTUM", "TECH/AI",
     "N. AMERICA", "C", "AI CRACKS OLD MATHS", "BBC \u00b7 NSA"),
    (7, "SEA MINE", "TANKER HITS MINE LEAVING HORMUZ", "WAR",
     "MIDDLE EAST", "C", "1 TANKER ABLAZE", "REUTERS"),
    (8, "550\u2192850", "INDIA VOTES TO ENLARGE PARLIAMENT TO 850 SEATS",
     "LAW", "S. ASIA", "C", "RAJYA SABHA 177-65", "PTI \u00b7 THE HINDU"),
    (9, "3,228 KM", "EUROPA CLIPPER FLIES BY EARTH", "SPACE",
     "SPACE/GLOBAL", "C", "20:14 UTC \u00b7 FLYBY DONE", "NASA \u00b7 AP"),
    (10, "3,915", "NEPAL: 3,915 FLOOD-MISSING DECLARED DEAD", "DISASTER",
     "S. ASIA", "C", "TOLL 5,366 \u00b7 3,292 + 623", "BBC \u00b7 AP"),
    (11, "M5.3", "M5.3 QUAKE RATTLES AUSTRALIA'S COAST", "DISASTER",
     "OCEANIA", "C", "OFF MACKAY \u00b7 NO TSUNAMI", "GEOSCIENCE AUS"),
    (12, "EC 142", "BRAZIL ENACTS SECURITY AMENDMENT", "LAW",
     "S. AMERICA", "C", "GANGS + MILITIAS TARGETED", "AG. BRASIL \u00b7 UPI"),
    (13, "4 HURT", "HOUTHI DEBRIS HITS RIYADH TOWER", "WAR",
     "MIDDLE EAST", "C", "FIRST FOR CENTRAL RIYADH", "AL JAZEERA"),
]

# One-liner briefs: (headline, field, region, tag, key number line or "").
# Sport + culture sit at the end, as dessert. Number is the story number
# (14-48); the renderer prefixes it.
BRIEFS = [
    ("PAPUA RIOTS TOLL RISES TO 10", "DISASTER", "SE ASIA", "C", ""),
    ("EL NINO STRONGEST SINCE 1950S", "CLIMATE", "SPACE/GLOBAL", "C",
     "TO MAR 2027"),
    ("NOVEMBER +2.05\u00b0C: MONTHLY RECORD", "CLIMATE", "SPACE/GLOBAL", "C", ""),
    ("60 PATRIOTS STILL AWAIT US OK", "WAR", "EUROPE", "C", ""),
    ("EISENKOT BACK ON TRACK IN ISRAEL", "POLITICS", "MIDDLE EAST", "C",
     "DEADLINE SUNDAY"),
    ("GERMANY SUMMONS RUSSIAN ENVOY", "DIPLOMACY", "EUROPE", "C", ""),
    ("DENMARK-FRANCE NUCLEAR PACT", "DIPLOMACY", "EUROPE", "C", ""),
    ("NOBEL PEACE HEAD OUSTED", "POLITICS", "EUROPE", "C",
     "FIRST IN 125 YEARS"),
    ("SYRIA OK FOR US MILITARY AID", "POLITICS", "MIDDLE EAST", "C",
     "PUBLISHED DEC 2"),
    ("ABIY CLEARED TO BECOME PRESIDENT", "POLITICS", "AFRICA", "R", ""),
    ("GONZALEZ RETURNS FROM EXILE", "POLITICS", "S. AMERICA", "R", ""),
    ("GAZA HOSPITALS DAYS FROM EMPTY", "WAR", "MIDDLE EAST", "R", ""),
    ("500 TROOPS FOR GAZA IN 60 DAYS", "WAR", "MIDDLE EAST", "R", ""),
    ("DRONE HITS UN HOUSE IN DARFUR", "WAR", "AFRICA", "R", ""),
    ("CHINA UNVEILS STEALTH FIGHTER", "WAR", "E. ASIA", "R",
     "CREWED + UNCREWED"),
    ("RUSSIA HITS 2 ARMS SHIPS", "WAR", "EUROPE", "R", ""),
    ("SYRIA NAVY CHIEF KILLED IN SAUDI", "WAR", "MIDDLE EAST", "C",
     "4 OFFICERS"),
    ("NVIDIA LAWYER CONTRADICTED HUANG", "TECH/AI", "N. AMERICA", "C", ""),
    ("SALESFORCE AI BET CRACKS", "TECH/AI", "N. AMERICA", "R", ""),
    ("PERPLEXITY CATCHES AI HACKER", "TECH/AI", "N. AMERICA", "R", ""),
    ("RCMP RAIDS N. KOREA LAPTOP FARM", "TECH/AI", "N. AMERICA", "R", ""),
    ("CANADA EXPORT SYSTEM OFFLINE", "TECH/AI", "N. AMERICA", "R", ""),
    ("NVIDIA CHIPS TRAINED IRAN SATELLITE AI", "TECH/AI", "E. ASIA", "R", ""),
    ("US CUTS PAKISTANI BANK OFF DOLLARS", "POLITICS", "S. ASIA", "C", ""),
    ("INDONESIA TO CUT STATE FIRMS 1,000 TO 70", "MARKETS", "SE ASIA", "C", ""),
    ("RUPIAH 18,421 \u00b7 ANTAM GOLD 2,505,000", "MARKETS", "SE ASIA", "R", ""),
    ("NASA LAUNCHES BRIDGERNA AI MODEL", "HEALTH", "SPACE/GLOBAL", "R", ""),
    ("FARM OUTPUT +62%, 645M STILL HUNGRY", "CLIMATE", "SPACE/GLOBAL", "R", ""),
    ("CYCLONE XAVIER RE-FORMS", "DISASTER", "OCEANIA", "R", ""),
    ("SCOTUS SPLIT ON WEAPONS BANS", "LAW", "N. AMERICA", "C", ""),
    ("COURT ALLOWS HASAN EXECUTION", "LAW", "N. AMERICA", "R",
     "SET FOR SATURDAY"),
    ("2,500 BALLOTS FLIP OHIO RACE", "LAW", "N. AMERICA", "R", ""),
    ("BAD BUNNY TOPS WRAPPED 5TH TIME", "CULTURE", "SPACE/GLOBAL", "R", ""),
    ("NEWCASTLE 2-1 MAN UTD \u00b7 CHELSEA 2-1 PALACE", "SPORTS", "EUROPE",
     "R", ""),
    ("DONCIC 45-12-11 AS LAKERS WIN", "SPORTS", "N. AMERICA", "R", ""),
]

DATECHECK_L1 = ("EPSTEIN $35M DEAL - DEC 2  \u00b7  KALSHI SUIT - DEC 2  \u00b7  "
                "SENATE EPSTEIN-FILES VOTE - DEC 2  \u00b7  PORT SHUAIBA - 1 MAR 2026")
DATECHECK_L2 = ("PAPUA TOLL 10, NOT 37  \u00b7  KYIV MALL 4 DEAD (DAY TOTAL 6)  \u00b7  "
                "BTC CLOSE $52,530 ONLY  \u00b7  SPORTS OVERNIGHT  \u00b7  "
                "SYRIA AID ORDER PUBLISHED DEC 2")

SOURCES = ("SOURCES: REUTERS \u00b7 BBC \u00b7 AP \u00b7 INVESTOPEDIA \u00b7 NASA \u00b7 "
           "WMO \u00b7 COPERNICUS \u00b7 AINANCE \u00b7 ANTARA \u00b7 JAWAWA.ID")

# ------------------------------------------------------------------ layout
FIELD_COLORS = {
    "WAR": RED, "POLITICS": NAVY, "DIPLOMACY": TEAL, "TECH/AI": SLATE,
    "MARKETS": GOLD, "CRYPTO": ORANGE, "CLIMATE": GREEN, "DISASTER": OCHRE,
    "SPACE": SLATE, "HEALTH": TEAL, "LAW": NAVY, "CULTURE": PURPLE,
    "SPORTS": GREEN,
}


def draw_header():
    fill_rect(0, 0, W, 4, RED)
    draw_text(12, 7, "THE WORLD IN ONE IMAGE", 1, INK, bold=True)
    right = "48 STORIES \u00b7 10 REGIONS \u00b7 13 FIELDS"
    draw_text(W - 12 - text_w(right, 1), 7, right, 1, INKSOFT)
    text_center(16, "THURSDAY 3 DECEMBER 2026", 6, INK, bold=True)
    text_center(62, "KYIV MALL HIT \u00b7 INDIA VOTES 850 SEATS \u00b7 BITCOIN CRASHES \u00b7 GAZA TENTS FLOOD",
                1, RED, bold=True)
    text_center(74, "THE DAY IN ONE SENTENCE: A MALL BURNS IN KYIV, BITCOIN CRASHES, AND NOVEMBER TOPS 2\u00b0C.",
                1, INKSOFT)


def draw_numbers():
    fill_rect(0, 86, W, 134, NAVY)
    draw_text(14, 98, "THURSDAY", 1, CREAMTX, bold=True)
    draw_text(14, 110, "IN NUMBERS", 1, CREAMTX, bold=True)
    vline(122, 90, 130, NAVY2)
    cw = 150
    for i, (num, cap, story) in enumerate(NUMBERS):
        x0 = 124 + i * cw
        if i:
            vline(x0, 90, 130, NAVY2)
        nw = text_w(num, 3)
        end = draw_text(x0 + (cw - nw) // 2, 92, num, 3, CREAMTX, bold=True)
        draw_super(end + 2, 92, story, GOLD)
        text_center(118, cap, 1, CREAMTX, x0=x0, x1=x0 + cw)


def draw_map_band():
    # Map frame x 8..448 (440 wide) x y 584..748: near-square degrees
    # (440/360 lon vs 164/150 lat) so continents keep their shape.
    MX0, MX1, MY0, MY1 = 8, 448, 584, 748
    MW, MH = MX1 - MX0, MY1 - MY0
    # band headers
    draw_text(12, 568, "WHERE IT HAPPENED", 1, INK, bold=True)
    draw_text(464, 568, "10 REGIONS", 1, INK, bold=True)
    # map frame
    fill_rect(MX0, MY0, MX1, MY1, PAPER2)
    for x in range(MX0, MX1 + 1):
        px(x, MY0, HAIR); px(x, MY1 - 1, HAIR)
    for y in range(MY0, MY1):
        px(MX0, y, HAIR); px(MX1 - 1, y, HAIR)
    # dotted land
    for gy in range(MY0 + 3, MY1 - 2, 6):
        lat = 90 - (gy - MY0) / float(MH) * 150.0
        for gx in range(MX0 + 3, MX1 - 2, 6):
            lon = (gx - MX0) / float(MW) * 360.0 - 180.0
            if on_land(lon, lat):
                fill_rect(gx, gy, gx + 2, gy + 2, DOTC)
    # pins, numbered by story number (drawn stories with a place only)
    for no, lon, lat in PINS:
        cx = int(MX0 + (lon + 180) / 360.0 * MW)
        cy = int(MY0 + (90 - lat) / 150.0 * MH)
        ring(cx, cy, 7, PAPER)
        disc(cx, cy, 6, RED)
        lab = str(no)
        draw_text(cx - text_w(lab, 1) // 2, cy - 3, lab, 1, CREAMTX, bold=True)
    # region legend rows, two columns of five (plain colour dots, no numbers:
    # numbers on the map are story numbers, not region numbers)
    for col in (0, 1):
        lx = 464 if col == 0 else 744
        rx = 724 if col == 0 else 1016
        for i in range(5):
            idx = col * 5 + i
            name, count, ll = REGIONS[idx]
            c = REGION_COLORS[name]
            y = 584 + i * 32
            if ll is None:
                # star marker for Space/Global
                disc(lx + 8, y + 16, 2, c)
                line(lx + 8, y + 10, lx + 8, y + 22, c)
                line(lx + 2, y + 16, lx + 14, y + 16, c)
            else:
                disc(lx + 8, y + 16, 6, c)
            draw_text(lx + 22, y + 13, name, 1, INK, bold=True)
            cnt = "%d %s" % (count, "STORY" if count == 1 else "STORIES")
            draw_text(rx - text_w(cnt, 1), y + 13, cnt, 1, INKSOFT)
    draw_text(12, 752, "PINS = STORY NOS. \u00b7 2 + 9 ARE GLOBAL / SPACE", 1, INKSOFT)


def draw_utc():
    for x in range(60, 1005):
        px(x, 152, INK)
        px(x, 153, INK)
    for i, (h, label, story) in enumerate(UTC_EVENTS):
        x = int(60 + h / 24.0 * 944)
        vline(x, 146, 159, INK)
        w = text_w(label, 1)
        lx = max(8, min(W - 8 - w, x - w // 2))
        ly = 140 if i % 2 == 0 else 160
        end = draw_text(lx, ly, label, 1, INK)
        draw_super(end + 1, ly, story, RED)
    draw_text(12, 160, "THE DAY IN UTC", 1, INK, bold=True)


# ------------------------------------------------------- hero scenes (own work)
# Each scene draws inside (x0, y0, w, h); the badge is drawn by draw_heroes.
HERO_PLACE = {1: "KYIV \u00b7 UKRAINE", 2: "GLOBAL", 3: "GAZA"}


def scene_kyiv(x0, y0, w, h):
    fill_rect(x0, y0, x0 + w, y0 + h, (176, 208, 224))
    gy = y0 + h - 14
    # distant skyline
    for (bx, bw, bh) in ((0, 34, 22), (40, 26, 32), (72, 30, 18),
                         (108, 28, 26), (142, 30, 20), (176, 26, 30),
                         (208, 30, 18), (244, 28, 24), (278, 30, 22)):
        fill_rect(x0 + bx, gy - bh, x0 + bx + bw, gy, (120, 128, 138))
    fill_rect(x0, gy, x0 + w, y0 + h, (96, 92, 86))
    # shopping mall
    mx, my, mw, mh = x0 + 18, gy - 44, 150, 44
    fill_rect(mx, my, mx + mw, my + mh, (238, 236, 228))
    fill_rect(mx, my, mx + mw, my + 8, NAVY)
    draw_text(mx + 8, my + 1, "SHOPPING MALL", 1, CREAMTX, bold=True)
    for wx in range(mx + 8, mx + mw - 10, 16):
        fill_rect(wx, my + 14, wx + 10, my + 24, (140, 170, 200))
        fill_rect(wx, my + 28, wx + 10, my + 38, (140, 170, 200))
    # incoming missile, dashed, top-right to the mall roof
    x1, y1 = x0 + w - 14, y0 + 6
    x2, y2 = mx + 120, my + 2
    steps = 14
    for i in range(steps):
        if i % 2 == 0:
            t0 = i / float(steps); t1 = (i + 1) / float(steps)
            line(int(x1 + (x2 - x1) * t0), int(y1 + (y2 - y1) * t0),
                 int(x1 + (x2 - x1) * t1), int(y1 + (y2 - y1) * t1), INK)
    # explosion at impact + smoke
    disc(x2, y2, 12, ORANGE)
    disc(x2, y2, 8, RED)
    disc(x2, y2, 4, GOLD)
    for (dx, dy) in ((0, -16), (11, -11), (16, 0), (11, 11),
                     (0, 16), (-11, 11), (-16, 0), (-11, -11)):
        line(x2, y2, x2 + dx, y2 + dy, ORANGE)
    disc(x0 + 150, y0 + 18, 7, (110, 110, 112))
    disc(x0 + 164, y0 + 12, 5, (140, 140, 142))
    disc(x0 + 138, y0 + 16, 5, (130, 130, 132))


def scene_bitcoin(x0, y0, w, h):
    fill_rect(x0, y0, x0 + w, y0 + h, NAVY)
    # padlock, top-left
    px0, py0 = x0 + 16, y0 + 10
    ring(px0 + 16, py0 + 12, 11, GOLD)
    fill_rect(px0 + 5, py0 + 12, px0 + 27, py0 + 26, NAVY)
    fill_rect(px0, py0 + 12, px0 + 32, py0 + 38, GOLD)
    disc(px0 + 16, py0 + 20, 3, NAVY)
    vline(px0 + 16, py0 + 20, py0 + 30, NAVY)
    # falling bars + red trend line
    bars = [58, 50, 54, 42, 46, 34, 38, 26, 28, 16]
    for i, v in enumerate(bars):
        bx = x0 + 64 + i * 25
        col = (150, 170, 200) if i % 2 == 0 else DNC
        fill_rect(bx, y0 + h - 10 - v, bx + 20, y0 + h - 10, col)
    line(x0 + 70, y0 + 14, x0 + w - 14, y0 + h - 22, DNC)


def scene_gaza(x0, y0, w, h):
    fill_rect(x0, y0, x0 + w, y0 + h, (150, 168, 182))
    # rain streaks
    for i in range(24):
        rx = x0 + 8 + (i * 37) % (w - 16)
        ry = y0 + 4 + (i * 23) % (h - 40)
        line(rx, ry, rx - 4, ry + 10, (230, 236, 240))
    gy = y0 + h - 16
    fill_rect(x0, gy, x0 + w, y0 + h, (120, 104, 78))
    ellipse(x0 + w // 2, y0 + h - 8, 60, 5, (170, 190, 205))
    # tents
    for (tx, tw, th) in ((x0 + 16, 46, 44), (x0 + 110, 52, 50),
                         (x0 + 210, 44, 40)):
        fill_poly([(tx, gy), (tx + tw // 2, gy - th), (tx + tw, gy)],
                  (214, 200, 160))
        line(tx, gy, tx + tw // 2, gy - th, (90, 80, 60))
        line(tx + tw // 2, gy - th, tx + tw, gy, (90, 80, 60))
        fill_poly([(tx + tw // 2 - 5, gy), (tx + tw // 2, gy - 12),
                   (tx + tw // 2 + 5, gy)], (90, 80, 60))


SCENES = {"kyiv": scene_kyiv, "bitcoin": scene_bitcoin, "gaza": scene_gaza}


def draw_heroes():
    for i, (no, headline, field, region, tag, d1, d2, why, outlet, badge, scene) in enumerate(HEROES):
        x0 = 8 + i * 340
        x1 = x0 + 328
        # drawn scene, 86 tall
        SCENES[scene](x0, 170, 328, 86)
        # badge, top-right of the scene
        bw = text_w(badge, 2) + 12
        fill_rect(x1 - bw, 174, x1, 194, RED)
        draw_text(x1 - bw + 6, 179, badge, 2, CREAMTX, bold=True)
        # meta line: number chip + place + field, tag right-aligned
        fill_rect(x0 + 6, 262, x0 + 20, 276, RED)
        lab = str(no)
        draw_text(x0 + 6 + (14 - text_w(lab, 1)) // 2, 265, lab, 1, CREAMTX, bold=True)
        meta = "%s \u00b7 %s" % (HERO_PLACE[no], field)
        draw_text(x0 + 26, 265, meta, 1, FIELD_COLORS[field], bold=True)
        tagword = "CONFIRMED" if tag == "C" else "REPORTED"
        tagc = CONF if tag == "C" else REPC
        draw_text(x1 - text_w(tagword, 1), 265, tagword, 1, tagc)
        # headline, up to 2 lines at scale 2
        lines = wrap(headline, 26)[:2]
        for li, ln in enumerate(lines):
            draw_text(x0 + 6, 278 + li * 14, ln, 2, INK, bold=True)
        # deck, 2 lines
        draw_text(x0 + 6, 308, d1, 1, INK)
        draw_text(x0 + 6, 317, d2, 1, INK)
        # why it matters, 2 lines, red prefix on the first
        why_lines = wrap(why, 52)
        for li, ln in enumerate(why_lines[:2]):
            if li == 0:
                end = draw_text(x0 + 6, 330, "WHY IT MATTERS:", 1, RED, bold=True)
                rest = ln[len("WHY IT MATTERS:"):].strip()
                draw_text(end + 6, 330, rest, 1, INK)
            else:
                draw_text(x0 + 6, 339, ln, 1, INK)
        # outlet
        draw_text(x0 + 6, 352, outlet, 1, INKSOFT)
    hline(0, W, 368, HAIR)


# ---------------------------------------------- medium mini-scenes (own work)
# Each scene draws inside (sx, sy, w, h) = a 194x36 panel; bold shapes only,
# key action kept left/centre so the big-number badge (top-right) never
# covers it. R2-style: the scene carries the story, the badge the number.
def scene_jobless(sx, sy, w, h):
    fill_rect(sx, sy, sx + w, sy + h, PAPER2)
    base = sy + h - 6
    for i, bh in enumerate((28, 24, 20, 16, 12)):
        bx = sx + 14 + i * 22
        fill_rect(bx, base - bh, bx + 16, base,
                  NAVY if i % 2 == 0 else (90, 110, 140))
    line(sx + 10, sy + 6, sx + 120, sy + 30, RED)
    fill_poly([(sx + 120, sy + 30), (sx + 112, sy + 28),
               (sx + 118, sy + 36)], RED)


def scene_chips(sx, sy, w, h):
    fill_rect(sx, sy, sx + w, sy + h, NAVY2)
    cx, cy = sx + 34, sy + 18
    fill_rect(cx - 14, cy - 11, cx + 14, cy + 11, GOLD)
    fill_rect(cx - 6, cy - 4, cx + 6, cy + 4, NAVY2)
    for px_ in (-10, 0, 10):
        hline(cx + px_ - 2, cx + px_ + 2, cy - 14, GOLD)
        hline(cx + px_ - 2, cx + px_ + 2, cy + 13, GOLD)
        vline(cx - 17, cy + px_ - 2, cy + px_ + 2, GOLD)
        vline(cx + 16, cy + px_ - 2, cy + px_ + 2, GOLD)
    for ty in (sy + 8, sy + 18, sy + 28):
        hline(cx + 20, sx + w - 14, ty, (120, 150, 180))
        disc(sx + w - 12, ty, 2, (120, 150, 180))


def scene_firms(sx, sy, w, h):
    fill_rect(sx, sy, sx + w, sy + h, SLATE)
    px0, py0 = sx + 16, sy + 4
    ring(px0 + 12, py0 + 8, 8, GOLD)
    fill_rect(px0 + 4, py0 + 8, px0 + 20, py0 + 14, SLATE)
    fill_rect(px0, py0 + 8, px0 + 24, py0 + 26, GOLD)
    disc(px0 + 12, py0 + 15, 2, SLATE)
    vline(px0 + 12, py0 + 15, py0 + 22, SLATE)
    fill_poly([(sx + 96, sy + 6), (sx + 124, sy + 6), (sx + 124, sy + 20),
               (sx + 110, sy + 32), (sx + 96, sy + 20)], PAPER2)
    line(sx + 102, sy + 18, sx + 107, sy + 24, GREEN)
    line(sx + 107, sy + 24, sx + 118, sy + 12, GREEN)


def scene_tanker(sx, sy, w, h):
    fill_rect(sx, sy, sx + w, sy + h, (176, 208, 224))
    fill_rect(sx, sy + 22, sx + w, sy + h, (40, 90, 130))
    fill_poly([(sx + 30, sy + 22), (sx + 110, sy + 22), (sx + 100, sy + 32),
               (sx + 40, sy + 32)], (60, 60, 66))
    fill_rect(sx + 58, sy + 12, sx + 82, sy + 22, (200, 60, 40))
    disc(sx + 150, sy + 16, 7, INK)
    for (dx, dy) in ((0, -10), (7, -7), (10, 0), (7, 7), (0, 10),
                     (-7, 7), (-10, 0), (-7, -7)):
        line(sx + 150, sy + 16, sx + 150 + dx, sy + 16 + dy, INK)
    disc(sx + 70, sy + 10, 5, ORANGE)
    disc(sx + 70, sy + 10, 3, RED)


def scene_india(sx, sy, w, h):
    fill_rect(sx, sy, sx + w, sy + h, (245, 222, 178))
    cx, cy = sx + 70, sy + 34
    for (dx, dy) in ((-26, 0), (-24, -8), (-19, -15), (-13, -20),
                     (-7, -24), (0, -26), (7, -24), (13, -20), (19, -15),
                     (24, -8), (26, 0)):
        disc(cx + dx, cy + dy, 3, NAVY)
    for (dx, dy) in ((-18, 0), (-16, -6), (-12, -11), (-6, -15),
                     (0, -18), (6, -15), (12, -11), (16, -6), (18, 0)):
        disc(cx + dx, cy + dy, 3, GOLD)
    fill_rect(cx - 8, cy - 2, cx + 8, cy + 2, RED)


def scene_clipper(sx, sy, w, h):
    fill_rect(sx, sy, sx + w, sy + h, NAVY2)
    for (dx, dy) in ((10, 6), (40, 10), (90, 5), (130, 12), (170, 7),
                     (30, 26), (150, 28)):
        disc(sx + dx, sy + dy, 1, CREAMTX)
    disc(sx + 152, sy + 18, 13, TEAL)
    disc(sx + 152, sy + 18, 10, (60, 140, 130))
    disc(sx + 148, sy + 14, 3, CREAMTX)
    fill_rect(sx + 30, sy + 12, sx + 54, sy + 22, CREAMTX)
    fill_rect(sx + 14, sy + 14, sx + 30, sy + 20, GOLD)
    fill_rect(sx + 54, sy + 14, sx + 70, sy + 20, GOLD)
    line(sx + 42, sy + 12, sx + 42, sy + 8, CREAMTX)


def scene_nepal(sx, sy, w, h):
    fill_rect(sx, sy, sx + w, sy + h, (170, 190, 205))
    for i in range(10):
        rx = sx + 8 + (i * 29) % (w - 16)
        ry = sy + 2 + (i * 17) % 14
        line(rx, ry, rx - 3, ry + 7, (235, 240, 244))
    fill_poly([(sx + 8, sy + 36), (sx + 50, sy + 8), (sx + 92, sy + 36)],
              (90, 96, 110))
    fill_poly([(sx + 70, sy + 36), (sx + 120, sy + 14), (sx + 170, sy + 36)],
              (120, 126, 140))
    fill_poly([(sx + 42, sy + 16), (sx + 50, sy + 8), (sx + 58, sy + 16)],
              PAPER)


def scene_quake(sx, sy, w, h):
    fill_rect(sx, sy, sx + w, sy + h, PAPER2)
    fill_rect(sx, sy + 26, sx + w, sy + h, (190, 170, 130))
    line(sx + 20, sy + 26, sx + 40, sy + 31, INK)
    line(sx + 40, sy + 31, sx + 60, sy + 28, INK)
    line(sx + 60, sy + 28, sx + 80, sy + 33, INK)
    pts = [(sx + 8, sy + 14), (sx + 26, sy + 14), (sx + 34, sy + 4),
           (sx + 42, sy + 24), (sx + 50, sy + 14), (sx + 70, sy + 14),
           (sx + 78, sy + 6), (sx + 86, sy + 22), (sx + 94, sy + 14),
           (sx + 120, sy + 14), (sx + 128, sy + 4), (sx + 136, sy + 24),
           (sx + 144, sy + 14), (sx + 186, sy + 14)]
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], RED)


def scene_brazil(sx, sy, w, h):
    fill_rect(sx, sy, sx + w, sy + h, (0, 130, 60))
    fill_poly([(sx + w // 2, sy + 4), (sx + w - 8, sy + 18),
               (sx + w // 2, sy + 32), (sx + 8, sy + 18)], (245, 210, 40))
    disc(sx + w // 2, sy + 18, 8, (20, 60, 160))


def scene_riyadh(sx, sy, w, h):
    fill_rect(sx, sy, sx + w, sy + h, (220, 190, 160))
    fill_rect(sx + 30, sy + 6, sx + 58, sy + 36, (70, 70, 82))
    for wy in range(sy + 10, sy + 34, 6):
        for wx in (sx + 34, sx + 44, sx + 52):
            fill_rect(wx, wy, wx + 4, wy + 3, (250, 220, 120))
    disc(sx + 44, sy + 4, 5, ORANGE)
    disc(sx + 44, sy + 4, 3, RED)
    for (dx, dy) in ((90, 8), (110, 16), (130, 10), (150, 22), (170, 14)):
        disc(sx + dx, sy + dy, 2, INK)


MEDIUM_SCENES = {
    4: scene_jobless, 5: scene_chips, 6: scene_firms, 7: scene_tanker,
    8: scene_india, 9: scene_clipper, 10: scene_nepal, 11: scene_quake,
    12: scene_brazil, 13: scene_riyadh,
}


def draw_medium():
    for idx, (no, big, headline, field, region, tag, num, outlet) in enumerate(MEDIUM):
        col, row = idx % 5, idx // 5
        x0 = col * 206
        y0 = 372 + row * 96
        fc = FIELD_COLORS[field]
        # mini-scene panel, 194 x 36, with the big number as a badge
        sx, sy = x0 + 6, y0 + 4
        MEDIUM_SCENES[no](sx, sy, 194, 36)
        bw = text_w(big, 2) + 12
        fill_rect(x0 + 200 - bw, sy + 4, x0 + 200, sy + 22, fc)
        draw_text(x0 + 200 - bw + 6, sy + 8, big, 2, CREAMTX, bold=True)
        # field + tag
        draw_text(x0 + 6, y0 + 46, field, 1, fc, bold=True)
        tagword = "CONFIRMED" if tag == "C" else "REPORTED"
        tagc = CONF if tag == "C" else REPC
        draw_text(x0 + 200 - text_w(tagword, 1) - 6, y0 + 46, tagword, 1, tagc)
        lines = wrap(headline, 31)[:2]
        for li, ln in enumerate(lines):
            draw_text(x0 + 6, y0 + 56 + li * 9, ln, 1, INK)
        draw_text(x0 + 6, y0 + 76, num, 1, RED, bold=True)
        draw_text(x0 + 6, y0 + 85, outlet, 1, INKSOFT)
    for gx in (203, 409, 615, 821):
        vline(gx, 372, 564, HAIR)
    hline(0, W, 465, HAIR)


def draw_fields_line():
    parts = ["%s %d" % (name, count) for name, count in FIELDS]
    line = "FIELDS: " + " \u00b7 ".join(parts)
    draw_text(12, 766, line, 1, INKSOFT)


def draw_briefs():
    draw_text(12, 780, "ALSO ON THURSDAY 3 DECEMBER \u00b7 35 MORE STORIES", 1, INK, bold=True)
    for i, (headline, field, region, tag, num) in enumerate(BRIEFS):
        no = 14 + i
        col, row = i // 12, i % 12
        x0 = 12 + col * 336
        y = 794 + row * 12
        draw_text(x0, y, str(no), 1, RED, bold=True)
        hx = x0 + text_w(str(no) + " ", 1)
        end = draw_text(hx, y, headline, 1, INK)
        if num:
            total = len(str(no)) + 1 + len(headline) + 3 + len(num)
            if total <= 54:
                draw_text(end + 6, y, "\u00b7 " + num, 1, RED, bold=True)


def draw_datecheck():
    fill_rect(0, 938, W, 978, DCBG)
    draw_text(12, 944, "DATE CHECK  -  WHAT IS NOT 3 DECEMBER", 1, RED, bold=True)
    draw_text(12, 956, DATECHECK_L1, 1, INK)
    draw_text(12, 968, DATECHECK_L2, 1, INK)


def draw_footer():
    hline(12, 1012, 982, INK)
    draw_text(12, 986, MARKETS_LINE, 1, INKSOFT)
    draw_text(12, 998, SOURCES, 1, INKSOFT)
    draw_text(12, 1010,
              "48 STORIES \u00b7 10 REGIONS \u00b7 13 FIELDS \u00b7 "
              "26 CONFIRMED \u00b7 22 REPORTED \u00b7 "
              "ALL NUMBERS AS REPORTED 3 DEC 2026", 1, INK, bold=True)
    right = "EVERY SCENE DRAWN IN PURE PYTHON \u00b7 NO PHOTOS \u00b7 STDLIB ONLY"
    draw_text(W - 12 - text_w(right, 1), 1010, right, 1, INKSOFT)


def _check_charset():
    # every character the page can print must have a stroke glyph;
    # fail loudly here instead of silently dropping letters in the image
    seen = set()

    def add(s):
        seen.update(s.upper())

    for num, cap, _st in NUMBERS:
        add(num); add(cap)
    add(MARKETS_LINE)
    for _h, label, _st in UTC_EVENTS:
        add(label)
    for name, _c, _ll in REGIONS:
        add(name)
    for name, _c in FIELDS:
        add(name)
    for v in HERO_PLACE.values():
        add(v)
    for row in HEROES + MEDIUM + BRIEFS:
        for v in row:
            if isinstance(v, str):
                add(v)
    add(DATECHECK_L1); add(DATECHECK_L2); add(SOURCES)
    for s in ("THE WORLD IN ONE IMAGE",
              "48 STORIES \u00b7 10 REGIONS \u00b7 13 FIELDS",
              "THURSDAY 3 DECEMBER 2026",
              "KYIV MALL HIT \u00b7 INDIA VOTES 850 SEATS \u00b7 BITCOIN CRASHES \u00b7 GAZA TENTS FLOOD",
              "THE DAY IN ONE SENTENCE: A MALL BURNS IN KYIV, BITCOIN CRASHES, AND NOVEMBER TOPS 2\u00b0C.",
              "THURSDAY", "IN NUMBERS", "THE DAY IN UTC", "WHERE IT HAPPENED",
              "10 REGIONS", "PINS = STORY NOS. \u00b7 2 + 9 ARE GLOBAL / SPACE",
              "ALSO ON THURSDAY 3 DECEMBER \u00b7 35 MORE STORIES",
              "DATE CHECK  -  WHAT IS NOT 3 DECEMBER",
              "48 STORIES \u00b7 10 REGIONS \u00b7 13 FIELDS \u00b7 26 CONFIRMED \u00b7 22 REPORTED \u00b7 ALL NUMBERS AS REPORTED 3 DEC 2026",
              "EVERY SCENE DRAWN IN PURE PYTHON \u00b7 NO PHOTOS \u00b7 STDLIB ONLY",
              "CONFIRMED", "REPORTED", "WHY IT MATTERS:", "FIELDS: ",
              "STORY", "STORIES"):
        add(s)
    missing = sorted(ch for ch in seen if ch not in V)
    assert not missing, "missing glyphs: %r" % (missing,)


def main():
    _check_charset()
    fill_rect(0, 0, W, H, PAPER)
    draw_header()
    draw_numbers()
    draw_utc()
    draw_heroes()
    draw_medium()
    draw_map_band()
    draw_fields_line()
    draw_briefs()
    draw_datecheck()
    draw_footer()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    size = write_png(path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))


if __name__ == "__main__":
    main()
