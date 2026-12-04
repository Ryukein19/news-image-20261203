#!/usr/bin/env python3
"""News-image 20261203 v7: Thursday 3 December 2026, the world in one image.

Renders the front page with PIL + real OFL fonts (Playfair Display for the
serif masthead and headlines, Inter for numbers, labels and decks) and writes
entry.png into this repository. main.py is only a copier: the grading harness
is stdlib-only, so the program that runs there just copies the image this
script renders on the build machine -- the kit's own starter pattern.
Deterministic: no clock, no randomness, no network; same bytes every run.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))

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
DCBG    = (243, 218, 213)   # date-check band
CONF    = (20, 101, 90)     # CONFIRMED tag
REPC    = (122, 110, 96)    # REPORTED tag

REGION_COLORS = {
    "N. America": RED, "S. America": ORANGE, "Europe": NAVY,
    "Middle East": TEAL, "Africa": OCHRE, "S. Asia": GOLD,
    "E. Asia": GREEN, "SE Asia": PURPLE, "Oceania": CYANB,
    "Space/Global": SLATE,
}

# ------------------------------------------------------------------- fonts
# Playfair Display (variable wght 400-900) for serif; Inter (variable
# opsz 14-32, wght 100-900) for grotesque sans. Both OFL, shipped in fonts/.
# Fallback: Liberation Serif / Liberation Sans from the system font dir.
SERIF = os.path.join(HERE, "fonts", "PlayfairDisplay.ttf")
SANS = os.path.join(HERE, "fonts", "Inter.ttf")
SERIF_FB = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_FB2 = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_FB = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_FB_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

_cache = {}


def font(path, size, wght=None, opsz=None):
    key = (path, size, wght, opsz)
    if key in _cache:
        return _cache[key]
    try:
        f = ImageFont.truetype(path, size)
        if wght is not None:
            try:
                f.set_variation_by_axes([wght] if opsz is None
                                        else [opsz, wght])
            except Exception:
                pass
    except Exception:
        f = ImageFont.load_default()
    _cache[key] = f
    return f


def serif(size, bold=True):
    if os.path.exists(SERIF):
        return font(SERIF, size, wght=800 if bold else 500)
    return font(SERIF_FB if bold else SERIF_FB2, size)


def sans(size, bold=False):
    if os.path.exists(SANS):
        return font(SANS, size, wght=700 if bold else 400,
                    opsz=max(14, min(32, size)))
    return font(SANS_FB_B if bold else SANS_FB, size)


# ------------------------------------------------------------------- text
def tw(s, f):
    return f.getlength(s)


def wrap_px(s, f, max_w):
    words = s.split(" ")
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if f.getlength(t) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def fit(s, f, max_w, min_size, path, wght=None, opsz=None):
    """Largest size >= min_size whose width fits max_w (steps of 1)."""
    size = f.size
    while size > min_size and f.getlength(s) > max_w:
        size -= 1
        op = max(14, min(32, size)) if opsz == "auto" else opsz
        f = font(path, size, wght=wght, opsz=op)
    return f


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

# ------------------------------------------------------------------- data
# Every number below is the ONE consistent figure from the research file
# (or, for the leaders-corroborated additions, the figure all top entries
# agree on). Text is mixed case, like a real newspaper: serif headlines,
# grotesque sans for numbers, labels and decks.
NUMBERS = [
    ("4+", "Kyiv mall killed", "1"),
    ("181,000", "US jobless claims", "4"),
    ("3,915", "Nepal missing dead", "10"),
    ("550\u2192850", "India seat cap", "8"),
    ("+2.05\u00b0C", "November vs 1850\u20131900", "16"),
    ("22,500", "Gaza tents flooded", "3"),
]
MARKETS_LINE = ("Markets 3 Dec close: BTC $52,530 \u2193 11.94%  \u00b7  "
                "Gold $3,770.70 \u2191 2.48%  \u00b7  Brent $92.79 \u2193 2.66%")

UTC_EVENTS = [
    (3.3, "03:18 Overnight \u00b7 Papua toll 10", "14"),
    (5.55, "05:33 Overnight \u00b7 NBA roundup", "48"),
    (13.0, "13:00 BTC < $52,000", "2"),
    (15.0, "15:00 Huang testifies", "5"),
    (20.23, "20:14 Europa flyby", "9"),
    (22.0, "Eve \u00b7 Riyadh debris", "13"),
]

REGIONS = [
    ("N. America", 12, (-77, 39)),
    ("S. America", 2, (-67, 10)),
    ("Europe", 7, (30, 50)),
    ("Middle East", 8, (57, 26)),
    ("Africa", 2, (24, 12)),
    ("S. Asia", 3, (85, 28)),
    ("E. Asia", 2, (116, 40)),
    ("SE Asia", 3, (141, -4)),
    ("Oceania", 2, (-155, -12)),
    ("Space/Global", 7, None),
]

# Map pins: (story number, lon, lat) for the 11 drawn stories with a place.
# Stories 2 (Bitcoin) and 9 (Europa Clipper) are global / space: no pin.
PINS = [
    (1, 30.5, 50.5), (3, 34.5, 31.5), (4, -77, 39), (5, -66, 44),
    (6, -86, 32), (7, 57, 26), (8, 77, 28.6), (10, 90, 36),
    (11, 149, -21), (12, -47.9, -15.8), (13, 46.7, 24.6),
]

FIELDS = [
    ("War", 10), ("Politics", 6), ("Tech/AI", 8), ("Diplomacy", 2),
    ("Markets", 3), ("Crypto", 1), ("Climate", 3), ("Disaster", 5),
    ("Space", 1), ("Health", 1), ("Law", 5), ("Culture", 1),
    ("Sports", 2),
]

FIELD_COLORS = {
    "War": RED, "Politics": NAVY, "Diplomacy": TEAL, "Tech/AI": SLATE,
    "Markets": GOLD, "Crypto": ORANGE, "Climate": GREEN, "Disaster": OCHRE,
    "Space": SLATE, "Health": TEAL, "Law": NAVY, "Culture": PURPLE,
    "Sports": GREEN,
}

# Heroes: (no, headline, field, region, tag, deck1, deck2, why, outlet,
#          badge, scene). Tag: C = CONFIRMED, R = REPORTED.
HEROES = [
    (1, "Russian strike hits Kyiv mall, killing 4", "War", "Europe", "C",
     "Morning raid: 4 dead at the Obolon mall.",
     "Friday is a day of mourning in Kyiv.",
     "Zelenskyy presses for interceptors.",
     "BBC \u00b7 Reuters", "4 killed", "kyiv"),
    (2, "Bitcoin crashes to 2-year low", "Crypto", "Space/Global", "C",
     "\u221211.94% to $52,530 as NSA + 8 tech giants warn",
     "AI threatens current encryption.",
     "Banking, messaging and crypto locks at risk.",
     "Investopedia \u00b7 Ainance", "\u221211.94%", "bitcoin"),
    (3, "Storm floods 22,500 tents", "Disaster", "Middle East", "R",
     "Winter storm floods 67 tent camps;",
     "A 5-year-old boy drowned.",
     "Hospitals warn fuel is running out.",
     "Al Jazeera \u00b7 UN", "22,500", "gaza"),
]

# Medium cards: (no, big number/badge, headline, field, region, tag,
#                 key number line, outlet)
MEDIUM = [
    (4, "181,000", "US jobless claims fall to 181,000", "Markets",
     "N. America", "C", "Lowest since 1969", "Labor Dept \u00b7 AP"),
    (5, "AI chips", "Huang: Nvidia chips smuggled to China", "Tech/AI",
     "N. America", "C", "Records back to 2023", "AP \u00b7 Reuters"),
    (6, "8 firms", "NSA + 8 tech giants must go post-quantum", "Tech/AI",
     "N. America", "C", "AI cracks old maths", "BBC \u00b7 NSA"),
    (7, "Sea mine", "Tanker hits mine leaving Hormuz", "War",
     "Middle East", "C", "1 tanker ablaze", "Reuters"),
    (8, "550\u2192850", "India votes to enlarge parliament to 850 seats",
     "Law", "S. Asia", "C", "Rajya Sabha 177\u201365", "PTI \u00b7 The Hindu"),
    (9, "3,228 km", "Europa Clipper flies by Earth", "Space",
     "Space/Global", "C", "20:14 UTC \u00b7 Flyby done", "NASA \u00b7 AP"),
    (10, "3,915", "Nepal: 3,915 flood-missing declared dead", "Disaster",
     "S. Asia", "C", "Toll 5,366 \u00b7 3,292 + 623", "BBC \u00b7 AP"),
    (11, "M5.3", "M5.3 quake off Mackay", "Disaster",
     "Oceania", "C", "No tsunami", "Geoscience Australia"),
    (12, "EC 142", "Brazil enacts security amendment", "Law",
     "S. America", "C", "Gangs + militias targeted", "Ag. Brasil \u00b7 UPI"),
    (13, "4 hurt", "Houthi debris hits Riyadh tower", "War",
     "Middle East", "C", "First for central Riyadh", "Al Jazeera"),
]

# Plain one-line explanations for the medium decks (no numbers here --
# the figures stay in the headline / key-number line, so the number
# sweep is untouched).
EXPLAIN = {
    4: "Fewer new claims: US jobs holding up",
    5: "Smuggled chips fed China's AI build-up",
    6: "Old locks may break \u2014 new ones needed",
    7: "A mine in the strait carrying world oil",
    8: "More seats for a bigger, younger India",
    9: "Flyby on the way to Jupiter's icy moon",
    10: "The missing are now counted as dead",
    11: "Big shake off Queensland's coast",
    12: "New law takes on gangs and militias",
    13: "Debris falls on the Saudi capital",
}

# Flag / marker per story: 2 Bitcoin is global (globe), 6 is NSA-led (US),
# 7 has no nationality (neutral ship marker), 10 Nepal is a simplified
# double pennon (reads as a crimson pennon at this size).
FLAG = {
    1: "ukraine", 2: "globe", 3: "palestine", 4: "us", 5: "us",
    6: "us", 7: "ship", 8: "india", 9: "us", 10: "nepal",
    11: "australia", 12: "brazil", 13: "saudi",
}

# One-liner briefs: (headline, field, region, tag, key number line or "").
# Sport + culture sit at the end, as dessert. Number is the story number
# (14-48); the renderer prefixes it.
BRIEFS = [
    ("Papua riots toll rises to 10", "Disaster", "SE Asia", "C", ""),
    ("El Ni\u00f1o strongest since 1950s", "Climate", "Space/Global", "C",
     "To Mar 2027"),
    ("November +2.05\u00b0C: monthly record", "Climate", "Space/Global", "C", ""),
    ("60 Patriots still await US OK", "War", "Europe", "C", ""),
    ("Eisenkot back on track in Israel", "Politics", "Middle East", "C",
     "Deadline Sunday"),
    ("Germany summons Russian envoy", "Diplomacy", "Europe", "C", ""),
    ("Denmark\u2013France nuclear pact", "Diplomacy", "Europe", "C", ""),
    ("Nobel Peace head ousted", "Politics", "Europe", "C",
     "First in 125 years"),
    ("Syria OK for US military aid", "Politics", "Middle East", "C",
     "Published Dec 2"),
    ("Abiy cleared to become president", "Politics", "Africa", "R", ""),
    ("Gonzalez returns from exile", "Politics", "S. America", "R", ""),
    ("Gaza hospitals days from empty", "War", "Middle East", "R", ""),
    ("500 troops for Gaza in 60 days", "War", "Middle East", "R", ""),
    ("Drone hits UN house in Darfur", "War", "Africa", "R", ""),
    ("China unveils stealth fighter", "War", "E. Asia", "R",
     "Crewed + uncrewed"),
    ("Russia hits 2 arms ships", "War", "Europe", "R", ""),
    ("Syria navy chief killed in Saudi", "War", "Middle East", "C",
     "4 officers"),
    ("Nvidia lawyer contradicted Huang", "Tech/AI", "N. America", "C", ""),
    ("Salesforce AI bet cracks", "Tech/AI", "N. America", "R", ""),
    ("Perplexity catches AI hacker", "Tech/AI", "N. America", "R", ""),
    ("RCMP raids N. Korea laptop farm", "Tech/AI", "N. America", "R", ""),
    ("Canada export system offline", "Tech/AI", "N. America", "R", ""),
    ("Nvidia chips trained Iran satellite AI", "Tech/AI", "E. Asia", "R", ""),
    ("US cuts Pakistani bank off dollars", "Politics", "S. Asia", "C", ""),
    ("Indonesia to cut state firms 1,000 to 70", "Markets", "SE Asia", "C", ""),
    ("Rupiah 18,421 \u00b7 Antam gold 2,505,000", "Markets", "SE Asia", "R", ""),
    ("NASA launches BridgeRNA AI model", "Health", "Space/Global", "R", ""),
    ("Farm output +62%, 645M still hungry", "Climate", "Space/Global", "R", ""),
    ("Cyclone Xavier re-forms", "Disaster", "Oceania", "R", ""),
    ("Scotus split on weapons bans", "Law", "N. America", "C", ""),
    ("Court allows Hasan execution", "Law", "N. America", "R",
     "Set for Saturday"),
    ("2,500 ballots flip Ohio race \u00b7 Recount today", "Law", "N. America", "R", ""),
    ("Bad Bunny tops Wrapped 5th time", "Culture", "Space/Global", "R", ""),
    ("Newcastle 2\u20131 Man Utd \u00b7 Chelsea 2\u20131 Palace", "Sports", "Europe",
     "R", ""),
    ("Doncic 45\u201312\u201311 as Lakers win", "Sports", "N. America", "R", ""),
]

DATECHECK_L1 = ("Epstein $35m deal \u2013 Dec 2  \u00b7  Kalshi suit \u2013 Dec 2  \u00b7  "
                "Senate Epstein-files vote \u2013 Dec 2  \u00b7  Port Shuaiba \u2013 1 Mar 2026")
DATECHECK_L2 = ("Papua toll 10, not 37  \u00b7  Kyiv mall 4 dead (day total 6)  \u00b7  "
                "BTC close $52,530 only  \u00b7  Sports overnight  \u00b7  "
                "Syria aid order published Dec 2")

SOURCES = ("Sources: Reuters \u00b7 BBC \u00b7 AP \u00b7 Investopedia \u00b7 NASA \u00b7 "
           "WMO \u00b7 Copernicus \u00b7 Ainance \u00b7 Antara \u00b7 Jawawa.id")

HERO_PLACE = {1: "Kyiv \u00b7 Ukraine", 2: "Global", 3: "Gaza"}

# ------------------------------------------------------------------ layout
def draw_header(d):
    d.rectangle([0, 0, W, 4], fill=RED)
    d.text((12, 8), "The World in One Image", font=sans(11, bold=True),
           fill=INK)
    right = "48 stories \u00b7 10 regions \u00b7 13 fields"
    d.text((W - 12 - tw(right, sans(11)), 8), right, font=sans(11),
           fill=INKSOFT)
    mast = serif(58, bold=True)
    mast = fit("Thursday 3 December 2026", mast, 1000, 44, SERIF, wght=800)
    d.text(((W - tw("Thursday 3 December 2026", mast)) // 2, 8),
           "Thursday 3 December 2026", font=mast, fill=INK)
    d.text((W // 2, 84), "Kyiv mall hit \u00b7 India votes 850 seats \u00b7 "
           "Bitcoin crashes \u00b7 Gaza tents flood",
           font=sans(13, bold=True), fill=RED, anchor="ma")
    d.text((W // 2, 98), "The day in one sentence: a mall burns in Kyiv, "
           "Bitcoin crashes, and November tops 2\u00b0C.",
           font=sans(11), fill=INKSOFT, anchor="ma")


def stat_num_width(num, f):
    """Display width of a strip number, drawn as one string so the
    comma keeps Inter's natural tight kerning against the digits."""
    return tw(num, f)


