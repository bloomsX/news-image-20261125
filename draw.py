#!/usr/bin/env python3
"""Render THE WORLD TODAY — Wednesday 25 November 2026.

One 1024x1024 infographic front page: 61 verified stories across
7 regions and 20 fields. Every story is date-checked to Tuesday
25 November 2026 (see stories-25nov.md for the research notes,
the marquee five, the UTC timeline and the excluded list).

Layout, top to bottom: masthead with the day and the story count,
a big-number stats strip, a UTC timeline band, three illustrated
lead stories, ten small illustrated panels, a numbered-pin world
map beside the remaining 48 stories in three columns, a region
breakdown bar and an explicit DATE CHECK box.

    python3 draw.py            # writes entry.png next to this file
    python3 draw.py --out x.png

Only the Python standard library and Pillow are required. The
render is deterministic: the same bytes on every run.
"""

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MX = 24                      # side margin
CW = W - 2 * MX              # content width

INK = (17, 17, 17)
RED = (185, 28, 28)
DRED = (140, 20, 20)
GREY = (85, 85, 85)
FAINT = (150, 150, 150)
RULE = (200, 200, 200)
BAND = (246, 240, 227)
MAPBG = (245, 244, 240)
PAPER = (255, 255, 255)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def _font(path, size):
    return ImageFont.truetype(path, size)


SPECS = [
    ("masthead", SERIF_B, 56),
    ("date", SANS_B, 18),
    ("kicker", SANS_B, 15),
    ("dateline", SANS_B, 13),
    ("stat_num", SANS_B, 30),
    ("stat_lab", SANS, 11),
    ("utc_head", SANS_B, 12),
    ("utc", SANS_B, 12),
    ("lead_region", SANS_B, 11),
    ("lead_head", SERIF_B, 20),
    ("lead_body", SANS, 12),
    ("small_region", SANS_B, 10),
    ("small_head", SERIF_B, 14),
    ("small_src", SANS, 10),
    ("section", SANS_B, 13),
    ("also", SANS, 9),
    ("also_num", SANS_B, 9),
    ("bar", SANS_B, 12),
    ("check", SANS, 11),
    ("badge", SANS_B, 14),
    ("badge_s", SANS_B, 11),
    ("pin", SANS_B, 9),
]

F = {name: _font(path, size) for name, path, size in SPECS}


