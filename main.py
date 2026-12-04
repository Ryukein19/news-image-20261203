#!/usr/bin/env python3
"""News-image 20261203: Thursday 3 December 2026, the world in one image.

Pure standard library. Draws a 1024x1024 front page (48 stories, 10 regions,
13 fields, dotted world map, full-day UTC strip, DATE CHECK) and writes
/output/entry.png. Deterministic: no clock, no randomness, no network.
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

# ------------------------------------------------- 5x7 bitmap font (own work)
# Each glyph: 7 rows, each row a 5-bit value (bit 4 = leftmost pixel).
# Uppercase + digits + punctuation only; all page text is uppercased.
F = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    "+": (0, 0x04, 0x04, 0x0E, 0x04, 0x04, 0),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04),
    ";": (0, 0x0C, 0, 0, 0x0C, 0x04, 0x08),
    ":": (0, 0x0C, 0, 0, 0x0C, 0, 0),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "=": (0, 0, 0x0E, 0, 0x0E, 0, 0),
    "*": (0, 0x15, 0x0E, 0x15, 0, 0, 0),
    "\u00b7": (0, 0, 0x0E, 0x0E, 0x0E, 0, 0),   # middle dot
    "\u00b0": (0x0C, 0x12, 0x12, 0x0C, 0, 0, 0),  # degree
    "\u2191": (0x04, 0x0E, 0x15, 0x04, 0x04, 0x04, 0x04),  # up arrow
    "\u2193": (0x04, 0x04, 0x04, 0x04, 0x15, 0x0E, 0x04),  # down arrow
    "<": (0, 0x02, 0x04, 0x08, 0x04, 0x02, 0),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
}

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


# ------------------------------------------------------------------- text
def text_w(s, scale):
    return sum((6 if ch != " " else 6) for ch in s) * scale - scale


def draw_text(x, y, s, scale, c, bold=False):
    s = s.upper()
    cx = x
    for ch in s:
        g = F.get(ch)
        if g is None:
            cx += 6 * scale
            continue
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    fill_rect(cx + col * scale, y + row * scale,
                              cx + (col + 1) * scale, y + (row + 1) * scale, c)
                    if bold:
                        fill_rect(cx + col * scale + 1, y + row * scale,
                                  cx + (col + 1) * scale + 1,
                                  y + (row + 1) * scale, c)
        cx += 6 * scale
    return cx


def text_center(y, s, scale, c, bold=False, x0=0, x1=W):
    w = text_w(s, scale)
    draw_text(x0 + (x1 - x0 - w) // 2, y, s, scale, c, bold)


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
# Every number below is the ONE consistent figure from the research file.
# Stat strip: Dec 3 closes (Ainance / investingLive / live2finance).
STATS = [
    ("BITCOIN", "$52,530", "\u2193 11.94%", DNC),
    ("S&P 500", "7,405.79", "\u2191 0.06%", UPC),
    ("NASDAQ", "24,774.93", "\u2191 0.35%", UPC),
    ("DOW", "51,156", "\u2193 0.20%", DNC),
    ("GOLD", "$3,770.70", "\u2191 2.48%", UPC),
    ("WTI", "$84.22", "\u2193 3.18%", DNC),
    ("BRENT", "$92.79", "\u2193 2.66%", DNC),
    ("US 10-YR", "5.084%", "", CREAMTX),
]

# UTC day strip (hour, label). Evening item is the wider Kyiv day total.
UTC_EVENTS = [
    (3.3, "03:18  PAPUA TOLL 10"),
    (5.55, "05:33  NBA ROUNDUP"),
    (13.0, "13:00  BTC < $52,000"),
    (15.0, "15:00  HUANG TESTIFIES"),
    (20.23, "20:14  EUROPA FLYBY"),
    (22.0, "EVE  KYIV TOLL 6"),
]

# Regions in legend order: (name, story count, pin lon/lat or None)
REGIONS = [
    ("N. AMERICA", 13, (-77, 39)),
    ("S. AMERICA", 1, (-67, 10)),
    ("EUROPE", 7, (30, 50)),
    ("MIDDLE EAST", 7, (57, 26)),
    ("AFRICA", 2, (24, 12)),
    ("S. ASIA", 3, (85, 28)),
    ("E. ASIA", 2, (116, 40)),
    ("SE ASIA", 4, (141, -4)),
    ("OCEANIA", 1, (-155, -12)),
    ("SPACE/GLOBAL", 8, None),
]

# Fields in legend order with story counts.
FIELDS = [
    ("WAR", 10), ("POLITICS", 8), ("TECH/AI", 8), ("DIPLOMACY", 2),
    ("MARKETS", 2), ("CRYPTO", 1), ("CLIMATE", 3), ("DISASTER", 3),
    ("SPACE", 2), ("HEALTH", 2), ("LAW", 4), ("CULTURE", 1),
    ("SPORTS", 2),
]

# Stories: (headline, field, region, tag, key number line)
# Order: top 12 first (numbered cards 1-12), then the rest by field.
# tag: C = CONFIRMED (2+ outlets or official), R = REPORTED (one outlet).
STORIES = [
    ("TANKER HITS MINE LEAVING HORMUZ", "WAR", "MIDDLE EAST", "C", "1 TANKER"),
    ("BITCOIN CRASHES TO 2-YEAR LOW", "CRYPTO", "SPACE/GLOBAL", "C", "$52,530  -11.94%"),
    ("KYIV MALL STRIKE KILLS 4", "WAR", "EUROPE", "C", "4 DEAD"),
    ("NEPAL: 4,000 FLOOD-MISSING DEAD", "DISASTER", "S. ASIA", "C", "TOLL 5,366"),
    ("HUANG: NVIDIA CHIPS SMUGGLED TO CHINA", "TECH/AI", "N. AMERICA", "C", "RECORDS BACK TO 2023"),
    ("NSA + 8 TECH GIANTS: GO POST-QUANTUM", "TECH/AI", "N. AMERICA", "C", "8 FIRMS"),
    ("PAPUA RIOTS TOLL RISES TO 10", "DISASTER", "SE ASIA", "C", "10 DEAD"),
    ("EISENKOT BACK ON TRACK IN ISRAEL", "POLITICS", "MIDDLE EAST", "C", "DEADLINE SUNDAY"),
    ("EUROPA CLIPPER FLIES BY EARTH", "SPACE", "SPACE/GLOBAL", "C", "20:14 UTC  3,228 KM"),
    ("INDONESIA TO CUT STATE FIRMS TO 70", "MARKETS", "SE ASIA", "C", "1,000 TO 70"),
    ("EL NINO STRONGEST SINCE 1950S", "CLIMATE", "SPACE/GLOBAL", "C", "TO MAR 2027"),
    ("60 PATRIOTS STILL AWAIT US OK", "WAR", "EUROPE", "C", "60 INTERCEPTORS"),
    ("HOUTHI DEBRIS HITS RIYADH TOWER", "WAR", "MIDDLE EAST", "C", "4 INJURED"),
    ("SYRIA NAVY CHIEF KILLED IN SAUDI", "WAR", "MIDDLE EAST", "C", "4 OFFICERS"),
    ("GAZA HOSPITALS DAYS FROM EMPTY", "WAR", "MIDDLE EAST", "R", "FUEL DAYS LEFT"),
    ("500 TROOPS FOR GAZA IN 60 DAYS", "WAR", "MIDDLE EAST", "R", "500 TROOPS"),
    ("DRONE HITS UN HOUSE IN DARFUR", "WAR", "AFRICA", "R", "NYALA"),
    ("CHINA UNVEILS STEALTH FIGHTER", "WAR", "E. ASIA", "R", "CREWED + UNCREWED"),
    ("RUSSIA HITS 2 ARMS SHIPS", "WAR", "EUROPE", "R", "2 VESSELS"),
    ("GERMANY SUMMONS RUSSIAN ENVOY", "DIPLOMACY", "EUROPE", "C", "EMBASSY DAMAGED"),
    ("DENMARK-FRANCE NUCLEAR PACT", "DIPLOMACY", "EUROPE", "C", "PARIS SIGNING"),
    ("NOBEL PEACE HEAD OUSTED", "POLITICS", "EUROPE", "C", "FIRST IN 125 YEARS"),
    ("SYRIA OK FOR US MILITARY AID", "POLITICS", "MIDDLE EAST", "C", "PUBLISHED DEC 2"),
    ("SENATE VOTES TO RELEASE EPSTEIN FILES", "POLITICS", "N. AMERICA", "R", "MORE FILES"),
    ("ABIY CLEARED TO BECOME PRESIDENT", "POLITICS", "AFRICA", "R", "ETHIOPIA"),
    ("GONZALEZ RETURNS FROM EXILE", "POLITICS", "S. AMERICA", "R", "VENEZUELA"),
    ("NVIDIA LAWYER CONTRADICTED HUANG", "TECH/AI", "N. AMERICA", "C", "CLOSED SESSION"),
    ("SALESFORCE AI BET CRACKS", "TECH/AI", "N. AMERICA", "R", "SHARES FALL"),
    ("PERPLEXITY CATCHES AI HACKER", "TECH/AI", "N. AMERICA", "R", "TOKENS TARGETED"),
    ("RCMP RAIDS N. KOREA LAPTOP FARM", "TECH/AI", "N. AMERICA", "R", "BC HOME"),
    ("CANADA EXPORT SYSTEM OFFLINE", "TECH/AI", "N. AMERICA", "R", "AI CYBERATTACK"),
    ("NVIDIA CHIPS TRAINED IRAN SATELLITE AI", "TECH/AI", "E. ASIA", "R", "SOLD TO IRGC"),
    ("US CUTS PAKISTANI BANK OFF DOLLARS", "POLITICS", "S. ASIA", "C", "UAE BRANCHES"),
    ("RUPIAH 18,421  ANTAM GOLD 2,505,000", "MARKETS", "SE ASIA", "R", "+0.02%  +RP10,000"),
    ("NOVEMBER +2.05\u00b0C: MONTHLY RECORD", "CLIMATE", "SPACE/GLOBAL", "C", "+2.05\u00b0C"),
    ("NASA LAUNCHES BRIDGERNA AI MODEL", "HEALTH", "SPACE/GLOBAL", "R", "OPEN SOURCE"),
    ("FARM OUTPUT +62%, 645M STILL HUNGRY", "CLIMATE", "SPACE/GLOBAL", "R", "645M HUNGRY"),
    ("CYCLONE XAVIER RE-FORMS", "DISASTER", "OCEANIA", "R", "PACIFIC"),
    ("SCOTUS SPLIT ON WEAPONS BANS", "LAW", "N. AMERICA", "C", "DIVIDED"),
    ("COURT ALLOWS HASAN EXECUTION", "LAW", "N. AMERICA", "R", "SET FOR SATURDAY"),
    ("2,500 BALLOTS FLIP OHIO RACE", "LAW", "N. AMERICA", "R", "2,500 BALLOTS"),
    ("INDIA PASSES MAP BILLS 177-65", "LAW", "S. ASIA", "R", "177-65"),
    ("BAD BUNNY TOPS WRAPPED 5TH TIME", "CULTURE", "SPACE/GLOBAL", "R", "5TH TIME"),
    ("NEWCASTLE 2-1 MAN UTD  CHELSEA 2-1 PALACE", "SPORTS", "EUROPE", "R", "MW13 OVERNIGHT"),
    ("DONCIC 45-12-11 AS LAKERS WIN", "SPORTS", "N. AMERICA", "R", "91ST TRIPLE-DOUBLE"),
    ("CHINA TESTS SPACE WEAPON", "SPACE", "SPACE/GLOBAL", "R", "DETAILS SCARCE"),
    ("PRABOWO OPENS NEW ASIA FORUM", "POLITICS", "SE ASIA", "C", "BALI 3-4 DEC"),
    ("US TO DEFINE ULTRAPROCESSED FOODS", "HEALTH", "N. AMERICA", "R", "FIRST DEFINITION"),
]

DATECHECK_L1 = ("EPSTEIN $35M DEAL - DEC 2  \u00b7  KALSHI SUIT - DEC 2  \u00b7  "
                "PORT SHUAIBA ATTACK - 1 MAR 2026")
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
    fill_rect(0, 0, W, 5, RED)
    text_center(10, "THE WORLD IN ONE IMAGE", 4, INK, bold=True)
    hline(40, 984, 44, INK)
    hline(40, 984, 46, INK)
    text_center(52, "THURSDAY 3 DECEMBER 2026", 2, RED, bold=True)
    text_center(68, "A TANKER BURNS IN HORMUZ  \u00b7  BITCOIN CRASHES  \u00b7  KYIV HIT",
                1, INKSOFT, bold=True)


def draw_stats():
    fill_rect(0, 78, W, 130, NAVY)
    cw = W // len(STATS)
    for i, (label, val, chg, chgc) in enumerate(STATS):
        x0 = i * cw
        if i:
            vline(x0, 84, 124, NAVY2)
        text_center(84, label, 1, CREAMTX, x0=x0, x1=x0 + cw)
        text_center(95, val, 2, CREAMTX, bold=True, x0=x0, x1=x0 + cw)
        if chg:
            text_center(113, chg, 1, chgc, bold=True, x0=x0, x1=x0 + cw)


def draw_map_band():
    # Map frame x 8..448 (440 wide) x y 148..312: near-square degrees
    # (440/360 lon vs 164/150 lat) so continents keep their shape.
    MX0, MX1, MY0, MY1 = 8, 448, 148, 312
    MW, MH = MX1 - MX0, MY1 - MY0
    # band headers
    draw_text(12, 134, "THE WORLD", 1, INK, bold=True)
    draw_text(464, 134, "10 REGIONS", 1, INK, bold=True)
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
    # pins, numbered by legend order (terrestrial regions only)
    for idx, (name, count, ll) in enumerate(REGIONS):
        if ll is None:
            continue
        lon, lat = ll
        cx = int(MX0 + (lon + 180) / 360.0 * MW)
        cy = int(MY0 + (90 - lat) / 150.0 * MH)
        c = REGION_COLORS[name]
        ring(cx, cy, 7, PAPER)
        disc(cx, cy, 6, c)
        draw_text(cx - 2, cy - 3, str(idx + 1), 1, CREAMTX, bold=True)
    # region legend rows, two columns of five
    for col in (0, 1):
        lx = 464 if col == 0 else 744
        rx = 724 if col == 0 else 1016
        for i in range(5):
            idx = col * 5 + i
            name, count, ll = REGIONS[idx]
            c = REGION_COLORS[name]
            y = 148 + i * 32
            if ll is None:
                # star marker for Space/Global
                disc(lx + 8, y + 16, 2, c)
                line(lx + 8, y + 10, lx + 8, y + 22, c)
                line(lx + 2, y + 16, lx + 14, y + 16, c)
            else:
                disc(lx + 8, y + 16, 6, c)
                draw_text(lx + 6, y + 13, str(idx + 1), 1, CREAMTX, bold=True)
            draw_text(lx + 22, y + 13, name, 1, INK, bold=True)
            cnt = "%d %s" % (count, "STORY" if count == 1 else "STORIES")
            draw_text(rx - text_w(cnt, 1), y + 13, cnt, 1, INKSOFT)


def draw_utc():
    for x in range(60, 1005):
        px(x, 340, INK)
        px(x, 341, INK)
    for i, (h, label) in enumerate(UTC_EVENTS):
        x = int(60 + h / 24.0 * 944)
        vline(x, 334, 347, INK)
        w = text_w(label, 1)
        lx = max(8, min(W - 8 - w, x - w // 2))
        ly = 324 if i % 2 == 0 else 349
        draw_text(lx, ly, label, 1, INK)
    draw_text(12, 349, "3 DECEMBER IN UTC", 1, INK, bold=True)


def draw_field_legend():
    draw_text(12, 366, "48 STORIES", 2, RED, bold=True)
    parts = []
    for name, count in FIELDS:
        parts.append("%s %d" % (name, count))
    legend = " \u00b7 ".join(parts)
    draw_text(138, 369, legend, 1, INKSOFT)
    hline(12, 1012, 384, INK)


def draw_grid():
    y0 = 388
    for r in range(12):
        for c in range(4):
            n = r * 4 + c
            if n >= len(STORIES):
                break
            headline, field, region, tag, num = STORIES[n]
            x0 = c * 256
            ry = y0 + r * 42
            fc = FIELD_COLORS[field]
            tx = x0 + 6
            # numbered badge for the top 12
            if n < 12:
                fill_rect(tx, ry + 3, tx + 13, ry + 16, RED)
                lab = str(n + 1)
                draw_text(tx + (13 - text_w(lab, 1)) // 2, ry + 6, lab, 1,
                          CREAMTX, bold=True)
                tx += 18
            draw_text(tx, ry + 6, field, 1, fc, bold=True)
            tagword = "CONFIRMED" if tag == "C" else "REPORTED"
            tagc = CONF if tag == "C" else REPC
            draw_text(x0 + 250 - text_w(tagword, 1), ry + 6, tagword, 1, tagc)
            # pictogram + headline (2 lines max)
            draw_icon(field, x0 + 6, ry + 17, fc)
            lines = wrap(headline, 36)[:2]
            for li, ln in enumerate(lines):
                draw_text(x0 + 24, ry + 17 + li * 10, ln, 1, INK)
            draw_text(x0 + 24, ry + 37, num, 1, RED, bold=True)
    for gx in (256, 512, 768):
        vline(gx, 388, 892, HAIR)
    for gy in range(388, 893, 42):
        hline(0, W, gy, HAIR)


def draw_datecheck():
    fill_rect(0, 896, W, 954, DCBG)
    draw_text(12, 902, "DATE CHECK  -  WHAT IS NOT 3 DECEMBER", 1, RED, bold=True)
    draw_text(12, 916, DATECHECK_L1, 1, INK)
    draw_text(12, 930, DATECHECK_L2, 1, INK)


def draw_footer():
    hline(12, 1012, 960, INK)
    draw_text(12, 968, SOURCES, 1, INKSOFT)
    draw_text(12, 982,
              "48 STORIES  \u00b7  10 REGIONS  \u00b7  13 FIELDS  \u00b7  "
              "23 CONFIRMED  \u00b7  25 REPORTED  \u00b7  "
              "ALL NUMBERS AS REPORTED 3 DEC 2026", 1, INK, bold=True)
    draw_text(12, 996,
              "EVERY SCENE DRAWN IN PURE PYTHON  \u00b7  NO PHOTOS  \u00b7  "
              "STDLIB ONLY  \u00b7  DETERMINISTIC", 1, INKSOFT)


def main():
    fill_rect(0, 0, W, H, PAPER)
    draw_header()
    draw_stats()
    draw_map_band()
    draw_utc()
    draw_field_legend()
    draw_grid()
    draw_datecheck()
    draw_footer()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    size = write_png(path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))


if __name__ == "__main__":
    main()