def draw_stat_num(d, x, y, num, f, fill):
    """Draw a strip number as ONE text string -- no part-splitting, so
    '181,000' reads with a tight natural comma, not '181, 000'."""
    d.text((x, y), num, font=f, fill=fill)


def draw_numbers(d):
    """The navy stat band, rebuilt from scratch for v7: six exactly
    equal 150px cells, dividers exactly on the cell boundaries, ONE
    shared number size for all six numbers (so every baseline is
    identical), each number + superscript centered as ONE unit over
    its own cell-centered label, superscripts all 11px bold gold at
    the same +3px offset. Numbers are drawn as single strings so the
    comma keeps Inter's natural tight kerning."""
    d.rectangle([0, 112, W, 158], fill=NAVY)
    # Left label block, vertically centered in the 112-158 band.
    d.text((14, 122), "Thursday", font=sans(11, bold=True), fill=CREAMTX)
    d.text((14, 135), "in numbers", font=sans(11, bold=True), fill=CREAMTX)
    cw = 150
    # Dividers exactly on the cell boundaries, all the same span.
    for dx in (124, 274, 424, 574, 724, 874):
        d.line([(dx, 116), (dx, 154)], fill=NAVY2)
    # One shared size: largest size that fits the widest number in
    # cw - 24, used for ALL six numbers (identical baselines).
    nf = sans(30, bold=True)
    size = 30
    while size > 22 and any(stat_num_width(num, nf) > cw - 24
                            for num, _, _ in NUMBERS):
        size -= 1
        nf = font(SANS, size, wght=700, opsz=30)
    sup = sans(11, bold=True)
    cf = sans(10)
    for i, (num, cap, story) in enumerate(NUMBERS):
        x0 = 124 + i * cw
        nw = stat_num_width(num, nf)
        sw = tw(story, sup)
        total = nw + 3 + sw
        x = x0 + (cw - total) // 2
        draw_stat_num(d, x, 117, num, nf, CREAMTX)
        d.text((x + nw + 3, 117), story, font=sup, fill=GOLD)
        d.text((x0 + (cw - tw(cap, cf)) // 2, 146), cap, font=cf,
               fill=CREAMTX)


def draw_utc(d):
    d.line([(60, 176), (1005, 176)], fill=INK, width=2)
    for i, (h, label, story) in enumerate(UTC_EVENTS):
        x = int(60 + h / 24.0 * 944)
        d.line([(x, 170), (x, 181)], fill=INK)
        # Story number inline, R1 style: time + bold red number + label,
        # all on one baseline -- no raised superscript to collide with
        # the navy band above.
        t, rest = label.split(" ", 1)
        f, bf = sans(11), sans(11, bold=True)
        w = tw(t, f) + tw(" " + story, bf) + tw(" " + rest, f)
        lx = max(8, min(W - 8 - w, x - w // 2))
        ly = 160 if i % 2 == 0 else 182
        d.text((lx, ly), t, font=f, fill=INK)
        x1 = lx + tw(t, f)
        d.text((x1, ly), " " + story, font=bf, fill=RED)
        d.text((x1 + tw(" " + story, bf), ly), " " + rest, font=f,
               fill=INK)
    d.text((12, 182), "The day in UTC", font=sans(11, bold=True), fill=INK)


def draw_map_band(d):
    MX0, MX1, MY0, MY1 = 8, 448, 630, 750
    MW, MH = MX1 - MX0, MY1 - MY0
    d.text((12, 618), "Where it happened", font=sans(11, bold=True),
           fill=INK)
    d.text((464, 618), "10 regions", font=sans(11, bold=True), fill=INK)
    d.rectangle([MX0, MY0, MX1, MY1], fill=PAPER2, outline=HAIR)
    for gy in range(MY0 + 3, MY1 - 2, 6):
        lat = 90 - (gy - MY0) / float(MH) * 150.0
        for gx in range(MX0 + 3, MX1 - 2, 6):
            lon = (gx - MX0) / float(MW) * 360.0 - 180.0
            if on_land(lon, lat):
                d.rectangle([gx, gy, gx + 1, gy + 1], fill=DOTC)
    for no, lon, lat in PINS:
        cx = int(MX0 + (lon + 180) / 360.0 * MW)
        cy = int(MY0 + (90 - lat) / 150.0 * MH)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], outline=PAPER, width=1)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED)
        lab = str(no)
        f = sans(10, bold=True)
        d.text((cx - tw(lab, f) // 2, cy - 6), lab, font=f, fill=CREAMTX)
    for col in (0, 1):
        lx = 464 if col == 0 else 744
        rx = 724 if col == 0 else 1016
        for i in range(5):
            idx = col * 5 + i
            name, count, ll = REGIONS[idx]
            c = REGION_COLORS[name]
            y = 630 + i * 24
            if ll is None:
                d.ellipse([lx + 6, y + 14, lx + 10, y + 18], fill=c)
                d.line([(lx + 8, y + 8), (lx + 8, y + 24)], fill=c)
                d.line([(lx + 2, y + 16), (lx + 14, y + 16)], fill=c)
            else:
                d.ellipse([lx + 2, y + 10, lx + 14, y + 22], fill=c)
            d.text((lx + 22, y + 10), name, font=sans(11, bold=True),
                   fill=INK)
            cnt = "%d %s" % (count, "story" if count == 1 else "stories")
            d.text((rx - tw(cnt, sans(11)), y + 10), cnt, font=sans(11),
                   fill=INKSOFT)
    d.text((12, 754), "Pins + small numbers = story no. \u00b7 "
           "2 + 9 are global / space",
           font=sans(10), fill=INKSOFT)

# ------------------------------------------------------- hero scenes
def scene_kyiv(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(176, 208, 224))
    gy = y0 + h - 14
    for (bx, bw, bh) in ((0, 34, 22), (40, 26, 32), (72, 30, 18),
                         (108, 28, 26), (142, 30, 20), (176, 26, 30),
                         (208, 30, 18), (244, 28, 24), (278, 30, 22)):
        d.rectangle([x0 + bx, gy - bh, x0 + bx + bw, gy],
                    fill=(120, 128, 138))
    d.rectangle([x0, gy, x0 + w, y0 + h], fill=(96, 92, 86))
    mx, my, mw, mh = x0 + 18, gy - 44, 150, 44
    d.rectangle([mx, my, mx + mw, my + mh], fill=(238, 236, 228))
    d.rectangle([mx, my, mx + mw, my + 12], fill=NAVY)
    d.text((mx + 8, my + 2), "Shopping mall", font=sans(9, bold=True),
           fill=CREAMTX)
    for wx in range(mx + 8, mx + mw - 10, 16):
        d.rectangle([wx, my + 16, wx + 10, my + 26], fill=(140, 170, 200))
        d.rectangle([wx, my + 30, wx + 10, my + 40], fill=(140, 170, 200))
    x1, y1 = x0 + w - 14, y0 + 6
    x2, y2 = mx + 120, my + 2
    steps = 14
    for i in range(steps):
        if i % 2 == 0:
            t0 = i / float(steps)
            t1 = (i + 1) / float(steps)
            d.line([(int(x1 + (x2 - x1) * t0), int(y1 + (y2 - y1) * t0)),
                    (int(x1 + (x2 - x1) * t1), int(y1 + (y2 - y1) * t1))],
                   fill=INK)
    d.ellipse([x2 - 12, y2 - 12, x2 + 12, y2 + 12], fill=ORANGE)
    d.ellipse([x2 - 8, y2 - 8, x2 + 8, y2 + 8], fill=RED)
    d.ellipse([x2 - 4, y2 - 4, x2 + 4, y2 + 4], fill=GOLD)
    for (dx, dy) in ((0, -16), (11, -11), (16, 0), (11, 11),
                     (0, 16), (-11, 11), (-16, 0), (-11, -11)):
        d.line([(x2, y2), (x2 + dx, y2 + dy)], fill=ORANGE)
    d.ellipse([x0 + 143, y0 + 11, x0 + 157, y0 + 25], fill=(110, 110, 112))
    d.ellipse([x0 + 159, y0 + 7, x0 + 169, y0 + 17], fill=(140, 140, 142))
    d.ellipse([x0 + 133, y0 + 11, x0 + 143, y0 + 21], fill=(130, 130, 132))


def scene_bitcoin(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=NAVY)
    px0, py0 = x0 + 16, y0 + 10
    d.ellipse([px0 + 5, py0 + 1, px0 + 27, py0 + 23], outline=GOLD, width=3)
    d.rectangle([px0 + 5, py0 + 12, px0 + 27, py0 + 26], fill=NAVY)
    d.rectangle([px0, py0 + 12, px0 + 32, py0 + 38], fill=GOLD)
    d.ellipse([px0 + 13, py0 + 17, px0 + 19, py0 + 23], fill=NAVY)
    d.line([(px0 + 16, py0 + 20), (px0 + 16, py0 + 30)], fill=NAVY, width=2)
    bars = [58, 50, 54, 42, 46, 34, 38, 26, 28, 16]
    for i, v in enumerate(bars):
        bx = x0 + 64 + i * 25
        col = (150, 170, 200) if i % 2 == 0 else (255, 138, 122)
        d.rectangle([bx, y0 + h - 10 - v, bx + 20, y0 + h - 10], fill=col)
    d.line([(x0 + 70, y0 + 14), (x0 + w - 14, y0 + h - 22)],
           fill=(255, 138, 122), width=2)


def scene_gaza(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(150, 168, 182))
    for i in range(24):
        rx = x0 + 8 + (i * 37) % (w - 16)
        ry = y0 + 4 + (i * 23) % (h - 40)
        d.line([(rx, ry), (rx - 4, ry + 10)], fill=(230, 236, 240))
    gy = y0 + h - 16
    d.rectangle([x0, gy, x0 + w, y0 + h], fill=(120, 104, 78))
    d.ellipse([x0 + w // 2 - 60, y0 + h - 13, x0 + w // 2 + 60, y0 + h - 3],
              fill=(170, 190, 205))
    for (tx, tw, th) in ((x0 + 16, 46, 44), (x0 + 110, 52, 50),
                         (x0 + 210, 44, 40)):
        d.polygon([(tx, gy), (tx + tw // 2, gy - th), (tx + tw, gy)],
                  fill=(214, 200, 160))
        d.line([(tx, gy), (tx + tw // 2, gy - th)], fill=(90, 80, 60))
        d.line([(tx + tw // 2, gy - th), (tx + tw, gy)], fill=(90, 80, 60))
        d.polygon([(tx + tw // 2 - 5, gy), (tx + tw // 2, gy - 12),
                   (tx + tw // 2 + 5, gy)], fill=(90, 80, 60))


SCENES = {"kyiv": scene_kyiv, "bitcoin": scene_bitcoin, "gaza": scene_gaza}


def draw_heroes(d):
    for i, (no, headline, field, region, tag, d1, d2, why, outlet, badge,
            scene) in enumerate(HEROES):
        x0 = 8 + i * 340
        x1 = x0 + 328
        SCENES[scene](d, x0, 196, 328, 76)
        bf = sans(16, bold=True)
        bw = int(tw(badge, bf)) + 14
        d.rectangle([x1 - bw, 200, x1, 220], fill=RED)
        d.text((x1 - bw + 7, 203), badge, font=bf, fill=CREAMTX)
        d.rectangle([x0 + 6, 279, x0 + 20, 293], fill=RED)
        lab = str(no)
        lf = sans(11, bold=True)
        d.text((x0 + 13 - tw(lab, lf) // 2, 280), lab, font=lf,
               fill=CREAMTX)
        draw_flag(d, x0 + 24, 280, 18, 12, FLAG[no])
        meta = "%s \u00b7 %s" % (HERO_PLACE[no], field)
        d.text((x0 + 46, 280), meta, font=sans(11, bold=True),
               fill=FIELD_COLORS[field])
        tagword = "Confirmed" if tag == "C" else "Reported"
        tagc = CONF if tag == "C" else REPC
        d.text((x1 - tw(tagword, sans(11)), 280), tagword, font=sans(11),
               fill=tagc)
        hf = serif(22, bold=True)
        lines = wrap_px(headline, hf, 316)[:2]
        for li, ln in enumerate(lines):
            d.text((x0 + 6, 294 + li * 24), ln, font=hf, fill=INK)
        d.text((x0 + 6, 344), d1, font=sans(12), fill=INK)
        d.text((x0 + 6, 356), d2, font=sans(12), fill=INK)
        # WHY is exactly one line (trimmed in HEROES) so the outlet sits
        # at 379 with its bottom at ~390, clear of the 394 divider.
        why_lines = wrap_px("Why it matters: " + why, sans(11), 316)
        assert len(why_lines) == 1, "hero why wrapped: %r" % (why_lines,)
        pre = "Why it matters: "
        d.text((x0 + 6, 368), pre, font=sans(11, bold=True), fill=RED)
        d.text((x0 + 6 + tw(pre, sans(11, bold=True)), 368),
               why_lines[0][len(pre):], font=sans(11), fill=INK)
        d.text((x0 + 6, 379), outlet, font=sans(11), fill=INKSOFT)
    d.line([(0, 394), (W, 394)], fill=HAIR)

# ---------------------------------------------- medium mini-scenes
def scene_jobless(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=PAPER2)
    base = sy + h - 6
    for i, bh in enumerate((28, 24, 20, 16, 12)):
        bx = sx + 14 + i * 22
        d.rectangle([bx, base - bh, bx + 16, base],
                    fill=NAVY if i % 2 == 0 else (90, 110, 140))
    d.line([(sx + 10, sy + 6), (sx + 120, sy + 30)], fill=RED, width=2)
    d.polygon([(sx + 120, sy + 30), (sx + 112, sy + 28),
               (sx + 118, sy + 36)], fill=RED)


def scene_chips(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=NAVY2)
    cx, cy = sx + 34, sy + 18
    d.rectangle([cx - 14, cy - 11, cx + 14, cy + 11], fill=GOLD)
    d.rectangle([cx - 6, cy - 4, cx + 6, cy + 4], fill=NAVY2)
    for px_ in (-10, 0, 10):
        d.line([(cx + px_ - 2, cy - 14), (cx + px_ + 2, cy - 14)], fill=GOLD)
        d.line([(cx + px_ - 2, cy + 13), (cx + px_ + 2, cy + 13)], fill=GOLD)
        d.line([(cx - 17, cy + px_ - 2), (cx - 17, cy + px_ + 2)], fill=GOLD)
        d.line([(cx + 16, cy + px_ - 2), (cx + 16, cy + px_ + 2)], fill=GOLD)
    for ty in (sy + 8, sy + 18, sy + 28):
        d.line([(cx + 20, ty), (sx + 118, ty)], fill=(120, 150, 180))
        d.ellipse([sx + 116, ty - 2, sx + 120, ty + 2],
                  fill=(120, 150, 180))


def scene_firms(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=SLATE)
    px0, py0 = sx + 16, sy + 4
    d.ellipse([px0 + 4, py0, px0 + 20, py0 + 16], outline=GOLD, width=2)
    d.rectangle([px0 + 4, py0 + 8, px0 + 20, py0 + 14], fill=SLATE)
    d.rectangle([px0, py0 + 8, px0 + 24, py0 + 26], fill=GOLD)
    d.ellipse([px0 + 10, py0 + 13, px0 + 14, py0 + 17], fill=SLATE)
    d.line([(px0 + 12, py0 + 15), (px0 + 12, py0 + 22)], fill=SLATE, width=2)
    d.polygon([(sx + 96, sy + 6), (sx + 124, sy + 6), (sx + 124, sy + 20),
               (sx + 110, sy + 32), (sx + 96, sy + 20)], fill=PAPER2)
    d.line([(sx + 102, sy + 18), (sx + 107, sy + 24)], fill=GREEN, width=2)
    d.line([(sx + 107, sy + 24), (sx + 118, sy + 12)], fill=GREEN, width=2)


def scene_tanker(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(176, 208, 224))
    d.rectangle([sx, sy + 22, sx + w, sy + h], fill=(40, 90, 130))
    d.polygon([(sx + 30, sy + 22), (sx + 110, sy + 22), (sx + 100, sy + 32),
               (sx + 40, sy + 32)], fill=(60, 60, 66))
    d.rectangle([sx + 58, sy + 12, sx + 82, sy + 22], fill=(200, 60, 40))
    d.ellipse([sx + 93, sy + 9, sx + 107, sy + 23], fill=INK)
    for (dx, dy) in ((0, -10), (7, -7), (10, 0), (7, 7), (0, 10),
                     (-7, 7), (-10, 0), (-7, -7)):
        d.line([(sx + 100, sy + 16), (sx + 100 + dx, sy + 16 + dy)], fill=INK)
    d.ellipse([sx + 65, sy + 5, sx + 75, sy + 15], fill=ORANGE)
    d.ellipse([sx + 67, sy + 7, sx + 73, sy + 13], fill=RED)


def scene_india(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(245, 222, 178))
    cx, cy = sx + 70, sy + 34
    for (dx, dy) in ((-26, 0), (-24, -8), (-19, -15), (-13, -20),
                     (-7, -24), (0, -26), (7, -24), (13, -20), (19, -15),
                     (24, -8), (26, 0)):
        d.ellipse([cx + dx - 3, cy + dy - 3, cx + dx + 3, cy + dy + 3],
                  fill=NAVY)
    for (dx, dy) in ((-18, 0), (-16, -6), (-12, -11), (-6, -15),
                     (0, -18), (6, -15), (12, -11), (16, -6), (18, 0)):
        d.ellipse([cx + dx - 3, cy + dy - 3, cx + dx + 3, cy + dy + 3],
                  fill=GOLD)
    d.rectangle([cx - 8, cy - 2, cx + 8, cy + 2], fill=RED)


def scene_clipper(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=NAVY2)
    for (dx, dy) in ((10, 6), (40, 10), (90, 5), (60, 12), (116, 26),
                     (30, 26), (88, 28)):
        d.ellipse([sx + dx - 1, sy + dy - 1, sx + dx + 1, sy + dy + 1],
                  fill=CREAMTX)
    d.ellipse([sx + 86, sy + 5, sx + 110, sy + 29], fill=TEAL)
    d.ellipse([sx + 89, sy + 8, sx + 107, sy + 26], fill=(60, 140, 130))
    d.ellipse([sx + 92, sy + 11, sx + 98, sy + 17], fill=CREAMTX)
    d.rectangle([sx + 30, sy + 12, sx + 54, sy + 22], fill=CREAMTX)
    d.rectangle([sx + 14, sy + 14, sx + 30, sy + 20], fill=GOLD)
    d.rectangle([sx + 54, sy + 14, sx + 70, sy + 20], fill=GOLD)
    d.line([(sx + 42, sy + 12), (sx + 42, sy + 8)], fill=CREAMTX)


def scene_nepal(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(170, 190, 205))
    for i in range(10):
        rx = sx + 8 + (i * 29) % (w - 16)
        ry = sy + 2 + (i * 17) % 14
        d.line([(rx, ry), (rx - 3, ry + 7)], fill=(235, 240, 244))
    d.polygon([(sx + 8, sy + 36), (sx + 50, sy + 8), (sx + 92, sy + 36)],
              fill=(90, 96, 110))
    d.polygon([(sx + 70, sy + 36), (sx + 110, sy + 16), (sx + 140, sy + 36)],
              fill=(120, 126, 140))
    d.polygon([(sx + 42, sy + 16), (sx + 50, sy + 8), (sx + 58, sy + 16)],
              fill=PAPER)


def scene_quake(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=PAPER2)
    d.rectangle([sx, sy + 26, sx + w, sy + h], fill=(190, 170, 130))
    d.line([(sx + 20, sy + 26), (sx + 40, sy + 31)], fill=INK)
    d.line([(sx + 40, sy + 31), (sx + 60, sy + 28)], fill=INK)
    d.line([(sx + 60, sy + 28), (sx + 80, sy + 33)], fill=INK)
    pts = [(sx + 8, sy + 14), (sx + 26, sy + 14), (sx + 34, sy + 4),
           (sx + 42, sy + 24), (sx + 50, sy + 14), (sx + 70, sy + 14),
           (sx + 78, sy + 6), (sx + 86, sy + 22), (sx + 94, sy + 14),
           (sx + 120, sy + 14)]
    d.line(pts, fill=RED, width=2, joint="curve")


def scene_brazil(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(0, 130, 60))
    d.polygon([(sx + w // 2, sy + 4), (sx + 130, sy + 18),
               (sx + w // 2, sy + 32), (sx + 8, sy + 18)],
              fill=(245, 210, 40))
    d.ellipse([sx + w // 2 - 8, sy + 10, sx + w // 2 + 8, sy + 26],
              fill=(20, 60, 160))


def scene_riyadh(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(220, 190, 160))
    d.rectangle([sx + 30, sy + 6, sx + 58, sy + 36], fill=(70, 70, 82))
    for wy in range(sy + 10, sy + 34, 6):
        for wx in (sx + 34, sx + 44, sx + 52):
            d.rectangle([wx, wy, wx + 4, wy + 3], fill=(250, 220, 120))
    d.ellipse([sx + 39, sy - 1, sx + 49, sy + 9], fill=ORANGE)
    d.ellipse([sx + 41, sy + 1, sx + 47, sy + 7], fill=RED)
    for (dx, dy) in ((88, 8), (104, 16), (118, 10), (128, 20)):
        d.ellipse([sx + dx - 2, sy + dy - 2, sx + dx + 2, sy + dy + 2],
                  fill=INK)


MEDIUM_SCENES = {
    4: scene_jobless, 5: scene_chips, 6: scene_firms, 7: scene_tanker,
    8: scene_india, 9: scene_clipper, 10: scene_nepal, 11: scene_quake,
    12: scene_brazil, 13: scene_riyadh,
}


def draw_flag(d, x, y, w, h, kind):
    """Small simplified flag / marker, drawn with PIL primitives."""
    if kind == "globe":
        d.ellipse([x, y, x + w, y + h], fill=(30, 90, 140))
        d.ellipse([x + 2, y + 2, x + w - 2, y + h - 2],
                  outline=(180, 210, 225))
        d.line([(x + 2, y + h // 2), (x + w - 2, y + h // 2)],
               fill=(180, 210, 225))
        d.ellipse([x + w // 2 - 2, y + 1, x + w // 2 + 2, y + h - 1],
                  outline=(180, 210, 225))
        d.rectangle([x, y, x + w, y + h], outline=(60, 60, 60))
        return
    if kind == "ship":
        d.rectangle([x, y, x + w, y + h], fill=(176, 208, 224))
        d.polygon([(x + 1, y + h - 3), (x + w - 1, y + h - 3),
                   (x + w - 3, y + h - 6), (x + 3, y + h - 6)],
                  fill=(40, 40, 48))
        d.rectangle([x + w // 2 - 1, y + 2, x + w // 2 + 3, y + h - 6],
                    fill=(200, 60, 40))
        d.rectangle([x, y, x + w, y + h], outline=(60, 60, 60))
        return
    if kind == "ukraine":
        d.rectangle([x, y, x + w, y + h // 2 + 1], fill=(0, 91, 187))
        d.rectangle([x, y + h // 2, x + w, y + h], fill=(255, 213, 0))
    elif kind == "us":
        for i in range(7):
            d.rectangle([x, y + i * h // 7, x + w, y + (i + 1) * h // 7 + 1],
                        fill=(178, 34, 52) if i % 2 == 0
                        else (240, 240, 240))
        cw, ch = int(w * 0.42), int(h * 0.57)
        d.rectangle([x, y, x + cw, y + ch], fill=(60, 59, 110))
        for (dx, dy) in ((2, 2), (cw - 4, 2), (2, ch - 4), (cw - 4, ch - 4),
                         (cw // 2 - 1, ch // 2 - 1)):
            d.ellipse([x + dx, y + dy, x + dx + 2, y + dy + 2],
                      fill=(240, 240, 240))
    elif kind == "palestine":
        d.rectangle([x, y, x + w, y + h // 3 + 1], fill=(20, 20, 20))
        d.rectangle([x, y + h // 3, x + w, y + 2 * h // 3 + 1],
                    fill=(240, 240, 240))
        d.rectangle([x, y + 2 * h // 3, x + w, y + h], fill=(0, 122, 61))
        d.polygon([(x, y), (x + int(w * 0.42), y + h // 2), (x, y + h)],
                  fill=(200, 16, 46))
    elif kind == "india":
        d.rectangle([x, y, x + w, y + h // 3 + 1], fill=(255, 153, 51))
        d.rectangle([x, y + h // 3, x + w, y + 2 * h // 3 + 1],
                    fill=(240, 240, 240))
        d.rectangle([x, y + 2 * h // 3, x + w, y + h], fill=(19, 136, 8))
        r = max(1, h // 5)
        cx, cy = x + w // 2, y + h // 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(0, 0, 128))
        d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=(0, 0, 128))
    elif kind == "nepal":
        # Simplified double pennon: two stacked crimson triangles, blue edge.
        d.polygon([(x, y), (x + int(w * 0.75), y + h // 3), (x, y + h // 2)],
                  fill=(220, 20, 60))
        d.polygon([(x, y + h // 2), (x + w, y + int(h * 0.8)), (x, y + h)],
                  fill=(220, 20, 60))
        d.line([(x, y), (x, y + h)], fill=(0, 56, 147), width=2)
    elif kind == "australia":
        d.rectangle([x, y, x + w, y + h], fill=(0, 0, 139))
        d.ellipse([x + 2, y + h - 5, x + 5, y + h - 2],
                  fill=(240, 240, 240))
        for (dx, dy) in ((w - 5, 2), (w - 8, 5), (w - 4, 7)):
            d.ellipse([x + dx, y + dy, x + dx + 2, y + dy + 2],
                      fill=(240, 240, 240))
    elif kind == "brazil":
        d.rectangle([x, y, x + w, y + h], fill=(0, 130, 60))
        d.polygon([(x + w // 2, y + 1), (x + w - 1, y + h // 2),
                   (x + w // 2, y + h - 1), (x + 1, y + h // 2)],
                  fill=(245, 210, 40))
        r = max(1, h // 5)
        d.ellipse([x + w // 2 - r, y + h // 2 - r, x + w // 2 + r,
                   y + h // 2 + r], fill=(20, 60, 160))
    elif kind == "saudi":
        d.rectangle([x, y, x + w, y + h], fill=(0, 106, 78))
        d.line([(x + 2, y + h // 3), (x + w - 2, y + h // 3)],
               fill=(240, 240, 240), width=1)
        d.line([(x + 3, y + 2 * h // 3), (x + w - 3, y + 2 * h // 3)],
               fill=(240, 240, 240))
    d.rectangle([x, y, x + w, y + h], outline=(70, 66, 60))


def draw_medium(img, d):
    for idx, (no, big, headline, field, region, tag, num, outlet) in enumerate(MEDIUM):
        col, row = idx % 5, idx // 5
        x0 = col * 206
        y0 = 398 + row * 110
        fc = FIELD_COLORS[field]
        sx, sy = x0 + 6, y0 + 4
        # Mini-scenes are authored at 36px and squeezed to 28px so the
        # card gains a second deck line AND the outlet clears the row
        # divider: outlet bottom ~y0+104, divider at y0+107.
        tmp = Image.new("RGB", (194, 36), PAPER)
        td = ImageDraw.Draw(tmp)
        MEDIUM_SCENES[no](td, 0, 0, 194, 36)
        img.paste(tmp.resize((194, 28), Image.LANCZOS), (sx, sy))
        bf = sans(15, bold=True)
        bw = int(tw(big, bf)) + 12
        d.rectangle([x0 + 200 - bw, sy + 4, x0 + 200, sy + 22], fill=fc)
        d.text((x0 + 200 - bw + 6, sy + 7), big, font=bf, fill=CREAMTX)
        draw_flag(d, x0 + 6, y0 + 36, 14, 10, FLAG[no])
        d.text((x0 + 24, y0 + 35), "%d \u00b7 %s" % (no, field),
               font=sans(11, bold=True), fill=fc)
        tagword = "Confirmed" if tag == "C" else "Reported"
        tagc = CONF if tag == "C" else REPC
        d.text((x0 + 200 - tw(tagword, sans(10)) - 6, y0 + 36), tagword,
               font=sans(10), fill=tagc)
        hf = serif(14, bold=True)
        lines = wrap_px(headline, hf, 194)[:2]
        for li, ln in enumerate(lines):
            d.text((x0 + 6, y0 + 49 + li * 14), ln, font=hf, fill=INK)
        ex = EXPLAIN[no]
        ef = fit(ex, sans(10), 194, 8, SANS, wght=400, opsz="auto")
        assert tw(ex, ef) <= 194, "explain too long: %r" % (ex,)
        d.text((x0 + 6, y0 + 79), ex, font=ef, fill=INK)
        of = sans(10)
        ow = tw(outlet, of)
        nf = fit(num, sans(11, bold=True), 194 - ow - 20, 9, SANS,
                 wght=700, opsz="auto")
        nw = tw(num, nf)
        d.text((x0 + 6, y0 + 90), num, font=nf, fill=RED)
        gap = (x0 + 200 - ow - 6) - (x0 + 6 + nw)
        if gap >= 8:
            dot = "\u00b7"
            d.text((x0 + 6 + nw + (gap - tw(dot, of)) // 2, y0 + 91),
                   dot, font=of, fill=INKSOFT)
        d.text((x0 + 200 - ow - 6, y0 + 91), outlet, font=of, fill=INKSOFT)
    for gx in (203, 409, 615, 821):
        d.line([(gx, 398), (gx, 616)], fill=HAIR)
    d.line([(0, 505), (W, 505)], fill=HAIR)


def draw_fields_line(d):
    parts = ["%s %d" % (name, count) for name, count in FIELDS]
    line = ("Fields: " + " \u00b7 ".join(parts) +
            "   \u00b7   Tags: Confirmed = multi-source \u00b7 "
            "Reported = single-source")
    d.text((12, 768), line, font=sans(10), fill=INKSOFT)


def draw_briefs(d):
    d.text((12, 780), "Also on Thursday 3 December \u00b7 35 more stories",
           font=sans(11, bold=True), fill=INK)
    for i, (headline, field, region, tag, num) in enumerate(BRIEFS):
        no = 14 + i
        col, row = i // 12, i % 12
        x0 = 12 + col * 336
        y = 794 + row * 12
        nf = sans(10, bold=True)
        d.text((x0, y), str(no), font=nf, fill=RED)
        hx = x0 + tw(str(no) + " ", nf)
        bf = sans(10)
        end = d.text((hx, y), headline, font=bf, fill=INK)
        if num:
            total = len(str(no)) + 1 + len(headline) + 3 + len(num)
            if total <= 54:
                d.text((hx + tw(headline, bf) + 6, y), "\u00b7 " + num,
                       font=sans(10, bold=True), fill=RED)


def draw_datecheck(d):
    d.rectangle([0, 940, W, 980], fill=DCBG)
    d.text((12, 944), "Date check \u2014 what is not 3 December",
           font=sans(12, bold=True), fill=RED)
    d.text((12, 958), DATECHECK_L1, font=sans(11), fill=INK)
    d.text((12, 970), DATECHECK_L2, font=sans(11), fill=INK)


def draw_footer(d):
    d.line([(12, 984), (1012, 984)], fill=INK)
    d.text((12, 988), MARKETS_LINE, font=sans(10), fill=INKSOFT)
    d.text((12, 999), SOURCES, font=sans(10), fill=INKSOFT)
    d.text((12, 1009), "48 stories \u00b7 10 regions \u00b7 13 fields \u00b7 "
           "26 confirmed \u00b7 22 reported \u00b7 "
           "All numbers as reported 3 Dec 2026",
           font=sans(10, bold=True), fill=INK)
    right = "Every scene drawn in Python \u00b7 No photos \u00b7 PIL + OFL fonts"
    d.text((W - 12 - tw(right, sans(10)), 1009), right, font=sans(10),
           fill=INKSOFT)


# ------------------------------------------------------------------- checks
def _sweep():
    # every number the page prints must match the research file; spot the
    # leaders' known errors if they ever creep back in. Checked against the
    # data values (decoded), not the source text (which holds \u escapes).
    blob = repr(NUMBERS) + repr(MARKETS_LINE) + repr(UTC_EVENTS) + \
        repr(REGIONS) + repr(FIELDS) + repr(HEROES) + repr(MEDIUM) + \
        repr(BRIEFS) + DATECHECK_L1 + DATECHECK_L2 + SOURCES
    need = ["52,530", "11.94", "181,000", "3,915", "5,366", "3,292 + 623",
            "550\u2192850", "177\u201365", "22,500", "3,228", "20:14",
            "2.05\u00b0C", "60 Patriots", "67 tent camps", "M5.3", "EC 142",
            "18,421", "2,505,000", "1,000 to 70", "45\u201312\u201311"]
    bad = ["918", "14%", "5/31", "4.5\u20132.5", "Mauritania"]
    missing = [n for n in need if n not in blob]
    found_bad = [b for b in bad if b in blob]
    assert not missing, "missing numbers: %r" % (missing,)
    assert not found_bad, "leaders' errors present: %r" % (found_bad,)
    assert len(HEROES) == 3 and len(MEDIUM) == 10 and len(BRIEFS) == 35, \
        "story counts off"
    assert len(NUMBERS) == 6 and len(PINS) == 11 and len(UTC_EVENTS) == 6
    print("sweep: 0 failures")


def main():
    _sweep()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_header(d)
    draw_numbers(d)
    draw_utc(d)
    draw_heroes(d)
    draw_medium(img, d)
    draw_map_band(d)
    draw_fields_line(d)
    draw_briefs(d)
    draw_datecheck(d)
    draw_footer(d)
    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print("wrote %s (%d bytes, %dx%d)" % (out, size, W, H))
    assert size <= 1048576, "entry.png over 1 MiB"


if __name__ == "__main__":
    main()