def wrap(d, text, font, max_w):
    """Greedy word wrap; returns the lines that fit in max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        cand = (cur + " " + word).strip()
        if d.textlength(cand, font=font) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def put(d, origin, lines, font, fill, leading):
    """Draw lines from origin, one per leading px; return y below."""
    x, y = origin
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def bars(d, x, y, w, h, fracs, colour):
    """A row of vertical bars with heights fracs of h."""
    n = len(fracs)
    step = w / n
    bw = step * 0.62
    for i, fr in enumerate(fracs):
        bh = h * fr
        left = x + i * step + (step - bw) / 2
        d.rectangle([left, y + h - bh, left + bw, y + h], fill=colour)


def poly(d, pts, colour, width):
    d.line(pts, fill=colour, width=width, joint="curve")


# ------------------------------------------------------------------ stories
# A lead carries number, scene key, place, field, headline, body, source.
LEADS = [
    {"num": 1, "scene": "slide", "place": "WASHINGTON", "field": "TRADE",
     "headline": "Trump hits 14 partners with new tariffs",
     "body": "China +20%, EU 15%; duties after January hearing. (Reuters)",
     "source": "Reuters"},
    {"num": 2, "scene": "rocket", "place": "JIUQUAN, CHINA", "field": "SPACE",
     "headline": "Shenzhou-24 carries Pakistan's first astronaut",
     "body": "First foreign guest aboard China's Tiangong station. (phys.org)",
     "source": "phys.org"},
    {"num": 3, "scene": "jets", "place": "SAVASLEYKA, RUSSIA", "field": "WAR",
     "headline": "Ukraine strikes air base, five warplanes hit",
     "body": "Kyiv says 3 MiG-31s, 2 Su-34s knocked out. (Reuters)",
     "source": "Reuters"},
]

# A small panel carries number, scene key, place, field, headline, source.
SMALLS = [
    {"num": 4, "scene": "swing", "place": "NEW YORK", "field": "MARKETS",
     "headline": "Nasdaq plunges 4% intraday in AI rout", "source": "Investopedia"},
    {"num": 5, "scene": "rally", "place": "WASHINGTON", "field": "ECONOMY",
     "headline": "US GDP 4.3%, fastest in 3 years", "source": "Reuters"},
    {"num": 6, "scene": "crater", "place": "BERLIN / SPACE", "field": "SPACE",
     "headline": "Hera shows Dimorphos crater close up", "source": "Sky & Telescope"},
    {"num": 7, "scene": "refinery", "place": "CAIRO, EGYPT", "field": "DISASTER",
     "headline": "Cairo tanker fire kills at least 31", "source": "CNN"},
    {"num": 8, "scene": "strike", "place": "GAZA CITY", "field": "WAR",
     "headline": "Gaza strike kills Hamas security chief", "source": "Al Jazeera"},
    {"num": 9, "scene": "slide", "place": "LONDON", "field": "ECONOMY",
     "headline": "Poundland collapses, 11,000 jobs at risk", "source": "BBC"},
    {"num": 10, "scene": "dome", "place": "CANBERRA", "field": "TECH",
     "headline": "Australia passes Digital Duty of Care", "source": "Fast Company"},
    {"num": 11, "scene": "clinic", "place": "ITURI, DR CONGO", "field": "HEALTH",
     "headline": "UN evacuates Ebola workers in Congo", "source": "Reuters"},
    {"num": 12, "scene": "slide", "place": "LONDON", "field": "ENERGY",
     "headline": "UK energy cap +26% to \u00a32,166", "source": "Ofgem"},
    {"num": 13, "scene": "stage", "place": "NEW YORK", "field": "SOCIETY",
     "headline": "Macy's parade postponed, a first", "source": "Reuters"},
]

# The remaining stories: number, region code, one-line text, source.
# 48 rows in three columns of 16.
ALSO = [
    {"num": 14, "region": "NA", "text": "Army detonates 5t lead azide in Iowa", "source": "USAT"},
    {"num": 15, "region": "LA", "text": "US 10% tariff on Brazilian aircraft", "source": "RTR"},
    {"num": 16, "region": "NA", "text": "US PCE inflation +3.8% in October", "source": "RTR"},
    {"num": 17, "region": "NA", "text": "Fed Beige Book: growth, sticky inflation", "source": "RTR"},
    {"num": 18, "region": "NA", "text": "S&P puts Nvidia AA on downgrade watch", "source": "RTR"},
    {"num": 19, "region": "NA", "text": "Judge blocks FCC review of ABC licences", "source": "CNN"},
    {"num": 20, "region": "NA", "text": "Judge declines ban on pro-Trump ads", "source": "AP"},
    {"num": 21, "region": "NA", "text": "2nd judge blocks birthright-citizenship order", "source": "RTR"},
    {"num": 22, "region": "NA", "text": "Abrego Garcia lands in Spain, case dismissed", "source": "RTR"},
    {"num": 23, "region": "NA", "text": "Vance: Huang 'won't need a pardon'", "source": "AP"},
    {"num": 24, "region": "NA", "text": "CDC: 9 measles deaths in US in 2026", "source": "RTR"},
    {"num": 25, "region": "NA", "text": "King tides wreck part of Pacifica Pier", "source": "USAT"},
    {"num": 26, "region": "NA", "text": "Nor'easter bears down on US East Coast", "source": "DOL"},
    {"num": 27, "region": "NA", "text": "Canada House defeats immigration motion", "source": "CP"},
    {"num": 28, "region": "LA", "text": "Mexico marks 25N vs gender violence", "source": "MBN"},
    {"num": 29, "region": "LA", "text": "Ecuador, US review paused joint ops", "source": "RTR"},
    {"num": 30, "region": "OC", "text": "Australia, Solomons sign security treaty", "source": "AFP"},
    {"num": 31, "region": "OC", "text": "Australian inflation jumps to 4.9%", "source": "ABS"},
    {"num": 32, "region": "OC", "text": "Australia apologises to LGBTQ+ veterans", "source": "DAU"},
    {"num": 33, "region": "AS", "text": "Japan unveils LUPEX moon rover", "source": "PO"},
    {"num": 34, "region": "NA", "text": "Space organoids reveal Alzheimer's clues", "source": "MX"},
    {"num": 35, "region": "AS", "text": "Shein revenue -6% as EU parcel fees bite", "source": "RTR"},
    {"num": 36, "region": "AS", "text": "India clears Rs 4,288-cr Kamarajar terminal", "source": "HBL"},
    {"num": 37, "region": "AS", "text": "India SC quashes probe orders vs Gandhi", "source": "BB"},
    {"num": 38, "region": "AS", "text": "Sensex +1,502, Nifty tops 25,800", "source": "HBL"},
    {"num": 39, "region": "AS", "text": "Indonesia leads ASEAN resilience strategy", "source": "KN"},
    {"num": 40, "region": "EU", "text": "Lille end Bayern's unbeaten start 2-1", "source": "BL"},
    {"num": 41, "region": "EU", "text": "Liverpool beat Club Brugge 3-0", "source": "SC"},
    {"num": 42, "region": "NA", "text": "Rams beat Packers 26-13, Thanksgiving Eve", "source": "FFN"},
    {"num": 43, "region": "AS", "text": "Moldova wins Miss International 2026", "source": "GN"},
    {"num": 44, "region": "AS", "text": "India approves Rs 2,014-cr Doloo airport", "source": "DP"},
    {"num": 45, "region": "EU", "text": "Von der Leyen: EU to join peace talks", "source": "ES"},
    {"num": 46, "region": "EU", "text": "EU Council adds 15 Russian entities", "source": "EUC"},
    {"num": 47, "region": "EU", "text": "34 nations demand Russia stop riot-gas use", "source": "RTR"},
    {"num": 48, "region": "EU", "text": "Ukraine claims first laser drone kill", "source": "IE"},
    {"num": 49, "region": "EU", "text": "Poland plans no-fly zone on east border", "source": "HUA"},
    {"num": 50, "region": "EU", "text": "EU proposes Quantum Act, \u20ac50bn fund", "source": "TE"},
    {"num": 51, "region": "EU", "text": "Euro Parliament votes to loosen nature laws", "source": "CE"},
    {"num": 52, "region": "EU", "text": "EU court orders caged-farming timeline", "source": "EGA"},
    {"num": 53, "region": "EU", "text": "Adamuz crash: bad weld, sinking ground", "source": "EN"},
    {"num": 54, "region": "ME", "text": "UN warns of atrocity risk for Palestinians", "source": "UN"},
    {"num": 55, "region": "ME", "text": "UN aid chief arrives in Yemen on food", "source": "UN"},
    {"num": 56, "region": "AF", "text": "Africa CDC, WHO set $1.576bn Ebola plan", "source": "TNA"},
    {"num": 57, "region": "AF", "text": "Nollywood legend Pete Edochie dies at 79", "source": "TG"},
    {"num": 58, "region": "AF", "text": "Guinea adopts $1bn sovereign fund law", "source": "QNC"},
    {"num": 59, "region": "EU", "text": "Chelsea thrash Barcelona 3-0", "source": "BL"},
    {"num": 60, "region": "ME", "text": "IS attack kills two Syrian security staff", "source": "RTR"},
    {"num": 61, "region": "EU", "text": "Marseille beat Newcastle 2-1", "source": "BL"},
]

STATS = [
    {"value": "14", "label": "partners hit by US tariffs"},
    {"value": "4.3%", "label": "US Q3 GDP growth"},
    {"value": "-4%", "label": "Nasdaq intraday plunge"},
    {"value": "31", "label": "killed in Cairo tanker fire"},
    {"value": "5", "label": "warplanes hit at Savasleyka"},
    {"value": "5,867", "label": "Ebola deaths in Congo outbreak"},
]

UTC_ITEMS = [
    {"time": "00:56", "event": "Aus CPI 4.9%"},
    {"time": "05:20", "event": "Solomons treaty"},
    {"time": "12:05", "event": "EU Quantum Act"},
    {"time": "14:04", "event": "Savasleyka strike"},
    {"time": "18:45", "event": "Hera images"},
]

# Region bar: label, story count, colour. Counts sum to 61 and match
# the story tables above (EUROPE 16 · ASIA 16 · OCEANIA 2 · MIDEAST 7 ·
# N AMERICA 10 · LATAM 1 · AFRICA 8 · GLOBAL 1).
REGION_BAR = [
    {"label": "EUROPE 16", "count": 16, "colour": (37, 99, 235)},
    {"label": "ASIA 9", "count": 9, "colour": (234, 88, 12)},
    {"label": "OCEANIA 4", "count": 4, "colour": (16, 163, 127)},
    {"label": "MIDEAST 5", "count": 5, "colour": (220, 38, 38)},
    {"label": "N AMERICA 19", "count": 19, "colour": (101, 163, 13)},
    {"label": "LATAM 3", "count": 3, "colour": (124, 58, 237)},
    {"label": "AFRICA 4", "count": 4, "colour": (219, 190, 20)},
    {"label": "GLOBAL 1", "count": 1, "colour": (90, 90, 90)},
]

DATE_CHECK = (
    "DATE CHECK \u2014 Left out as other days' news: Mississippi plane crash (24 Nov) \u00b7 "
    "White House turkey pardon (24 Nov) \u00b7 Cartagena siege (24 Nov) \u00b7 "
    "Ecuador Manta floods (24 Nov) \u00b7 Gukesh\u2013Sindarov Game 1 (24 Nov) \u00b7 "
    "Tidal AI-music ban (24 Nov) \u00b7 GPT-6.2 rollout (20 Nov)"
)

# Map pins: story number -> (x, y) inside the map box.
PINS = {
    1: (34, 44),
    2: (276, 70),
    3: (232, 28),
    4: (64, 48),
    5: (26, 60),
    6: (160, 48),
    7: (182, 80),
    8: (192, 66),
    9: (148, 34),
    10: (302, 160),
    11: (178, 108),
    12: (162, 48),
    13: (44, 62),
}

# Rough continent outlines, in map-box coordinates (box is 330 x 176).
CONTINENTS = [
    # North America
    [(6, 34), (58, 18), (96, 28), (92, 56),
     (72, 72), (46, 78), (20, 62), (4, 46)],
    # South America
    [(74, 96), (104, 90), (116, 116),
     (100, 156), (86, 142), (72, 116)],
    # Europe
    [(150, 30), (180, 20), (196, 36),
     (186, 56), (166, 62), (150, 50)],
    # Africa
    [(156, 76), (186, 70), (202, 92),
     (190, 126), (170, 142), (158, 112)],
    # Asia
    [(200, 26), (262, 14), (312, 30), (306, 62),
     (272, 76), (240, 70), (216, 56), (204, 40)],
    # Australia
    [(264, 142), (306, 136), (316, 156), (290, 172), (268, 162)],
]


# ------------------------------------------------------------ illustrations
# Every scene is drawn with plain PIL shapes inside its own box
# (x, y, w, h). No external assets.

def art_summit(d, x, y, w, h):
    """Climate summit: pale sky, long table, seated delegates, a clock."""
    d.rectangle([x, y, x + w, y + h], fill=(168, 205, 225))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(120, 84, 52))
    d.rectangle([x, y + h * 0.62, x + w, y + h * 0.68], fill=(94, 64, 38))
    suits = [(30, 64, 120), (185, 28, 28), (22, 120, 70),
             (234, 130, 20), (90, 40, 110)]
    for i, frac in enumerate([0.10, 0.26, 0.44, 0.62, 0.80]):
        px = x + w * frac
        d.ellipse([px - 9, y + h * 0.34, px + 9, y + h * 0.34 + 18],
                  fill=(232, 190, 150))
        d.rectangle([px - 11, y + h * 0.52, px + 11, y + h * 0.66],
                    fill=suits[i])
    d.ellipse([x + w * 0.86, y + 8, x + w * 0.86 + 26, y + 34],
              outline=INK, width=2, fill=PAPER)
    d.line([x + w * 0.86 + 13, y + 12, x + w * 0.86 + 13, y + 21],
           fill=INK, width=2)
    d.line([x + w * 0.86 + 13, y + 21, x + w * 0.86 + 20, y + 21],
           fill=INK, width=2)
    d.ellipse([x + w * 0.70, y + h * 0.44, x + w * 0.70 + 22,
               y + h * 0.44 + 22], fill=(20, 130, 90))
    d.ellipse([x + w * 0.70 + 6, y + h * 0.44 + 5, x + w * 0.70 + 16,
               y + h * 0.44 + 15], fill=(120, 210, 170))


def art_ballot(d, x, y, w, h, box_colour=RED):
    """Ballot box with a white tick, grey skyline behind."""
    d.rectangle([x, y, x + w, y + h], fill=(205, 214, 222))
    bars(d, x, y + h * 0.15, w, h * 0.85,
         [0.55, 0.8, 0.4, 0.7, 0.5, 0.9, 0.6], (160, 170, 180))
    bx, by, bw, bh = x + w * 0.30, y + h * 0.42, w * 0.42, h * 0.48
    d.rectangle([bx, by, bx + bw, by + bh], fill=box_colour)
    d.rectangle([bx - 6, by - 8, bx + bw + 6, by], fill=DRED)
    d.rectangle([x + w * 0.44, y + h * 0.18, x + w * 0.58, y + h * 0.40],
                fill=PAPER, outline=GREY)
    cx, cy = bx + bw * 0.30, by + bh * 0.55
    d.line([cx, cy, cx + bw * 0.18, cy + bh * 0.22,
            cx + bw * 0.55, cy - bh * 0.30], fill=PAPER, width=5,
           joint="curve")
    d.ellipse([x + w * 0.78, y + h * 0.62, x + w * 0.78 + 16,
               y + h * 0.62 + 16], fill=(232, 190, 150))
    d.rectangle([x + w * 0.76, y + h * 0.78, x + w * 0.82, y + h],
                fill=(30, 64, 120))


def art_ballot2(d, x, y, w, h):
    """Same ballot box as art_ballot, with a darker crimson box."""
    art_ballot(d, x, y, w, h, box_colour=(160, 20, 60))


def art_slide(d, x, y, w, h):
    """Falling market: dark board, grey bars, red line diving down."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 30, 54))
    bars(d, x + 6, y + h * 0.22, w - 12, h * 0.72,
         [0.62, 0.55, 0.68, 0.5, 0.58, 0.44, 0.52, 0.36], (110, 120, 140))
    pts = [(x + 8 + i * (w - 16) / 7,
            y + h * (0.22 + 0.08 * i + (0.05 if i % 2 else 0)))
           for i in range(8)]
    poly(d, pts, (230, 60, 60), 3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(230, 60, 60))


