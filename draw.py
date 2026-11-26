#!/usr/bin/env python3
"""Render the front page of THE WORLD TODAY for Wednesday 25 November 2026.

One 1024x1024 PNG that sums up the day's world news in a single image:
a masthead, six big-number stats, a UTC timeline strip, three lead
stories, ten small panels, a pin map of stories 1-13, the remaining
48 stories in three columns, a region-count bar and a date-check box.

All 61 stories are date-checked to 25 November 2026. The story data
lives in this file (transcribed from the research notes in
stories-25nov.md) so the render is fully reproducible from one script.

Usage:
    python3 draw.py            # writes entry.png next to this script
"""

import os

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- canvas
W, H = 1024, 1024
MARGIN = 28
CW = W - 2 * MARGIN  # 968 usable columns

PAPER = (251, 247, 239)
INK = (18, 18, 18)
RED = (176, 30, 36)
DARKRED = (140, 22, 28)
GRAY = (112, 108, 100)
LIGHTGRAY = (200, 196, 186)
TAN = (242, 233, 214)
NAVY = (27, 33, 56)
NAVY2 = (38, 46, 74)
SKY = (232, 222, 196)
MAP_LAND = (230, 226, 214)
MAP_EDGE = (188, 182, 166)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    """Load a DejaVu face; fall back to PIL's bitmap font if missing."""
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


# ------------------------------------------------------------- text utils
def text_w(d, text, f):
    """Pixel width of text in font f."""
    return d.textlength(text, font=f)