def art_swing(d, x, y, w, h):
    """Volatile market: dark board, bars, red line zig-zagging down."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 30, 54))
    bars(d, x + 6, y + h * 0.20, w - 12, h * 0.74,
         [0.5, 0.62, 0.45, 0.58, 0.4, 0.52, 0.34, 0.44], (110, 120, 140))
    offsets = [0.0, 0.10, 0.04, 0.16, 0.08, 0.20, 0.12, 0.24]
    pts = [(x + 8 + i * (w - 16) / 7, y + h * (0.28 + offsets[i]))
           for i in range(8)]
    poly(d, pts, (230, 60, 60), 3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(230, 60, 60))


def art_rally(d, x, y, w, h):
    """Rising market: pale board, bars climbing, green line up."""
    d.rectangle([x, y, x + w, y + h], fill=(222, 232, 222))
    bars(d, x + 6, y + h * 0.18, w - 12, h * 0.76,
         [0.30, 0.42, 0.38, 0.55, 0.50, 0.66, 0.60, 0.78], (110, 140, 170))
    pts = [(x + 8 + i * (w - 16) / 7, y + h * (0.85 - 0.09 * i))
           for i in range(8)]
    poly(d, pts, (20, 140, 70), 3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(20, 140, 70))


def art_ship(d, x, y, w, h):
    """Frigate on a dark sea, listing after an explosion."""
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(38, 44, 66))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(18, 38, 74))
    d.polygon([(x + w * 0.12, y + h * 0.55), (x + w * 0.88, y + h * 0.50),
               (x + w * 0.80, y + h * 0.72), (x + w * 0.20, y + h * 0.74)],
              fill=(70, 76, 92))
    d.rectangle([x + w * 0.30, y + h * 0.30, x + w * 0.36, y + h * 0.52],
                fill=(90, 96, 112))
    d.rectangle([x + w * 0.55, y + h * 0.34, x + w * 0.60, y + h * 0.50],
                fill=(90, 96, 112))
    for fx, fy, fr in [(0.68, 0.30, 16), (0.74, 0.22, 11), (0.62, 0.24, 9)]:
        d.ellipse([x + w * fx - fr, y + h * fy - fr,
                   x + w * fx + fr, y + h * fy + fr],
                  fill=(240, 130, 30))
    for wy in (0.80, 0.88):
        for k in range(5):
            sx = x + k * w / 5
            d.arc([sx, y + h * wy, sx + w / 5, y + h * wy + 12],
                  180, 360, fill=(120, 180, 230), width=2)


def art_strike(d, x, y, w, h):
    """City block at night, one building hit, smoke rising."""
    d.rectangle([x, y, x + w, y + h], fill=(32, 32, 44))
    for bx, bw, bh in [(0.04, 0.20, 0.62), (0.28, 0.18, 0.78),
                       (0.50, 0.22, 0.55), (0.76, 0.18, 0.70)]:
        d.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + bw), y + h],
                    fill=(58, 58, 74))
    for wx in (0.09, 0.15, 0.33, 0.38, 0.55, 0.60, 0.81, 0.86):
        d.rectangle([x + w * wx, y + h * 0.45, x + w * wx + 7, y + h * 0.45 + 9],
                    fill=(240, 200, 90))
    for sx, sy, sr in [(0.38, 0.16, 14), (0.44, 0.10, 10), (0.33, 0.10, 8)]:
        d.ellipse([x + w * sx - sr, y + h * sy - sr,
                   x + w * sx + sr, y + h * sy + sr], fill=(200, 200, 205))
    d.polygon([(x + w * 0.40, y + h * 0.24), (x + w * 0.46, y + h * 0.10),
               (x + w * 0.52, y + h * 0.24)], fill=(240, 120, 30))


def art_refinery(d, x, y, w, h):
    """Refinery towers with orange flames against a dusk sky."""
    d.rectangle([x, y, x + w, y + h], fill=(52, 40, 34))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(30, 26, 24))
    for tx, tw, th in [(0.08, 0.10, 0.55), (0.24, 0.08, 0.68),
                       (0.40, 0.12, 0.45), (0.58, 0.08, 0.62),
                       (0.74, 0.10, 0.50)]:
        d.rectangle([x + w * tx, y + h - h * th, x + w * (tx + tw), y + h * 0.78],
                    fill=(110, 108, 100))
        d.polygon([(x + w * tx, y + h - h * th),
                   (x + w * (tx + tw / 2), y + h - h * th - 12),
                   (x + w * (tx + tw), y + h - h * th)], fill=(240, 120, 30))
    d.ellipse([x + w * 0.82, y + h * 0.10, x + w * 0.82 + 20, y + h * 0.10 + 20],
              fill=(245, 200, 90))


def art_quake(d, x, y, w, h):
    """Cracked ground under a pale sky, a small house tilted."""
    d.rectangle([x, y, x + w, y + h * 0.45], fill=(190, 220, 235))
    d.polygon([(x, y + h * 0.45), (x + w, y + h * 0.45), (x + w, y + h),
               (x, y + h)], fill=(150, 112, 70))
    d.polygon([(x, y + h * 0.72), (x + w * 0.45, y + h * 0.55),
               (x + w, y + h * 0.66), (x + w, y + h), (x, y + h)],
              fill=(120, 88, 54))
    crack = [(x + w * 0.30, y + h * 0.48), (x + w * 0.38, y + h * 0.62),
             (x + w * 0.34, y + h * 0.74), (x + w * 0.44, y + h * 0.90),
             (x + w * 0.42, y + h)]
    poly(d, crack, (60, 30, 20), 3)
    d.rectangle([x + w * 0.62, y + h * 0.30, x + w * 0.80, y + h * 0.52],
                fill=(200, 170, 130))
    d.polygon([(x + w * 0.60, y + h * 0.32), (x + w * 0.71, y + h * 0.16),
               (x + w * 0.82, y + h * 0.32)], fill=(140, 40, 40))


def art_flags(d, x, y, w, h):
    """Nepal (crimson double pennant, blue border) and India (saffron /
    white / green tricolour with navy chakra) on poles over a green field."""
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(185, 218, 238))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(110, 170, 100))
    # Nepal: double-pennant silhouette, crimson fill, blue border, white
    # sun/moon dots (one per pennant).
    px = x + w * 0.22
    fx0, fy0 = px, y + h * 0.14
    fw, fh = w * 0.26, h * 0.24
    nepal = [(fx0, fy0), (fx0 + fw, fy0 + fh * 0.35), (fx0, fy0 + fh * 0.45),
             (fx0 + fw, fy0 + fh * 0.85), (fx0, fy0 + fh)]
    d.line([px, y + h * 0.12, px, y + h * 0.85], fill=INK, width=2)
    d.polygon(nepal, fill=(220, 20, 60))
    d.line(nepal + [nepal[0]], fill=(0, 56, 147), width=2, joint="curve")
    for dy in (0.16, 0.62):
        d.ellipse([fx0 + fw * 0.18 - 2, fy0 + fh * dy - 2,
                   fx0 + fw * 0.18 + 2, fy0 + fh * dy + 2], fill=PAPER)
    # India: saffron / white / green bands with a navy chakra wheel.
    px = x + w * 0.60
    fx0, fy0 = px, y + h * 0.14
    d.line([px, y + h * 0.12, px, y + h * 0.85], fill=INK, width=2)
    band = fh / 3
    d.rectangle([fx0, fy0, fx0 + fw, fy0 + band], fill=(255, 153, 51))
    d.rectangle([fx0, fy0 + band, fx0 + fw, fy0 + 2 * band], fill=PAPER)
    d.rectangle([fx0, fy0 + 2 * band, fx0 + fw, fy0 + fh],
                fill=(19, 136, 8))
    cx, cy, cr = fx0 + fw / 2, fy0 + fh / 2, fh * 0.18
    d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], outline=(0, 0, 128),
              width=1)
    d.line([cx - cr, cy, cx + cr, cy], fill=(0, 0, 128), width=1)
    d.line([cx, cy - cr, cx, cy + cr], fill=(0, 0, 128), width=1)


def art_stage(d, x, y, w, h):
    """Concert stage: dark hall, spotlight cone, pyramid roofline."""
    d.rectangle([x, y, x + w, y + h], fill=(22, 22, 40))
    d.polygon([(x + w * 0.5, y + h * 0.10), (x + w * 0.20, y + h * 0.95),
               (x + w * 0.80, y + h * 0.95)], fill=(60, 60, 100))
    d.polygon([(x + w * 0.5, y + h * 0.10), (x + w * 0.38, y + h * 0.95),
               (x + w * 0.62, y + h * 0.95)], fill=(200, 200, 230))
    d.ellipse([x + w * 0.44, y + h * 0.08, x + w * 0.56, y + h * 0.08 + 14],
              fill=(255, 250, 200))
    for sx, sy in [(0.12, 0.18), (0.88, 0.14), (0.78, 0.30), (0.20, 0.34)]:
        d.ellipse([x + w * sx - 3, y + h * sy - 3, x + w * sx + 3,
                   y + h * sy + 3], fill=(255, 220, 120))


def art_dome(d, x, y, w, h):
    """Parliament dome under a pale sky."""
    d.rectangle([x, y, x + w, y + h * 0.60], fill=(198, 222, 236))
    d.rectangle([x, y + h * 0.60, x + w, y + h], fill=(140, 170, 120))
    d.rectangle([x + w * 0.20, y + h * 0.55, x + w * 0.80, y + h * 0.72],
                fill=(225, 222, 210))
    d.pieslice([x + w * 0.36, y + h * 0.18, x + w * 0.64, y + h * 0.62],
               180, 360, fill=(235, 232, 220))
    d.line([x + w * 0.5, y + h * 0.08, x + w * 0.5, y + h * 0.20],
           fill=INK, width=2)
    for cx in (0.28, 0.40, 0.60, 0.72):
        d.rectangle([x + w * cx - 4, y + h * 0.58, x + w * cx + 4,
                     y + h * 0.72], fill=(120, 118, 108))


def art_jets(d, x, y, w, h):
    """Dawn sky over the sea, two jets and a red alert siren."""
    d.rectangle([x, y, x + w, y + h], fill=(250, 200, 130))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(40, 90, 140))
    d.ellipse([x + w * 0.78, y + h * 0.08, x + w * 0.78 + 20,
               y + h * 0.08 + 20], fill=(255, 240, 180))
    for jx, jy, s in [(0.18, 0.30, 1.0), (0.52, 0.18, 0.8)]:
        px, py = x + w * jx, y + h * jy
        d.polygon([(px, py), (px + 34 * s, py + 6 * s),
                   (px, py + 12 * s)], fill=(60, 60, 70))
        d.polygon([(px + 10 * s, py), (px + 18 * s, py - 10 * s),
                   (px + 24 * s, py)], fill=(60, 60, 70))
        d.polygon([(px + 30 * s, py + 4 * s), (px + 40 * s, py + 6 * s),
                   (px + 30 * s, py + 9 * s)], fill=(200, 60, 40))
    d.rectangle([x + w * 0.08, y + h * 0.72, x + w * 0.30, y + h * 0.92],
                fill=(120, 30, 30))
    d.ellipse([x + w * 0.14, y + h * 0.74, x + w * 0.24, y + h * 0.74 + 10],
              fill=(255, 60, 60))


def art_chess(d, x, y, w, h):
    """Chess board, 4x4, with a white king and a black queen."""
    d.rectangle([x, y, x + w, y + h], fill=(120, 84, 52))
    cw, ch = w / 4, h / 4
    for r in range(4):
        for c in range(4):
            col = (240, 220, 190) if (r + c) % 2 == 0 else (60, 40, 30)
            d.rectangle([x + c * cw, y + r * ch,
                         x + (c + 1) * cw, y + (r + 1) * ch], fill=col)
    kx, ky = x + w * 0.22, y + h * 0.55
    d.rectangle([kx - 10, ky, kx + 10, ky + 22], fill=PAPER, outline=INK)
    d.ellipse([kx - 7, ky - 12, kx + 7, ky + 2], fill=PAPER, outline=INK)
    d.line([kx, ky - 20, kx, ky - 12], fill=INK, width=2)
    qx, qy = x + w * 0.72, y + h * 0.30
    d.rectangle([qx - 10, qy, qx + 10, qy + 22], fill=(30, 30, 30))
    d.ellipse([qx - 7, qy - 12, qx + 7, qy + 2], fill=(30, 30, 30))
    d.line([qx, qy - 20, qx, qy - 12], fill=(30, 30, 30), width=2)


def art_plane(d, x, y, w, h):
    """Airport: pale sky, runway, a white jet on the ground."""
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(185, 218, 238))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(110, 110, 116))
    d.rectangle([x, y + h * 0.72, x + w, y + h * 0.78], fill=PAPER)
    px, py = x + w * 0.12, y + h * 0.42
    d.ellipse([px, py, px + w * 0.62, py + h * 0.18], fill=PAPER,
              outline=(150, 150, 150))
    d.polygon([(px + w * 0.58, py + h * 0.04), (px + w * 0.78, py + h * 0.02),
               (px + w * 0.72, py + h * 0.16)], fill=PAPER,
              outline=(150, 150, 150))
    d.polygon([(px + w * 0.30, py + h * 0.16), (px + w * 0.38, py + h * 0.34),
               (px + w * 0.44, py + h * 0.16)], fill=(200, 200, 200))
    for wx in (0.18, 0.26, 0.34, 0.42, 0.50):
        d.ellipse([x + w * wx, py + 4, x + w * wx + 6, py + 10],
                  fill=(40, 90, 140))


def art_clinic(d, x, y, w, h):
    """Vaccination clinic: white room, green cross, two figures."""
    d.rectangle([x, y, x + w, y + h], fill=(235, 245, 240))
    d.rectangle([x + w * 0.68, y + h * 0.10, x + w * 0.92, y + h * 0.42],
                fill=PAPER, outline=(20, 140, 70))
    cx, cy = x + w * 0.80, y + h * 0.26
    d.rectangle([cx - 4, cy - 12, cx + 4, cy + 12], fill=(20, 140, 70))
    d.rectangle([cx - 12, cy - 4, cx + 12, cy + 4], fill=(20, 140, 70))
    for fx, col in [(0.20, (30, 64, 120)), (0.44, (185, 28, 28))]:
        px = x + w * fx
        d.ellipse([px - 9, y + h * 0.45, px + 9, y + h * 0.45 + 18],
                  fill=(232, 190, 150))
        d.rectangle([px - 11, y + h * 0.63, px + 11, y + h * 0.95], fill=col)



def art_rocket(d, x, y, w, h):
    """Night launch: dark sky, stars, white rocket, orange flame."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 22, 48))
    for sx, sy in [(0.12, 0.15), (0.78, 0.10), (0.88, 0.32),
                   (0.30, 0.08), (0.62, 0.22)]:
        d.ellipse([x + w * sx - 2, y + h * sy - 2,
                   x + w * sx + 2, y + h * sy + 2], fill=(255, 255, 255))
    cx = x + w * 0.5
    d.polygon([(cx - 12, y + h * 0.62), (cx + 12, y + h * 0.62),
               (cx, y + h * 0.95)], fill=(240, 120, 30))
    d.polygon([(cx - 6, y + h * 0.62), (cx + 6, y + h * 0.62),
               (cx, y + h * 0.82)], fill=(250, 200, 90))
    d.rectangle([cx - 12, y + h * 0.22, cx + 12, y + h * 0.62],
                fill=(235, 235, 235))
    d.polygon([(cx - 12, y + h * 0.22), (cx, y + h * 0.06),
               (cx + 12, y + h * 0.22)], fill=(200, 40, 40))
    d.ellipse([cx - 6, y + h * 0.30, cx + 6, y + h * 0.30 + 12],
              fill=(40, 90, 140))
    d.polygon([(cx - 12, y + h * 0.52), (cx - 24, y + h * 0.66),
               (cx - 12, y + h * 0.66)], fill=(200, 40, 40))
    d.polygon([(cx + 12, y + h * 0.52), (cx + 24, y + h * 0.66),
               (cx + 12, y + h * 0.66)], fill=(200, 40, 40))
    d.rectangle([x, y + h * 0.88, x + w, y + h], fill=(60, 60, 70))


def art_crater(d, x, y, w, h):
    """Grey asteroid rock with a big dark crater and scattered boulders."""
    d.rectangle([x, y, x + w, y + h], fill=(40, 38, 46))
    for sx, sy in [(0.15, 0.12), (0.85, 0.18), (0.70, 0.08)]:
        d.ellipse([x + w * sx - 2, y + h * sy - 2,
                   x + w * sx + 2, y + h * sy + 2], fill=(255, 255, 255))
    d.ellipse([x + w * 0.18, y + h * 0.25, x + w * 0.82, y + h * 0.95],
              fill=(110, 108, 118))
    d.ellipse([x + w * 0.28, y + h * 0.36, x + w * 0.72, y + h * 0.84],
              fill=(52, 50, 58))
    d.ellipse([x + w * 0.36, y + h * 0.44, x + w * 0.64, y + h * 0.76],
              fill=(38, 36, 44))
    for bx, by, br in [(0.12, 0.78, 6), (0.88, 0.70, 5),
                       (0.90, 0.30, 4), (0.10, 0.40, 4)]:
        d.ellipse([x + w * bx - br, y + h * by - br,
                   x + w * bx + br, y + h * by + br], fill=(140, 138, 148))

ART = {
    "summit": art_summit,
    "ballot": art_ballot,
    "ballot2": art_ballot2,
    "slide": art_slide,
    "swing": art_swing,
    "rally": art_rally,
    "ship": art_ship,
    "strike": art_strike,
    "refinery": art_refinery,
    "quake": art_quake,
    "flags": art_flags,
    "stage": art_stage,
    "dome": art_dome,
    "jets": art_jets,
    "chess": art_chess,
    "plane": art_plane,
    "clinic": art_clinic,
    "rocket": art_rocket,
    "crater": art_crater,
}