def wrap(d, text, f, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if text_w(d, trial, f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, f, max_w, fill=INK, leading=None):
    """Draw wrapped paragraph; return the y just below the last line."""
    if leading is None:
        leading = int(f.size * 1.22)
    for line in wrap(d, text, f, max_w):
        d.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


def fit_size(d, text, face, start, max_w):
    """Largest font size (<= start) whose text fits max_w."""
    size = start
    while size > 8 and text_w(d, text, face(size)) > max_w:
        size -= 1
    return size


def badge(d, cx, cy, number, r=13):
    """Red circle with a white number, for story pins and panel art."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=WHITE, width=2)
    f = SANS_B(15 if len(str(number)) < 2 else 13)
    w = text_w(d, str(number), f)
    d.text((cx - w / 2, cy - f.size / 2 - 1), str(number),
           font=f, fill=WHITE)


# ------------------------------------------------------------------- data
# The 13 featured stories.  "art" selects the illustration routine.
# "place" is the dateline, "field" the news desk, "body" the one-line
# summary, "src" the source named under the headline.
LEADS = [
    {
        "n": 1, "art": "bars_down",
        "place": "WASHINGTON", "field": "TRADE",
        "head": "Trump hits 14 partners with new tariffs",
        "body": "China +20%, EU 15%; duties after January hearing.",
        "src": "Reuters",
    },
    {
        "n": 2, "art": "rocket",
        "place": "JIUQUAN, CHINA", "field": "SPACE",
        "head": "Shenzhou-24 carries Pakistan's first astronaut",
        "body": "First foreign guest aboard China's Tiangong station.",
        "src": "phys.org",
    },
    {
        "n": 3, "art": "jets",
        "place": "SAVASLEYKA, RUSSIA", "field": "WAR",
        "head": "Ukraine strikes air base, five warplanes hit",
        "body": "Kyiv says 3 MiG-31s, 2 Su-34s knocked out.",
        "src": "Reuters",
    },
]

PANELS = [
    {
        "n": 4, "art": "line_down",
        "place": "NEW YORK", "field": "MARKETS",
        "head": "Nasdaq plunges 4% intraday in AI rout",
        "src": "Investopedia",
    },
    {
        "n": 5, "art": "bars_up",
        "place": "WASHINGTON", "field": "ECONOMY",
        "head": "US GDP 4.3%, fastest in 3 years",
        "src": "Reuters",
    },
    {
        "n": 6, "art": "crater",
        "place": "BERLIN", "field": "SPACE",
        "head": "Hera shows Dimorphos crater",
        "src": "Sky & Telescope",
    },
    {
        "n": 7, "art": "city_fire",
        "place": "CAIRO, EGYPT", "field": "DISASTER",
        "head": "Cairo tanker fire kills at least 31",
        "src": "CNN",
    },
    {
        "n": 8, "art": "blast",
        "place": "GAZA CITY", "field": "WAR",
        "head": "Gaza strike kills Hamas security chief",
        "src": "Al Jazeera",
    },
    {
        "n": 9, "art": "line_down",
        "place": "LONDON", "field": "ECONOMY",
        "head": "Poundland collapses, 11,000 jobs at risk",
        "src": "BBC",
    },
    {
        "n": 10, "art": "dome",
        "place": "CANBERRA", "field": "TECH",
        "head": "Australia passes Digital Duty of Care",
        "src": "Fast Company",
    },
    {
        "n": 11, "art": "medkit",
        "place": "ITURI, DR CONGO", "field": "HEALTH",
        "head": "UN evacuates Ebola workers in Congo",
        "src": "Reuters",
    },
    {
        "n": 12, "art": "bars_down",
        "place": "LONDON", "field": "ENERGY",
        "head": "UK energy cap +26% to £2,166",
        "src": "Ofgem",
    },
    {
        "n": 13, "art": "moon_city",
        "place": "NEW YORK", "field": "SOCIETY",
        "head": "Macy's parade postponed, a first",
        "src": "Reuters",
    },
]

# Stories 14-61, compressed to one line each for the three-column list.
# Fields: number, region code, short title, source abbreviation.
ALSO = [
    (14, "NA", "Army detonates 5t lead azide in Iowa", "USAT"),
    (15, "LA", "US 10% tariff on Brazilian aircraft", "RTR"),
    (16, "NA", "US inflation rises: PCE +3.8% in Oct", "RTR"),
    (17, "NA", "Fed Beige Book: growth up, inflation sticky", "RTR"),
    (18, "NA", "S&P puts Nvidia AA on downgrade watch", "RTR"),
    (19, "NA", "Judge blocks FCC review of ABC licences", "CNN"),
    (20, "NA", "Judge declines ban on pro-Trump ads", "AP"),
    (21, "NA", "2nd judge blocks birthright order", "RTR"),
    (22, "NA", "Abrego Garcia lands in Spain, case out", "RTR"),
    (23, "NA", "Vance: Huang \u201cwon\u2019t need a pardon\u201d", "AP"),
    (24, "NA", "CDC: nine measles deaths in 2026 in US", "RTR"),
    (25, "NA", "King tides wreck part of Pacifica Pier", "USAT"),
    (26, "NA", "Nor\u2019easter bears down on US East Coast", "DOL"),
    (27, "NA", "Canada House defeats immigr. motion", "CP"),
    (28, "LA", "Mexico marks 25N vs gender violence", "MBN"),
    (29, "LA", "Ecuador, US review paused joint ops", "RTR"),
    (30, "OC", "Australia, Solomons sign security treaty", "AFP"),
    (31, "OC", "Australian inflation jumps to 4.9%", "ABS"),
    (32, "OC", "Australia apologises to LGBTQ vets", "DAU"),
    (33, "AS", "Japan unveils LUPEX moon rover", "PO"),
    (34, "NA", "Brain organoids in space: Alzheimer clues", "MXP"),
    (35, "AS", "Shein revenue falls 6% as EU fees bite", "RTR"),
    (36, "AS", "India clears Rs 4,288-cr Kamarajar terminal", "HBL"),
    (37, "AS", "India SC quashes probe vs Rahul Gandhi", "B&B"),
    (38, "AS", "Sensex surges 1,502 pts, Nifty tops 25,800", "HBL"),
    (39, "AS", "Indonesia leads ASEAN resilience strategy", "KN"),
    (40, "EU", "Lille end Bayern\u2019s unbeaten start, 2-1", "BL"),
    (41, "EU", "Liverpool beat Club Brugge 3-0", "SC"),
    (42, "NA", "Rams beat Packers 26-13 on Thanksgiving Eve", "FFN"),
    (43, "AS", "Moldova wins Miss International 2026", "GN"),
    (44, "AS", "India approves Rs 2,014-cr Doloo airport", "DP"),
    (45, "EU", "Von der Leyen: EU to join Ukraine talks", "ES"),
    (46, "EU", "EU Council adds 15 Russian entities", "EUC"),
    (47, "EU", "34 countries demand Russia stop riot gas", "RTR"),
    (48, "EU", "Ukraine claims first laser drone kill", "IBX"),
    (49, "EU", "Poland plans no-fly zone on east border", "HUA"),
    (50, "EU", "EU proposes Quantum Act, \u20ac50bn fund", "TE"),
    (51, "EU", "Parliament votes to loosen nature laws", "CE"),
    (52, "EU", "EU court orders timeline to ban caged farming", "EG"),
    (53, "EU", "Adamuz crash: bad weld, sinking ground", "EN"),
    (54, "ME", "UN warns of atrocity risk vs Palestinians", "UN"),
    (55, "ME", "UN aid chief arrives in Yemen on food", "UN"),
    (56, "AF", "Africa CDC, WHO set $1.576bn Ebola plan", "TNA"),
    (57, "AF", "Nollywood legend Pete Edochie dies at 79", "TG"),
    (58, "AF", "Guinea adopts $1bn sovereign wealth fund", "QNC"),
    (59, "EU", "Chelsea thrash Barcelona 3-0", "BL"),
    (60, "ME", "IS attack kills two Syrian security staff", "RTR"),
    (61, "EU", "Marseille beat Newcastle 2-1", "BL"),
]

# Six big numbers under the masthead: value, caption.
STATS = [
    ("14", "partners hit by US tariffs"),
    ("4.3%", "US Q3 GDP growth"),
    ("-4%", "Nasdaq intraday plunge"),
    ("31", "killed in Cairo tanker fire"),
    ("5", "warplanes hit at Savasleyka"),
    ("5,867", "Ebola deaths in Congo outbreak"),
]

# The day in UTC: five timed beats, all inside 25 November.
UTC_ITEMS = [
    ("00:56", "Aus CPI 4.9%"),
    ("05:20", "Solomons treaty"),
    ("12:05", "EU Quantum Act"),
    ("14:04", "Savasleyka strike"),
    ("18:45", "Hera images"),
]

# Region totals; widths in the bar are proportional to counts.
# (label, count, color)
REGIONS = [
    ("TOTAL 61", 61, (31, 58, 95)),
    ("EUROPE 16", 16, (46, 110, 166)),
    ("ASIA 9", 9, (224, 123, 57)),
    ("OCEANIA 4", 4, (78, 154, 81)),
    ("MIDEAST 5", 5, (176, 58, 46)),
    ("N AMERICA 19", 19, (42, 127, 127)),
    ("LATAM 3", 3, (122, 94, 163)),
    ("AFRICA 4", 4, (138, 109, 59)),
    ("GLOBAL 1", 1, (119, 119, 119)),
]

DATE_CHECK = (
    "Left out as other days\u2019 news: Mississippi plane crash (24 Nov) \u00b7 "
    "White House turkey pardon (24 Nov) \u00b7 Cartagena siege (24 Nov) \u00b7 "
    "Ecuador Manta floods (24 Nov) \u00b7 Gukesh\u2013Sindarov Game 1 (24 Nov) \u00b7 "
    "Tidal AI-music ban (24 Nov) \u00b7 GPT-6.2 rollout (20 Nov)"
)

# Pin positions on the stylised map, in page coordinates.
# (story number, x, y). The map box is x 28..378, y 738..928.
PINS = [
    (1, 74, 778), (4, 108, 772), (5, 62, 802), (13, 96, 798),
    (9, 224, 764), (12, 246, 772), (6, 256, 754),
    (3, 302, 758), (7, 264, 796), (8, 272, 782),
    (2, 324, 790), (11, 240, 832), (10, 318, 906),
]

# Rough continent outlines for the map (own simplified polygons).
CONTINENTS = [
    # North America
    [(38, 752), (80, 746), (128, 750), (152, 768), (146, 796),
     (118, 812), (96, 828), (66, 822), (44, 796), (36, 772)],
    # South America
    [(108, 846), (142, 844), (158, 862), (146, 898), (128, 920),
     (114, 900), (104, 872)],
    # Europe
    [(196, 748), (232, 744), (252, 752), (248, 774), (222, 780),
     (202, 772), (192, 760)],
    # Africa
    [(206, 788), (240, 786), (256, 800), (250, 832), (234, 856),
     (216, 846), (204, 816)],
    # Asia
    [(258, 746), (318, 742), (352, 752), (356, 778), (330, 796),
     (296, 800), (272, 786), (256, 766)],
    # Australia
    [(296, 886), (330, 884), (344, 894), (334, 910), (306, 910),
     (292, 898)],
]

# ------------------------------------------------------------ illustrations
# Each routine paints one small picture inside the box (x, y, w, h).
# They are deliberately simple vector scenes: flat shapes, no photos.

def art_bars(d, x, y, w, h, direction):
    """Bar chart with a trend line over it (tariffs / GDP / energy cap)."""
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    n = 9
    bw = w / n
    if direction == "down":
        heights = [0.42, 0.55, 0.48, 0.62, 0.58, 0.66, 0.60, 0.52, 0.46]
        line_col, line = (214, 48, 49), [0.30, 0.38, 0.34, 0.46, 0.50, 0.56, 0.60, 0.68, 0.76]
    else:
        heights = [0.30, 0.36, 0.34, 0.44, 0.50, 0.48, 0.56, 0.62, 0.66]
        line_col, line = (76, 175, 80), [0.72, 0.66, 0.68, 0.58, 0.52, 0.54, 0.44, 0.38, 0.32]
    base = y + h - 6
    for i, hv in enumerate(heights):
        bx = x + i * bw + 2
        d.rectangle([bx, base - hv * (h - 14), bx + bw - 4, base],
                    fill=(122, 134, 160))
    pts = []
    for i, lv in enumerate(line):
        px = x + i * bw + bw / 2
        py = y + 8 + lv * (h - 20)
        pts.append((px, py))
    d.line(pts, fill=line_col, width=3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=line_col)


def art_line(d, x, y, w, h):
    """Bare declining line chart with dots (Nasdaq / Poundland)."""
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    vals = [0.30, 0.38, 0.34, 0.48, 0.44, 0.56, 0.52, 0.64, 0.72]
    pts = []
    for i, v in enumerate(vals):
        px = x + 8 + i * (w - 16) / (len(vals) - 1)
        py = y + 8 + v * (h - 18)
        pts.append((px, py))
    d.line(pts, fill=(214, 48, 49), width=3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(214, 48, 49))


def art_rocket(d, x, y, w, h):
    """Night sky, a white rocket climbing, stars around it."""
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    import random
    rnd = random.Random(24)
    for _ in range(14):
        sx = x + rnd.uniform(4, w - 4)
        sy = y + rnd.uniform(4, h - 4)
        r = rnd.choice([1, 1, 2])
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=WHITE)
    cx, cy = x + w / 2, y + h / 2 + 4
    # flame
    d.polygon([(cx - 8, cy + 22), (cx + 8, cy + 22), (cx, cy + 40)],
              fill=(255, 140, 0))
    d.polygon([(cx - 5, cy + 22), (cx + 5, cy + 22), (cx, cy + 33)],
              fill=(255, 210, 63))
    # body
    d.rectangle([cx - 9, cy - 26, cx + 9, cy + 22], fill=WHITE)
    d.polygon([(cx - 9, cy - 26), (cx + 9, cy - 26), (cx, cy - 40)],
              fill=(214, 48, 49))
    d.ellipse([cx - 5, cy - 16, cx + 5, cy - 6], fill=(66, 135, 245))
    # fins
    d.polygon([(cx - 9, cy + 10), (cx - 18, cy + 24), (cx - 9, cy + 22)],
              fill=(214, 48, 49))
    d.polygon([(cx + 9, cy + 10), (cx + 18, cy + 24), (cx + 9, cy + 22)],
              fill=(214, 48, 49))


def art_jets(d, x, y, w, h):
    """Dawn sky over the sea: two jets, a low sun, a red target below."""
    for i in range(h):
        t = i / max(h - 1, 1)
        r = int(238 + (52 - 238) * t)
        g = int(214 + (96 - 214) * t)
        b = int(170 + (150 - 170) * t)
        d.line([(x, y + i), (x + w, y + i)], fill=(r, g, b))
    # sun
    d.ellipse([x + w - 52, y + 12, x + w - 22, y + 42], fill=(245, 222, 160))
    # jets: dark delta silhouettes
    for jx, jy, s in [(x + 52, y + 26, 1.0), (x + 128, y + 44, 0.8)]:
        d.polygon([(jx, jy), (jx - 26 * s, jy + 7 * s),
                   (jx - 6 * s, jy + 4 * s), (jx - 4 * s, jy + 12 * s),
                   (jx + 2 * s, jy + 4 * s)],
                  fill=(40, 44, 58))
    # sea band + red marker
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(52, 96, 150))
    d.ellipse([x + 30, y + h - 20, x + 78, y + h - 8], fill=(214, 48, 49))


def art_crater(d, x, y, w, h):
    """Grey asteroid surface seen close up, pocked with craters."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 192, 182))
    d.ellipse([x + 12, y + 6, x + 62, y + 40], fill=(168, 164, 152))
    d.ellipse([x + 22, y + 12, x + 52, y + 34], fill=(140, 136, 124))
    d.ellipse([x + 96, y + 26, x + 136, y + 54], fill=(168, 164, 152))
    d.ellipse([x + 104, y + 32, x + 128, y + 48], fill=(146, 142, 130))
    d.ellipse([x + 58, y + 40, x + 92, y + 62], fill=(176, 172, 160))
    d.ellipse([x + 140, y + 4, x + 168, y + 24], fill=(176, 172, 160))
    # small lander / spacecraft silhouette
    d.rectangle([x + w - 46, y + h - 26, x + w - 18, y + h - 12],
                fill=(90, 90, 96))
    d.polygon([(x + w - 46, y + h - 26), (x + w - 18, y + h - 26),
               (x + w - 32, y + h - 38)], fill=(120, 120, 128))


def art_city_fire(d, x, y, w, h):
    """Night city skyline with lit windows and a fire glow at street level."""
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    d.ellipse([x + w - 40, y + 6, x + w - 18, y + 28], fill=(240, 220, 160))
    import random
    rnd = random.Random(7)
    bx = x + 4
    while bx < x + w - 10:
        bw = rnd.choice([18, 24, 30])
        bh = rnd.uniform(h * 0.35, h * 0.62)
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(16, 20, 36))
        for wy in range(2):
            for wx in range(2):
                if rnd.random() < 0.7:
                    wx0 = bx + 4 + wx * (bw // 2)
                    wy0 = y + h - bh + 6 + wy * 12
                    d.rectangle([wx0, wy0, wx0 + 4, wy0 + 5],
                                fill=(255, 176, 32))
        bx += bw + 3
    # fire glow along the bottom
    d.ellipse([x + 10, y + h - 16, x + w - 10, y + h + 6],
              fill=(255, 120, 20))


def art_blast(d, x, y, w, h):
    """Grey sky, an orange blast cloud, dark rooftops below."""
    d.rectangle([x, y, x + w, y + h], fill=(120, 118, 112))
    cx, cy = x + w / 2, y + h / 2 - 4
    d.ellipse([cx - 34, cy - 16, cx + 6, cy + 12], fill=(255, 140, 0))
    d.ellipse([cx - 8, cy - 24, cx + 34, cy + 6], fill=(255, 176, 32))
    d.ellipse([cx - 18, cy - 6, cx + 22, cy + 18], fill=(255, 210, 63))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(48, 46, 44))
    d.rectangle([x + 12, y + h - 24, x + 44, y + h - 14], fill=(48, 46, 44))
    d.rectangle([x + w - 52, y + h - 22, x + w - 16, y + h - 14],
                fill=(48, 46, 44))


def art_dome(d, x, y, w, h):
    """Pale sky over a white domed parliament building."""
    d.rectangle([x, y, x + w, y + h], fill=(208, 226, 240))
    d.rectangle([x, y + h - 20, x + w, y + h], fill=(120, 150, 110))
    cx = x + w / 2
    d.rectangle([cx - 52, y + h - 44, cx + 52, y + h - 20], fill=WHITE)
    d.pieslice([cx - 26, y + h - 66, cx + 26, y + h - 30], 180, 360,
               fill=WHITE)
    for i in range(-2, 3):
        px = cx + i * 20
        d.rectangle([px - 2, y + h - 42, px + 2, y + h - 20],
                    fill=(180, 186, 196))


def art_medkit(d, x, y, w, h):
    """White medical box with a green cross, red cross accent below."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 240, 236))
    cx, cy = x + w / 2, y + h / 2 - 6
    d.rectangle([cx - 26, cy - 26, cx + 26, cy + 26], fill=WHITE,
                outline=(200, 204, 198))
    d.rectangle([cx - 5, cy - 18, cx + 5, cy + 18], fill=(34, 139, 34))
    d.rectangle([cx - 18, cy - 5, cx + 18, cy + 5], fill=(34, 139, 34))
    d.rectangle([cx - 4, cy + 26, cx + 4, cy + 38], fill=(214, 48, 49))
    d.rectangle([cx - 10, cy + 30, cx + 10, cy + 34], fill=(214, 48, 49))


def art_moon_city(d, x, y, w, h):
    """Night sky, a big pale moon, dark skyline with lit windows."""
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    d.ellipse([x + w - 52, y + 6, x + w - 8, y + 50], fill=(238, 232, 208))
    d.ellipse([x + w - 44, y + 14, x + w - 30, y + 28], fill=(222, 214, 188))
    import random
    rnd = random.Random(13)
    bx = x + 4
    while bx < x + w - 8:
        bw = rnd.choice([14, 20, 26])
        bh = rnd.uniform(h * 0.30, h * 0.55)
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(14, 18, 32))
        if rnd.random() < 0.8:
            d.rectangle([bx + 4, y + h - bh + 6, bx + 8, y + h - bh + 11],
                        fill=(255, 200, 90))
        bx += bw + 3


ART = {
    "bars_down": lambda d, x, y, w, h: art_bars(d, x, y, w, h, "down"),
    "bars_up": lambda d, x, y, w, h: art_bars(d, x, y, w, h, "up"),
    "line_down": art_line,
    "rocket": art_rocket,
    "jets": art_jets,
    "crater": art_crater,
    "city_fire": art_city_fire,
    "blast": art_blast,
    "dome": art_dome,
    "medkit": art_medkit,
    "moon_city": art_moon_city,
}

# -------------------------------------------------------------- sections
def draw_masthead(d):
    size = fit_size(d, "THE WORLD TODAY", SERIF_B, 76, 700)
    d.text((MARGIN, 4), "THE WORLD TODAY", font=SERIF_B(size), fill=INK)
    date_f = SANS_B(19)
    date = "WEDNESDAY \u00b7 25 NOVEMBER 2026"
    d.text((W - MARGIN - text_w(d, date, date_f), 56), date,
           font=date_f, fill=RED)
    d.rectangle([MARGIN, 84, W - MARGIN, 87], fill=RED)
    sub = "61 STORIES \u00b7 7 REGIONS \u00b7 20 FIELDS \u00b7 " \
          "EVERY STORY DATE-CHECKED TO TODAY"
    d.text((MARGIN, 94), sub, font=SANS_B(15), fill=INK)
    page = "PAGE 1 OF 1"
    pf = SANS_B(13)
    d.text((W - MARGIN - text_w(d, page, pf), 96), page, font=pf, fill=GRAY)
    d.text((MARGIN, 114),
           "ALL 61 STORIES DATE-CHECKED TO WEDNESDAY 25 NOVEMBER 2026",
           font=SANS_B(13), fill=RED)


def draw_stats(d, y):
    cell = CW / len(STATS)
    num_f, cap_f = SANS_B(30), SANS(11)
    for i, (num, cap) in enumerate(STATS):
        x = MARGIN + i * cell
        if i:
            d.line([(x - 5, y + 2), (x - 5, y + 42)], fill=LIGHTGRAY)
        d.text((x, y), num, font=num_f, fill=RED)
        para(d, x, y + 32, cap, cap_f, cell - 12, leading=13)
    return y + 52


def draw_utc(d, y):
    d.rectangle([MARGIN, y, W - MARGIN, y + 22], fill=TAN)
    label = "THE DAY IN UTC"
    lf = SANS_B(13)
    lx = MARGIN + 8
    d.text((lx, y + 4), label, font=lf, fill=RED)
    items = "  \u00b7  ".join("%s %s" % (t, s) for t, s in UTC_ITEMS)
    avail = (W - MARGIN - 6) - (lx + text_w(d, label, lf) + 12)
    size = 13
    while size > 10 and text_w(d, items, SANS_B(size)) > avail:
        size -= 1
    d.text((lx + text_w(d, label, lf) + 12, y + 5), items,
           font=SANS_B(size), fill=INK)
    return y + 22


def draw_kicker(d, x, y, place, field, size=12):
    d.text((x, y), "%s \u00b7 %s" % (place, field), font=SANS_B(size),
           fill=RED)


def draw_leads(d, y):
    gap = 14
    col = (CW - 2 * gap) // 3
    art_h = 104
    for i, s in enumerate(LEADS):
        x = MARGIN + i * (col + gap)
        ART[s["art"]](d, x, y, col, art_h)
        badge(d, x + 16, y + 16, s["n"])
        draw_kicker(d, x, y + art_h + 8, s["place"], s["field"])
        hy = para(d, x, y + art_h + 26, s["head"], SERIF_B(21), col,
                  leading=25)
        by = para(d, x, hy + 2, s["body"], SANS(12), col, fill=(60, 60, 60),
                  leading=15)
        d.text((x, by + 1), "(%s)" % s["src"], font=SANS(12),
               fill=(60, 60, 60))
    return y + art_h + 8 + 18 + 75 + 30 + 15


def draw_panels(d, y):
    gap = 12
    col = (CW - 4 * gap) // 5
    art_h = 62
    row_h = 136
    for row in range(2):
        for c in range(5):
            s = PANELS[row * 5 + c]
            x = MARGIN + c * (col + gap)
            ay = y + row * row_h
            ART[s["art"]](d, x, ay, col, art_h)
            badge(d, x + 13, ay + 13, s["n"], r=11)
            draw_kicker(d, x, ay + art_h + 6, s["place"], s["field"],
                        size=11)
            para(d, x, ay + art_h + 22, s["head"], SERIF_B(15), col,
                 leading=18)
            d.text((x, ay + art_h + 62), "Source: %s" % s["src"],
                   font=SANS(11), fill=GRAY)
    return y + 2 * row_h


def fit_line(d, text, f, max_w):
    """Shorten text with an ellipsis until it fits max_w."""
    if text_w(d, text, f) <= max_w:
        return text
    words = text.split()
    while words:
        words.pop()
        trial = " ".join(words) + " \u2026"
        if text_w(d, trial, f) <= max_w:
            return trial
    return "\u2026"


def draw_map_also(d, y):
    head_f = SANS_B(13)
    d.text((MARGIN, y), "WHERE IT HAPPENED \u2014 STORIES 1\u201313",
           font=head_f, fill=INK)
    d.text((392, y), "ALSO ON WEDNESDAY 25 NOVEMBER \u2014 48 MORE STORIES",
           font=head_f, fill=INK)
    my = y + 18
    mh = 180
    # --- map
    d.rectangle([MARGIN, my, MARGIN + 350, my + mh], fill=(240, 236, 226),
                outline=MAP_EDGE)
    for poly in CONTINENTS:
        shifted = [(px, py + (my - 738)) for px, py in poly]
        d.polygon(shifted, fill=MAP_LAND, outline=MAP_EDGE)
    for n, px, py in PINS:
        py2 = py + (my - 738)
        d.ellipse([px - 9, py2 - 9, px + 9, py2 + 9], fill=RED,
                  outline=WHITE, width=1)
        nf = SANS_B(9)
        w = text_w(d, str(n), nf)
        d.text((px - w / 2, py2 - 5), str(n), font=nf, fill=WHITE)
    # --- also list, three columns of sixteen
    col_w = 201
    num_f, txt_f, src_f = SANS_B(10), SANS(10), SANS(10)
    for ci in range(3):
        cx = 392 + ci * col_w
        for ri in range(16):
            n, reg, title, src = ALSO[ci * 16 + ri]
            ly = my + 2 + ri * 11.3
            head = "%d %s " % (n, reg)
            d.text((cx, ly), head, font=num_f, fill=RED)
            hx = cx + text_w(d, head, num_f)
            tail = " (%s)" % src
            avail = (cx + col_w - 4) - hx - text_w(d, tail, src_f)
            shown = fit_line(d, title, txt_f, avail)
            d.text((hx, ly), shown, font=txt_f, fill=INK)
            tx = hx + text_w(d, shown, txt_f)
            d.text((tx, ly), tail, font=src_f, fill=GRAY)
    return my + mh


def draw_region_bar(d, y):
    f = SANS_B(12)
    widths = []
    for i, (label, count, _) in enumerate(REGIONS):
        # The TOTAL segment is a label, not a region: size it to its text.
        if i == 0:
            w = text_w(d, label, f) + 16
        else:
            w = max(text_w(d, label, f) + 16, count * 9.0)
        widths.append(w)
    scale = CW / sum(widths)
    widths = [w * scale for w in widths]
    x = MARGIN
    for (label, _, color), w in zip(REGIONS, widths):
        d.rectangle([x, y, x + w - 1, y + 22], fill=color)
        tw = text_w(d, label, f)
        d.text((x + (w - tw) / 2, y + 4), label, font=f, fill=WHITE)
        x += w
    return y + 22


def draw_date_check(d, y):
    d.rectangle([MARGIN, y, W - MARGIN, y + 46], outline=INK, width=1)
    head = "DATE CHECK \u2014 "
    hf, tf = SANS_B(11), SANS(11)
    x = MARGIN + 8
    d.text((x, y + 6), head, font=hf, fill=INK)
    x += text_w(d, head, hf)
    para(d, x, y + 6, DATE_CHECK, tf, W - MARGIN - 8 - x, leading=14)


# -------------------------------------------------------------------- main
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    y = draw_stats(d, 132)
    y = draw_utc(d, 184)
    y = draw_leads(d, 216)
    y = draw_panels(d, 458)
    y = draw_map_also(d, 730)
    y = draw_region_bar(d, 940)
    draw_date_check(d, 968)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out)
    print("wrote %s (%dx%d)" % (out, W, H))


if __name__ == "__main__":
    main()