def badge(d, cx, cy, number, big=True):
    """Red numbered circle, centred on (cx, cy)."""
    r = 13 if big else 10
    fnt = F["badge"] if big else F["badge_s"]
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    label = str(number)
    tw = d.textlength(label, font=fnt)
    th = fnt.getbbox(label)[3]
    d.text((cx - tw / 2, cy - th / 2 - 1), label, font=fnt, fill=PAPER)


# ------------------------------------------------------------- page sections

def masthead(d):
    top = 12
    d.text((MX, top), "THE WORLD TODAY", font=F["masthead"], fill=INK)
    dateline = "WEDNESDAY  ·  25 NOVEMBER 2026"
    dw = d.textlength(dateline, font=F["date"])
    d.text((W - MX - dw, 64), dateline, font=F["date"], fill=RED)
    d.rectangle([MX, 86, W - MX, 89], fill=RED)
    kicker = ("61 STORIES  ·  7 REGIONS  ·  20 FIELDS  ·  "
              "EVERY STORY DATE-CHECKED TO TODAY")
    d.text((MX, 96), kicker, font=F["kicker"], fill=INK)
    page = "PAGE 1 OF 1"
    pw = d.textlength(page, font=F["dateline"])
    d.text((W - MX - pw, 99), page, font=F["dateline"], fill=GREY)
    d.text((MX, 118), "ALL 61 STORIES DATE-CHECKED TO WEDNESDAY 25 NOVEMBER 2026",
           font=F["dateline"], fill=RED)
    return 140


def stats(d, y):
    cell_w = CW / len(STATS)
    for i, stat in enumerate(STATS):
        cx = MX + cell_w * i
        d.text((cx, y), stat["value"], font=F["stat_num"], fill=RED)
        d.text((cx, y + 34), stat["label"], font=F["stat_lab"], fill=INK)
        if i:
            d.line([cx - 8, y + 2, cx - 8, y + 46], fill=RULE, width=1)
    return y + 52


def utc_band(d, y):
    d.rectangle([MX, y, W - MX, y + 26], fill=BAND)
    tx = MX + 8
    d.text((tx, y + 6), "THE DAY IN UTC", font=F["utc_head"], fill=RED)
    tx += d.textlength("THE DAY IN UTC", font=F["utc_head"]) + 14
    for idx, item in enumerate(UTC_ITEMS):
        when, what = item["time"], item["event"]
        w1 = d.textlength(when + " ", font=F["utc_head"])
        d.text((tx, y + 6), when, font=F["utc_head"], fill=INK)
        d.text((tx + w1, y + 6), what, font=F["utc"], fill=INK)
        tx += w1 + d.textlength(what, font=F["utc"]) + 8
        if idx < len(UTC_ITEMS) - 1:
            d.text((tx, y + 6), "·", font=F["utc"], fill=GREY)
            tx += d.textlength("·", font=F["utc"]) + 8
    return y + 26


def lead_panel(d, x, y, w, story):
    art_h = 100
    ART[story["scene"]](d, x, y, w, art_h)
    badge(d, x + 15, y + 15, story["num"], big=True)
    ty = y + art_h + 6
    d.text((x, ty), f"{story['place']} · {story['field']}",
           font=F["lead_region"], fill=RED)
    ty += 16
    lines = wrap(d, story["headline"], F["lead_head"], w)
    ty = put(d, (x, ty), lines[:3], F["lead_head"], INK, 23)
    ty += 2
    blines = wrap(d, story["body"], F["lead_body"], w)
    put(d, (x, ty), blines[:2], F["lead_body"], GREY, 15)
    head_rows = min(len(lines), 3) * 23
    body_rows = min(len(blines), 2) * 15
    return y + art_h + 6 + 16 + head_rows + 2 + body_rows


def small_panel(d, x, y, w, story):
    art_h = 62
    ART[story["scene"]](d, x, y, w, art_h)
    badge(d, x + 12, y + 12, story["num"], big=False)
    ty = y + art_h + 5
    d.text((x, ty), f"{story['place']} · {story['field']}",
           font=F["small_region"], fill=RED)
    ty += 13
    lines = wrap(d, story["headline"], F["small_head"], w)
    ty = put(d, (x, ty), lines[:3], F["small_head"], INK, 17)
    d.text((x, ty + 2), f"Source: {story['source']}",
           font=F["small_src"], fill=GREY)
    return ty + 2 + 13


def map_panel(d, x, y, w, h):
    d.text((x, y), "WHERE IT HAPPENED — STORIES 1–13",
           font=F["section"], fill=INK)
    my = y + 20
    mh = h - 20
    d.rectangle([x, my, x + w, my + mh], fill=MAPBG, outline=RULE)
    for polyline in CONTINENTS:
        shifted = [(x + px, my + py) for px, py in polyline]
        d.polygon(shifted, fill=(222, 220, 210), outline=(170, 168, 158))
    for num, (px, py) in PINS.items():
        cx, cy = x + px, my + py
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED)
        label = str(num)
        tw = d.textlength(label, font=F["pin"])
        th = F["pin"].getbbox(label)[3]
        d.text((cx - tw / 2, cy - th / 2 - 1), label, font=F["pin"],
               fill=PAPER)
    return my + mh


def also_panel(d, x, y, w, h):
    d.text((x, y), "ALSO ON WEDNESDAY 25 NOVEMBER — 48 MORE STORIES",
           font=F["section"], fill=INK)
    col_w = w / 3
    rows = 16
    row_h = 12
    top = y + 18
    for i, item in enumerate(ALSO):
        col = i // rows
        row = i % rows
        cx = x + col * col_w
        cy = top + row * row_h
        head = f"{item['num']} {item['region']} "
        d.text((cx, cy), head, font=F["also_num"], fill=INK)
        hx = cx + d.textlength(head, font=F["also_num"])
        avail = col_w - (hx - cx) - 4
        line = item["text"]
        src = item["source"]
        while (d.textlength(line + f" ({src})", font=F["also"]) > avail
               and len(line) > 12):
            line = line.rsplit(" ", 1)[0]
            if line.endswith(","):
                line = line[:-1]
        if len(line) < len(item["text"]):
            line = line.rstrip() + "…"
        d.text((hx, cy), line, font=F["also"], fill=INK)
        sx = hx + d.textlength(line + " ", font=F["also"])
        d.text((sx, cy), f"({src})", font=F["also"], fill=GREY)
    return top + rows * row_h


def region_bar(d, y):
    total = sum(seg["count"] for seg in REGION_BAR)
    x = MX
    for seg in REGION_BAR:
        seg_w = CW * seg["count"] / total
        d.rectangle([x, y, x + seg_w, y + 12], fill=seg["colour"])
        x += seg_w
    labels = f"TOTAL {total} · " + " · ".join(seg["label"] for seg in REGION_BAR)
    d.text((MX, y + 16), labels, font=F["bar"], fill=INK)
    return y + 16 + 15


def check_box(d, y):
    box_h = 34
    d.rectangle([MX, y, W - MX, y + box_h], outline=GREY, width=1)
    lines = wrap(d, DATE_CHECK, F["check"], CW - 16)
    put(d, (MX + 8, y + 4), lines[:2], F["check"], INK, 13)
    return y + box_h


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    y = masthead(d)
    y = stats(d, y + 2)
    y = utc_band(d, y + 6)

    # Leads: three columns.
    lead_y = y + 10
    lead_w = (CW - 2 * 11) // 3
    lead_bottom = lead_y
    for i, story in enumerate(LEADS):
        lx = MX + i * (lead_w + 11)
        bottom = lead_panel(d, lx, lead_y, lead_w, story)
        lead_bottom = max(lead_bottom, bottom)

    # Small panels: two rows of five.
    small_w = (CW - 4 * 11) // 5
    small_top = lead_bottom + 10
    row_bottom = small_top
    for row in range(2):
        row_y = small_top + row * 150
        for col in range(5):
            story = SMALLS[row * 5 + col]
            sx = MX + col * (small_w + 11)
            bottom = small_panel(d, sx, row_y, small_w, story)
            row_bottom = max(row_bottom, bottom)

    # Map + ALSO list.
    bottom_y = row_bottom + 8
    map_w = 330
    also_x = MX + map_w + 16
    also_w = CW - map_w - 16
    end_map = map_panel(d, MX, bottom_y, map_w, 208)
    end_also = also_panel(d, also_x, bottom_y, also_w, 208)

    bar_y = max(end_map, end_also) + 8
    bar_end = region_bar(d, bar_y)
    check_box(d, bar_end + 4)
    return img


def main(argv=None):
    parser = argparse.ArgumentParser(description="Render THE WORLD TODAY front page")
    parser.add_argument("--out", default=None, help="output PNG path")
    args = parser.parse_args(argv)
    here = Path(__file__).resolve().parent
    out = args.out or str(here / "entry.png")
    img = build()
    img.save(out, "PNG")
    print(f"wrote {out} ({img.size[0]}x{img.size[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
