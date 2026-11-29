#!/usr/bin/env python3
"""Deterministic 1024x1024 newspaper front-page generator for Saturday 28 November 2026."""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

WIDTH = 1024
HEIGHT = 1024
MX = 12
CONTENT_W = WIDTH - 2 * MX  # 1000 px

# Palette (aligned with stories.json & spec)
PAPER = (248, 243, 233)
CARD_BG = (255, 253, 248)
CARD_BORDER = (204, 195, 180)
STRIP_BG = (238, 230, 214)
NAVY_DARK = (18, 32, 56)
NAVY_PANEL = (20, 33, 54)
UTC_BAR_BG = (26, 38, 56)
INK = (22, 22, 26)
INK_BODY = (44, 44, 50)
INK_MUTED = (98, 94, 88)
RULE_LIGHT = (204, 196, 182)
RULE_DARK = (132, 124, 112)
CRIMSON = (164, 28, 28)
RED = (185, 28, 28)
BLUE = (29, 78, 216)
GOLD = (242, 202, 104)
CREAM_TEXT = (248, 244, 234)

KMT_BLUE = (27, 86, 182)
DPP_GREEN = (24, 134, 76)
INDEP_GREY = (142, 146, 154)

STATUS_COLORS = {
    "OFFICIAL": (22, 118, 68),
    "CONFIRMED": (29, 78, 216),
    "REPORTED": (182, 112, 18),
    "CLAIM": (164, 28, 28),
}

# Exact text constants
TOP_LEFT = "THE WORLD IN ONE DAY"
TOP_RIGHT = (
    "42 STORIES · 10 REGIONS · 13 DRAWN SCENES · 14 SOURCES · 11 FIELDS"
    " — ALL FROM SATURDAY 28 NOVEMBER 2026"
)
TITLE_TEXT = "Saturday 28 November 2026"
LEDE_TEXT = (
    "KMT holds Taipei as warplanes circle · US disables ship off Oman & 162 drones hit Ukraine"
    " · 100th Macy's Parade, LAX M5.0 quake"
)

TICKER_ITEMS = [
    ("53.7%", "KMT's vote in Taipei", CRIMSON),
    ("97", "hurt in Kunar blast", NAVY_DARK),
    ("1,246", "drones: Russia's claim", CRIMSON),
    ("12 yrs", "of Labor rule end, Victoria", NAVY_DARK),
    ("18–3", "sea tribunal ruling", CRIMSON),
    ("100th", "Macy's parade, NYC", NAVY_DARK),
]

REGION_PILLS = [
    ("MIDDLE EAST 7", (142, 74, 32)),
    ("EUROPE 6", (34, 84, 152)),
    ("N. AMERICA 6", (166, 38, 44)),
    ("RUS / UKR 4", (64, 72, 98)),
    ("LATIN AM. 4", (118, 52, 132)),
    ("SOUTH ASIA 4", (34, 118, 76)),
    ("EAST ASIA 3", (172, 42, 102)),
    ("AFRICA 3", (128, 104, 34)),
    ("GLOBAL 3", (78, 82, 88)),
    ("OCEANIA 2", (24, 126, 148)),
]

UTC_ITEMS = [
    ("UTC+11", "Victoria Coalition win"),
    ("UTC+8", "Taipei KMT holds"),
    ("UTC+4:30", "Kunar blast"),
    ("UTC+4", "Oman ship halted"),
    ("UTC+2", "Ukraine 162 drones"),
    ("UTC-5", "100th Macy's"),
    ("UTC-8", "LAX M5.0"),
]

PICTURE_CARDS = [
    {
        "num": 1,
        "scene": "taipei",
        "loc": "TAIPEI",
        "tag": "WARPLANES NEARBY",
        "kicker": "EAST ASIA · ELECTION",
        "kicker_col": (162, 36, 94),
        "headline": "KMT holds Taipei in vote as China flies warplanes",
        "deck": "Taiwan's opposition kept the capital at the polls while Chinese military aircraft flew around the island.",
        "why": "Strait pressure framed the vote.",
        "source": "Reuters",
        "status": "CONFIRMED",
        "lat": 25.0,
        "lon": 121.5,
        "pin_label": "Taipei",
    },
    {
        "num": 2,
        "scene": "oman_ship",
        "loc": "GULF OF OMAN",
        "tag": "SHIP DISABLED",
        "kicker": "MIDDLE EAST · MARITIME",
        "kicker_col": (156, 68, 24),
        "headline": "US forces disable ship in Gulf of Oman blockade",
        "deck": "American forces halted a Palau-flagged vessel over Iran's port blockade; Tehran vowed to resist.",
        "why": "Standoff on a vital oil lane.",
        "source": "AP",
        "status": "CONFIRMED",
        "lat": 24.5,
        "lon": 58.5,
        "pin_label": "Gulf of Oman",
    },
    {
        "num": 3,
        "scene": "ukraine_drones",
        "loc": "DNIPRO",
        "tag": "162 DRONES",
        "kicker": "RUS / UKR · CONFLICT",
        "kicker_col": (54, 66, 96),
        "headline": "162 drones strike Ukraine on Holodomor day",
        "deck": "Strikes hit Dnipro as Ukraine marked Holodomor; Zelenskyy criticised Trump's line on Putin.",
        "why": "Tests winter air defence & talks.",
        "source": "AP",
        "status": "CONFIRMED",
        "lat": 48.5,
        "lon": 35.0,
        "pin_label": "Dnipro",
    },
    {
        "num": 4,
        "scene": "kunar_blast",
        "loc": "KUNAR",
        "tag": "7 DEAD · 97 HURT",
        "kicker": "ASIA · BLAST & RAIDS",
        "kicker_col": (34, 112, 70),
        "headline": "Kunar school blast kills 7; junta raids hit Myanmar",
        "deck": "Blast in Kunar killed 7 and hurt 97; civilian raids cited in Myanmar.",
        "why": "Civilians bear conflict toll.",
        "source": "AP",
        "status": "CONFIRMED",
        "lat": 34.9,
        "lon": 71.1,
        "pin_label": "Kunar",
    },
    {
        "num": 5,
        "scene": "melbourne_vote",
        "loc": "MELBOURNE",
        "tag": "12-YR RULE ENDS",
        "kicker": "OCEANIA · ELECTION",
        "kicker_col": (22, 118, 142),
        "headline": "Coalition wins Victoria, ending 12 years of Labor",
        "deck": "Voters ended Labor rule; Jess Wilson is 1st woman elected premier.",
        "why": "Shifts state politics.",
        "source": "ABC",
        "status": "CONFIRMED",
        "lat": -37.8,
        "lon": 145.0,
        "pin_label": "Melbourne",
    },
    {
        "num": 6,
        "scene": "macys_parade",
        "loc": "NEW YORK",
        "tag": "100TH PARADE",
        "kicker": "N. AMERICA · CULTURE",
        "kicker_col": (162, 36, 42),
        "headline": "100th Macy's Parade marches two days late",
        "deck": "1st weather delay after a nor'easter; 100 balloons and 1,000 clowns.",
        "why": "100th overcomes storm.",
        "source": "AP",
        "status": "CONFIRMED",
        "lat": 40.7,
        "lon": -74.0,
        "pin_label": "New York",
    },
    {
        "num": 7,
        "scene": "la_quake",
        "loc": "LOS ANGELES",
        "tag": "M5.0 AT LAX",
        "kicker": "N. AMERICA · DISASTER",
        "kicker_col": (162, 36, 42),
        "headline": "M5.0 quake hits LAX; Delta jet aborts landing",
        "deck": "Off Manhattan Beach with 2nd shock & aftershocks; LAX glass broke.",
        "why": "Fault jolts major hub.",
        "source": "USGS",
        "status": "OFFICIAL",
        "lat": 33.9,
        "lon": -118.4,
        "pin_label": "Los Angeles",
    },
    {
        "num": 8,
        "scene": "israel_pm",
        "loc": "JERUSALEM",
        "tag": "UNITY PM OFFER",
        "kicker": "MIDDLE EAST · POLITICS",
        "kicker_col": (142, 74, 32),
        "headline": "Netanyahu offers rival Eisenkot first turn as PM",
        "deck": "Proposed a unity rotation letting Gadi Eisenkot serve first as PM.",
        "why": "Bid to break deadlock.",
        "source": "Reuters",
        "status": "CONFIRMED",
        "lat": 31.8,
        "lon": 35.2,
        "pin_label": "Jerusalem",
    },
    {
        "num": 9,
        "scene": "gaza_msf",
        "loc": "GAZA CITY",
        "tag": "MSF PROBE CALL",
        "kicker": "MIDDLE EAST · CONFLICT",
        "kicker_col": (142, 74, 32),
        "headline": "Two MSF clinic guards killed; probe sought",
        "deck": "MSF sought a Gaza strike inquiry; a Hamas chief's son survived.",
        "why": "Clinic safety demanded.",
        "source": "MSF",
        "status": "OFFICIAL",
        "lat": 31.5,
        "lon": 34.4,
        "pin_label": "Gaza City",
    },
    {
        "num": 10,
        "scene": "falklands_oil",
        "loc": "FALKLANDS",
        "tag": "18–3 RULING",
        "kicker": "LATIN AM. · SEA LAW",
        "kicker_col": (118, 52, 132),
        "headline": "Tribunal rejects bid to halt Falklands oil, 18–3",
        "deck": "ITLOS voted 18–3 against Argentina's bid to stop offshore drilling.",
        "why": "Clears offshore oil path.",
        "source": "ITLOS",
        "status": "OFFICIAL",
        "lat": -51.7,
        "lon": -59.0,
        "pin_label": "Falklands",
    },
    {
        "num": 11,
        "scene": "canary_boat",
        "loc": "CANARY IS.",
        "tag": "8 DEAD AT SEA",
        "kicker": "EUROPE · VOTE & SEA",
        "kicker_col": (34, 84, 152),
        "headline": "Eight die on Canary boat on Spanish poll eve",
        "deck": "Spain reflected ahead of Sunday's vote as 8 died on a Canary boat.",
        "why": "Sea toll on poll eve.",
        "source": "Dawn",
        "status": "REPORTED",
        "lat": 28.3,
        "lon": -15.5,
        "pin_label": "Canary Is.",
    },
    {
        "num": 12,
        "scene": "hera_asteroid",
        "loc": "DIMORPHOS",
        "tag": "-33 MIN ORBIT",
        "kicker": "SPACE · ASTEROID HERA",
        "kicker_col": (66, 76, 92),
        "headline": "ESA's Hera finds stadium crater on Dimorphos",
        "deck": "Survey revealed DART's crater; the impact cut orbit by 33 minutes.",
        "why": "Deflection test proven.",
        "source": "ESA",
        "status": "OFFICIAL",
        "lat": None,
        "lon": None,
        "pin_label": "Dimorphos (space)",
    },
    {
        "num": 13,
        "scene": "russia_sub",
        "loc": "N. RUSSIA",
        "tag": "NUCLEAR SUB",
        "kicker": "RUSSIA · NAVY",
        "kicker_col": (64, 72, 98),
        "headline": "Putin unveils new Russian nuclear submarine",
        "deck": "President Putin unveiled a newly built nuclear submarine Saturday.",
        "why": "Fleet push amid tensions.",
        "source": "NDTV",
        "status": "CLAIM",
        "lat": 64.6,
        "lon": 39.8,
        "pin_label": "N. Russia",
    },
]

ALSO_STORIES = [
    (14, "Red Sea", "Ship safe after Yemen boarding", "UKMTO", (142, 74, 32)),
    (15, "Kuwait", "Iran envoy called; drone killed 2", "NDTV", (142, 74, 32)),
    (16, "Tehran", "Iraq urged to resist US", "Open Chronicle", (142, 74, 32)),
    (17, "Qatar GP", "Qualifying stirs Mercedes row", "Reuters", (142, 74, 32)),
    (18, "London", "Cyberattack hits DWP portals", "Reuters", (34, 84, 152)),
    (19, "Paris", "S&P keeps France A+, neg. view", "Reuters", (34, 84, 152)),
    (20, "Serbia", "Students pick academic nominee", "Dawn", (34, 84, 152)),
    (21, "Dresden", "BSW vote; Poland keeps buffer", "The Hear", (34, 84, 152)),
    (22, "Tirana", "Rama protests & Georgia", "Open Chronicle", (34, 84, 152)),
    (23, "Med. Sea", "Russian flotilla turns back", "Japan Times", (64, 72, 98)),
    (24, "US–Russia", "Trump: asked Putin pullback", "Dawn", (64, 72, 98)),
    (25, "India–US", "Near bilateral trade pact", "Reuters", (34, 118, 76)),
    (26, "Quebec", "Court upholds symbols ban", "Dawn", (166, 38, 44)),
    (27, "US–Mex.", "Joint push against cartels", "Open Chronicle", (118, 52, 132)),
    (28, "Mexico", "Albanese in after CR bar", "Open Chronicle", (118, 52, 132)),
    (29, "New Delhi", "Gandhi hits 850-seat bill", "The Hindu", (34, 118, 76)),
    (30, "Seoul", "Eyes Kim China trip signs", "Japan Times", (172, 42, 102)),
    (31, "Somalia", "AU backs border integrity", "Open Chronicle", (128, 104, 34)),
    (32, "S. Sudan", "Voter roll drive begins", "Open Chronicle", (128, 104, 34)),
    (33, "Nigeria", "2027 mock vote glitches", "Open Chronicle", (128, 104, 34)),
    (34, "US Tech", "OpenAI counterclaims Apple", "Reuters", (166, 38, 44)),
    (35, "Pentagon", "USAF Cloud One breached", "AP", (166, 38, 44)),
    (36, "Cyber", "Todoist 6% hit; 1Password ok", "Reuters", (78, 82, 88)),
    (37, "N. Korea", "Binance haul moved", "Japan Times", (172, 42, 102)),
    (38, "Andes", "El Nino floods Peru, Ecuador", "Open Chronicle", (118, 52, 132)),
    (39, "Sport", "NZ beat England; Brentford win", "AP", (24, 126, 148)),
    (40, "US Retail", "Black Friday budget pinch", "Open Chronicle", (166, 38, 44)),
    (41, "Business", "JT-Imperial & VW tax row", "Open Chronicle", (34, 118, 76)),
    (42, "Culture", "Bond film & WWE AI row", "Open Chronicle", (78, 82, 88)),
]

DATE_CHECK_TEXT = (
    "Every story on this page happened or was reported on Saturday 28 November 2026. "
    "Left out as other days' news: Black Friday sales (Fri 27) · US bank failure (Fri 27) · "
    "Kenya cult verdict (Fri 27) · German budget (Fri 27) · MSF Gaza strike (Fri 27) · "
    "Nizhyn strike (Fri 27) · Pacific Archer (Thu 26) · COP31 collapse (Sun 22) · "
    "Spain votes (Sun 29) · Uganda Ebola trial. Markets were closed on Saturday: no closing prices shown."
)

HOW_SURE_ITEMS = [
    ("OFFICIAL", "court/agency or official record"),
    ("CONFIRMED", "major wire with multi-outlet report"),
    ("REPORTED", "single named outlet dispatch"),
    ("CLAIM", "single source or party statement, attributed"),
]

DRAWN_DISCLOSURE = "Scenes are drawn illustrations, not photographs."
SOURCES_FOOTNOTE = (
    "Sources (all 14 in v1): AP, Reuters, USGS, ITLOS, ESA, MSF, UKMTO, ABC, Dawn, "
    "Japan Times, The Hindu, NDTV, The Hear, Open Chronicle. Original deterministic vector art & map."
)


# Simplified equirectangular continent polygons (lon, lat)
CONTINENTS = [
    # North America
    [
        (-166, 68), (-162, 60), (-150, 60), (-136, 57), (-126, 49), (-124, 40),
        (-118, 33), (-110, 24), (-98, 18), (-88, 16), (-80, 9), (-78, 9),
        (-82, 18), (-82, 25), (-80, 31), (-74, 40), (-67, 45), (-55, 48),
        (-60, 56), (-68, 63), (-82, 68), (-105, 71), (-135, 70), (-156, 71),
    ],
    # Greenland
    [(-52, 60), (-42, 60), (-22, 70), (-20, 78), (-44, 81), (-58, 75)],
    # South America
    [
        (-80, 10), (-73, 11), (-62, 10), (-50, 1), (-35, -6), (-38, -16),
        (-42, -23), (-52, -33), (-62, -41), (-68, -54), (-73, -53), (-75, -43),
        (-71, -30), (-71, -18), (-81, -5), (-78, 3),
    ],
    # UK & Ireland
    [(-10, 52), (-5, 50), (1, 51), (-2, 58), (-7, 58)],
    # Europe
    [
        (-9, 37), (-9, 43), (-2, 44), (-4, 48), (4, 52), (9, 55), (6, 61),
        (15, 69), (28, 71), (42, 67), (45, 58), (40, 46), (29, 41), (24, 37),
        (16, 38), (12, 43), (5, 43), (-5, 36),
    ],
    # Africa
    [
        (-17, 15), (-13, 28), (-5, 35), (10, 37), (25, 32), (33, 30), (35, 22),
        (43, 12), (51, 11), (41, -3), (40, -16), (33, -27), (26, -34), (18, -34),
        (14, -22), (12, -6), (9, 4), (-8, 5), (-16, 11),
    ],
    # Madagascar
    [(44, -25), (47, -25), (50, -13), (47, -15)],
    # Asia & Middle East
    [
        (28, 41), (36, 37), (35, 31), (39, 21), (44, 13), (55, 17), (59, 23),
        (51, 29), (58, 25), (67, 24), (73, 18), (78, 8), (85, 16), (90, 22),
        (97, 16), (101, 2), (104, 2), (104, 11), (109, 13), (108, 21),
        (115, 22), (121, 29), (121, 37), (126, 38), (129, 35), (131, 43),
        (141, 52), (143, 60), (162, 60), (172, 65), (170, 70), (135, 72),
        (100, 73), (70, 71), (45, 67), (42, 55), (38, 46),
    ],
    # Japan
    [(131, 32), (136, 34), (141, 39), (144, 44), (140, 43), (135, 36)],
    # Taiwan
    [(120.2, 22.0), (121.9, 22.5), (121.9, 25.3), (120.4, 24.6)],
    # Sumatra / Borneo / Java / Philippines
    [(96, 5), (105, -5), (104, -6), (95, 3)],
    [(109, 1), (117, 6), (118, -3), (111, -3)],
    [(106, -6), (115, -8), (114, -9), (106, -7)],
    [(120, 14), (124, 16), (126, 7), (122, 7)],
    # Australia
    [
        (114, -22), (122, -17), (131, -12), (136, -13), (142, -11), (146, -18),
        (153, -27), (150, -37), (144, -39), (137, -35), (129, -32), (116, -34),
        (113, -26),
    ],
    # New Zealand
    [(167, -46), (173, -41), (178, -37), (175, -43), (169, -47)],
    # Falklands
    [(-61.2, -52.2), (-57.8, -51.2), (-58.0, -52.4), (-61.0, -52.4)],
]


class FontBank:
    def __init__(self):
        base_dirs = [
            Path("."),
            Path(__file__).resolve().parent,
            Path("/usr/share/fonts/truetype/liberation"),
            Path("/usr/share/fonts/liberation"),
        ]
        self.paths = {}
        variants = {
            "reg": ["LiberationSerif-Regular.ttf"],
            "bold": ["LiberationSerif-Bold.ttf"],
            "italic": ["LiberationSerif-Italic.ttf"],
            "bold_italic": [
                "LiberationSerif-BoldItalic.ttf",
                "LiberationSerif-Italic.ttf",
                "LiberationSerif-Bold.ttf",
            ],
        }
        for key, names in variants.items():
            found = None
            for d in base_dirs:
                for name in names:
                    cand = d / name
                    if cand.is_file():
                        found = str(cand)
                        break
                if found:
                    break
            if not found:
                raise FileNotFoundError(f"Could not locate Liberation Serif font for {key}")
            self.paths[key] = found
        self._cache = {}

    def get(self, style: str, size: float) -> ImageFont.FreeTypeFont:
        px = max(8, int(round(size)))
        k = (style, px)
        if k not in self._cache:
            self._cache[k] = ImageFont.truetype(self.paths[style], px)
        return self._cache[k]


def text_w(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> float:
    return draw.textlength(text, font=font)


def wrap_lines(
    draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: float
) -> list[str]:
    words = text.split()
    if not words:
        return []
    lines = []
    cur = words[0]
    for w in words[1:]:
        cand = cur + " " + w
        if text_w(draw, cand, font) <= max_w:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def wrap_balanced(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_w: float,
    prefer_two: bool = False,
) -> list[str]:
    """Wrap into balanced 2 lines when possible so headlines/decks never leave 1-word orphans."""
    greedy = wrap_lines(draw, text, font, max_w)
    if len(greedy) == 1 and not prefer_two:
        return greedy
    words = text.split()
    if len(words) >= 2 and len(greedy) <= 2:
        best_pair = None
        best_score = 1e9
        for i in range(1, len(words)):
            l1 = " ".join(words[:i])
            l2 = " ".join(words[i:])
            w1 = text_w(draw, l1, font)
            w2 = text_w(draw, l2, font)
            if w1 <= max_w and w2 <= max_w:
                # Slight newspaper preference for top line >= bottom line, penalize 1-word bottom line
                orphan_pen = 60.0 if (i == len(words) - 1 and len(words) > 3) else 0.0
                inv_pen = 18.0 if w2 > w1 + 20 else 0.0
                score = abs(w1 - w2) + orphan_pen + inv_pen
                if score < best_score:
                    best_score = score
                    best_pair = [l1, l2]
        if best_pair is not None:
            return best_pair
    return greedy


def lerp_col(c1, c2, t: float):
    t = max(0.0, min(1.0, t))
    return (
        int(round(c1[0] + (c2[0] - c1[0]) * t)),
        int(round(c1[1] + (c2[1] - c1[1]) * t)),
        int(round(c1[2] + (c2[2] - c1[2]) * t)),
    )


def vgrad(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, c_top, c_bot):
    h = max(1, y1 - y0)
    for y in range(y0, y1):
        c = lerp_col(c_top, c_bot, (y - y0) / h)
        draw.line([(x0, y), (x1, y)], fill=c)


def aa_round_rect(
    canvas: Image.Image,
    x: float,
    y: float,
    w: int,
    h: int,
    radius: int,
    fill_col,
    border_col=None,
    border_w: int = 1,
    S: int = 4,
):
    """Paste an anti-aliased rounded rectangle onto an RGB canvas."""
    x0, y0 = int(round(x)), int(round(y))
    pad = 1
    bw, bh = (w + 2 * pad) * S, (h + 2 * pad) * S
    hi = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hi)
    hd.rounded_rectangle(
        [pad * S, pad * S, (pad + w) * S - 1, (pad + h) * S - 1],
        radius=radius * S,
        fill=fill_col + (255,),
        outline=(border_col + (255,)) if border_col else None,
        width=border_w * S if border_col else 0,
    )
    lo = hi.resize((w + 2 * pad, h + 2 * pad), Image.Resampling.LANCZOS)
    canvas.paste(lo.convert("RGB"), (x0 - pad, y0 - pad), lo.split()[3])


def aa_circle(
    canvas: Image.Image,
    x: float,
    y: float,
    d_px: int,
    fill_col,
    border_col=None,
    border_w: int = 1,
    S: int = 4,
):
    x0, y0 = int(round(x)), int(round(y))
    pad = 1
    bw = (d_px + 2 * pad) * S
    hi = Image.new("RGBA", (bw, bw), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hi)
    hd.ellipse(
        [pad * S, pad * S, (pad + d_px) * S - 1, (pad + d_px) * S - 1],
        fill=fill_col + (255,),
        outline=(border_col + (255,)) if border_col else None,
        width=border_w * S if border_col else 0,
    )
    lo = hi.resize((d_px + 2 * pad, d_px + 2 * pad), Image.Resampling.LANCZOS)
    canvas.paste(lo.convert("RGB"), (x0 - pad, y0 - pad), lo.split()[3])


def draw_jet(d: ImageDraw.ImageDraw, cx: float, cy: float, sc: float, col=(52, 62, 78)):
    pts = [
        (cx + 16 * sc, cy - 2 * sc),
        (cx + 4 * sc, cy - 3 * sc),
        (cx - 4 * sc, cy - 12 * sc),
        (cx - 8 * sc, cy - 12 * sc),
        (cx - 4 * sc, cy - 2 * sc),
        (cx - 13 * sc, cy - 7 * sc),
        (cx - 15 * sc, cy - 6 * sc),
        (cx - 12 * sc, cy + 1 * sc),
        (cx - 4 * sc, cy + 2 * sc),
        (cx - 7 * sc, cy + 9 * sc),
        (cx - 3 * sc, cy + 9 * sc),
        (cx + 4 * sc, cy + 2 * sc),
    ]
    d.polygon(pts, fill=col)


def render_scene(scene_id: str, w: int, h: int, fonts: FontBank, S: int = 3) -> Image.Image:
    """Render an anti-aliased drawn vector illustration via 3x supersampling."""
    W, H = w * S, h * S
    im = Image.new("RGB", (W, H), (220, 228, 236))
    d = ImageDraw.Draw(im)

    if scene_id == "taipei":
        vgrad(d, 0, 0, W, int(H * 0.72), (170, 202, 232), (228, 238, 244))
        d.ellipse([int(W * 0.64), int(H * 0.08), int(W * 0.90), int(H * 0.36)], fill=(246, 246, 234))
        # Distant mountain range
        m1 = [
            (0, int(H * 0.74)), (int(W * 0.14), int(H * 0.55)), (int(W * 0.30), int(H * 0.63)),
            (int(W * 0.48), int(H * 0.49)), (int(W * 0.68), int(H * 0.60)),
            (int(W * 0.86), int(H * 0.46)), (W, int(H * 0.57)), (W, H), (0, H),
        ]
        d.polygon(m1, fill=(104, 148, 130))
        # Midground lush green mountains
        m2 = [
            (0, int(H * 0.82)), (int(W * 0.18), int(H * 0.64)), (int(W * 0.36), int(H * 0.74)),
            (int(W * 0.58), int(H * 0.61)), (int(W * 0.78), int(H * 0.70)),
            (int(W * 0.94), int(H * 0.59)), (W, int(H * 0.67)), (W, H), (0, H),
        ]
        d.polygon(m2, fill=(48, 112, 80))
        # Foreground emerald foothills
        m3 = [
            (0, int(H * 0.88)), (int(W * 0.25), int(H * 0.79)), (int(W * 0.52), int(H * 0.85)),
            (int(W * 0.80), int(H * 0.77)), (W, int(H * 0.84)), (W, H), (0, H),
        ]
        d.polygon(m3, fill=(32, 84, 60))
        # City skyline silhouettes around Taipei 101
        buildings = [
            (0.30, 0.73, 0.06, (90, 110, 124)),
            (0.37, 0.68, 0.07, (76, 96, 112)),
            (0.45, 0.72, 0.06, (86, 106, 122)),
            (0.71, 0.70, 0.07, (80, 100, 116)),
            (0.79, 0.65, 0.08, (70, 90, 106)),
            (0.88, 0.72, 0.07, (90, 110, 124)),
        ]
        for bx, by, bw, col in buildings:
            x0, y0 = int(W * bx), int(H * by)
            x1 = int(W * (bx + bw))
            d.rectangle([x0, y0, x1, H], fill=col)
            for wy in range(y0 + 3 * S, H - 4 * S, 5 * S):
                d.line([(x0 + 2 * S, wy), (x1 - 2 * S, wy)], fill=(182, 204, 216), width=S)

        # Taipei 101 iconic bamboo-tiered skyscraper
        tx = int(W * 0.60)
        d.polygon(
            [(tx - 24 * S, H), (tx + 24 * S, H), (tx + 19 * S, int(H * 0.77)), (tx - 19 * S, int(H * 0.77))],
            fill=(52, 106, 120),
            outline=(32, 68, 82),
            width=S,
        )
        seg_h = int(H * 0.065)
        base_y = int(H * 0.77)
        for i in range(8):
            sy1 = base_y - i * seg_h
            sy0 = sy1 - seg_h
            w_bot = (15.5 - i * 0.45) * S
            w_top = (18.8 - i * 0.45) * S
            pts = [(tx - w_bot, sy1), (tx + w_bot, sy1), (tx + w_top, sy0), (tx - w_top, sy0)]
            d.polygon(pts, fill=(66, 134, 148), outline=(34, 76, 90), width=S)
            d.line([(tx, sy0), (tx, sy1)], fill=(142, 202, 210), width=S)
            d.line([(tx - w_bot * 0.5, sy1), (tx - w_top * 0.5, sy0)], fill=(116, 178, 188), width=S)
            d.line([(tx + w_bot * 0.5, sy1), (tx + w_top * 0.5, sy0)], fill=(116, 178, 188), width=S)
            d.ellipse([tx - 2 * S, sy1 - 2 * S, tx + 2 * S, sy1 + 2 * S], fill=(228, 194, 96))
        top_y = base_y - 8 * seg_h
        d.rectangle([tx - 6 * S, top_y - 8 * S, tx + 6 * S, top_y], fill=(56, 114, 128), outline=(34, 72, 86), width=S)
        d.line([(tx, top_y - 23 * S), (tx, top_y - 8 * S)], fill=(38, 76, 92), width=2 * S)
        d.ellipse([tx - 2 * S, top_y - 24 * S, tx + 2 * S, top_y - 20 * S], fill=(214, 62, 54))

        # Soft clouds drifting in the upper sky (v11: more sky depth).
        for clx, cly, clw, clh in [(0.10, 0.10, 0.13, 0.045), (0.52, 0.06, 0.11, 0.04), (0.78, 0.16, 0.12, 0.04)]:
            cx0, cy0 = int(W * clx), int(H * cly)
            d.ellipse([cx0, cy0, cx0 + int(W * clw), cy0 + int(H * clh)], fill=(238, 242, 246))
            d.ellipse([cx0 + int(W * clw * 0.2), cy0 - int(H * clh * 0.4),
                       cx0 + int(W * clw * 0.75), cy0 + int(H * clh * 0.7)], fill=(238, 242, 246))

        # Warplanes in sky with contrails
        jets = [(0.17, 0.27, 0.96), (0.31, 0.35, 0.86), (0.42, 0.23, 0.78), (0.24, 0.44, 0.72), (0.55, 0.31, 0.68)]
        for jx, jy, jsc in jets:
            cx, cy = W * jx, H * jy
            d.line([(cx - 38 * S * jsc, cy + 5 * S), (cx - 12 * S * jsc, cy + 1 * S)], fill=(244, 248, 252), width=2 * S)
            draw_jet(d, cx, cy, S * jsc, col=(50, 60, 74))

        # Foreground ballot box (bottom-left)
        bx0, by0, bx1, by1 = int(W * 0.06), int(H * 0.67), int(W * 0.28), int(H * 0.96)
        d.rectangle([bx0, by0, bx1, by1], fill=(26, 74, 154), outline=(255, 255, 255), width=2 * S)
        d.rectangle([bx0 - 2 * S, by0 - 4 * S, bx1 + 2 * S, by0 + 2 * S], fill=(18, 48, 108))
        sx = (bx0 + bx1) // 2
        d.polygon(
            [(sx - 9 * S, by0 - 2 * S), (sx + 9 * S, by0 - 2 * S), (sx + 12 * S, by0 - 18 * S), (sx - 6 * S, by0 - 18 * S)],
            fill=(252, 250, 244),
            outline=(160, 156, 148),
            width=S,
        )
        d.ellipse([sx - S, by0 - 13 * S, sx + 5 * S, by0 - 7 * S], outline=CRIMSON, width=2 * S)
        d.rectangle([bx0 + 4 * S, by0 + 11 * S, bx1 - 4 * S, by0 + 24 * S], fill=(248, 250, 254))

        out = im.resize((w, h), Image.Resampling.LANCZOS)
        od = ImageDraw.Draw(out)
        f_vote = fonts.get("bold", 8.5)
        vt = "VOTE"
        vtw = text_w(od, vt, f_vote)
        od.text(((bx0 / S + bx1 / S - vtw) / 2, by0 / S + 13), vt, font=f_vote, fill=NAVY_DARK)
        return out

    elif scene_id == "oman_ship":
        vgrad(d, 0, 0, W, int(H * 0.56), (226, 162, 98), (248, 214, 154))
        d.polygon(
            [(0, int(H * 0.56)), (int(W * 0.24), int(H * 0.41)), (int(W * 0.46), int(H * 0.52)), (int(W * 0.62), int(H * 0.56))],
            fill=(136, 108, 92),
        )
        vgrad(d, 0, int(H * 0.56), W, H, (24, 78, 118), (14, 46, 78))
        for wy in range(int(H * 0.63), H, 7 * S):
            for wx in range(8 * S, W - 12 * S, 28 * S):
                d.line([(wx, wy), (wx + 14 * S, wy)], fill=(86, 142, 178), width=S)
        # Small patrol boat on the left horizon (v11: a second vessel).
        py = int(H * 0.60)
        d.polygon([(int(W * 0.07), py), (int(W * 0.20), py), (int(W * 0.18), py + 6 * S), (int(W * 0.09), py + 6 * S)], fill=(58, 70, 84))
        d.rectangle([int(W * 0.11), py - 6 * S, int(W * 0.16), py], fill=(42, 52, 64))
        d.line([(int(W * 0.135), py - 6 * S), (int(W * 0.135), py - 11 * S)], fill=(42, 52, 64), width=S)
        hy = int(H * 0.68)
        d.polygon(
            [(int(W * 0.34), hy), (int(W * 0.86), hy), (int(W * 0.82), hy + 12 * S), (int(W * 0.37), hy + 12 * S)],
            fill=(40, 48, 60),
        )
        d.line([(int(W * 0.36), hy + 9 * S), (int(W * 0.83), hy + 9 * S)], fill=(184, 54, 46), width=3 * S)
        d.rectangle([int(W * 0.42), hy - 9 * S, int(W * 0.52), hy], fill=(188, 78, 44))
        d.rectangle([int(W * 0.53), hy - 10 * S, int(W * 0.64), hy], fill=(46, 112, 158))
        d.rectangle([int(W * 0.70), hy - 17 * S, int(W * 0.80), hy], fill=(242, 240, 234), outline=(90, 96, 104), width=S)
        d.rectangle([int(W * 0.72), hy - 14 * S, int(W * 0.78), hy - 11 * S], fill=(38, 64, 92))
        ny = int(H * 0.64)
        d.polygon([(int(W * 0.06), ny), (int(W * 0.28), ny), (int(W * 0.25), ny + 7 * S), (int(W * 0.08), ny + 7 * S)], fill=(82, 96, 112))
        d.polygon([(int(W * 0.13), ny), (int(W * 0.20), ny), (int(W * 0.18), ny - 10 * S), (int(W * 0.15), ny - 10 * S)], fill=(96, 110, 126))
        d.polygon([(int(W * 0.25), ny - 2 * S), (int(W * 0.42), hy - 6 * S), (int(W * 0.42), hy + 2 * S)], fill=(250, 232, 152))

    elif scene_id == "ukraine_drones":
        vgrad(d, 0, 0, W, H, (12, 22, 46), (30, 46, 76))
        d.polygon([(int(W * 0.18), H), (int(W * 0.42), 0), (int(W * 0.51), 0)], fill=(48, 76, 118))
        d.polygon([(int(W * 0.78), H), (int(W * 0.44), 0), (int(W * 0.54), 0)], fill=(52, 80, 122))
        for bx, by, br in [(0.48, 0.36, 8), (0.63, 0.30, 6)]:
            cx, cy = int(W * bx), int(H * by)
            d.ellipse([cx - br * S, cy - br * S, cx + br * S, cy + br * S], fill=(246, 138, 42))
            d.ellipse([cx - 3.5 * S, cy - 3.5 * S, cx + 3.5 * S, cy + 3.5 * S], fill=(255, 238, 160))
        for dx, dy in [(0.27, 0.34), (0.37, 0.46), (0.72, 0.40), (0.55, 0.28), (0.83, 0.52)]:
            cx, cy = int(W * dx), int(H * dy)
            d.polygon([(cx + 8 * S, cy + 2 * S), (cx - 7 * S, cy - 6 * S), (cx - 4 * S, cy + 6 * S)], fill=(224, 232, 244))
        d.rectangle([0, int(H * 0.84), W, H], fill=(18, 34, 58))
        blocks = [(0.05, 0.62, 0.09), (0.16, 0.56, 0.08), (0.27, 0.66, 0.10), (0.68, 0.60, 0.09), (0.80, 0.54, 0.10)]
        for bx, by, bw in blocks:
            x0, y0, x1 = int(W * bx), int(H * by), int(W * (bx + bw))
            d.rectangle([x0, y0, x1, int(H * 0.85)], fill=(12, 18, 32))
            d.rectangle([x0 + 3 * S, y0 + 4 * S, x0 + 5 * S, y0 + 6 * S], fill=(242, 198, 92))
            d.rectangle([x0 + 8 * S, y0 + 9 * S, x0 + 10 * S, y0 + 11 * S], fill=(242, 198, 92))
        d.line([(int(W * 0.37), int(H * 0.78)), (int(W * 0.68), int(H * 0.78))], fill=(28, 40, 62), width=2 * S)
        kx, ky = int(W * 0.52), int(H * 0.84)
        d.rectangle([kx - 2 * S, ky - 6 * S, kx + 2 * S, ky + 4 * S], fill=(244, 238, 222))
        d.ellipse([kx - 3 * S, ky - 12 * S, kx + 3 * S, ky - 5 * S], fill=(252, 196, 68))

    elif scene_id == "kunar_blast":
        vgrad(d, 0, 0, W, int(H * 0.68), (214, 202, 184), (236, 224, 204))
        d.polygon(
            [(0, int(H * 0.68)), (int(W * 0.22), int(H * 0.34)), (int(W * 0.45), int(H * 0.54)),
             (int(W * 0.72), int(H * 0.30)), (W, int(H * 0.52)), (W, H), (0, H)],
            fill=(148, 130, 110),
        )
        d.rectangle([0, int(H * 0.70), W, H], fill=(198, 176, 144))
        sx = int(W * 0.60)
        for ox, oy, r, col in [
            (0, -10, 13, (72, 68, 66)), (8, -21, 16, (90, 86, 82)),
            (-6, -27, 14, (110, 104, 100)), (4, -36, 17, (126, 120, 116)),
        ]:
            d.ellipse([sx + (ox - r) * S, int(H * 0.70) + (oy - r) * S, sx + (ox + r) * S, int(H * 0.70) + (oy + r) * S], fill=col)
        d.ellipse([sx - 8 * S, int(H * 0.60), sx + 8 * S, int(H * 0.74)], fill=(238, 118, 38))
        bx0, by0, bx1, by1 = int(W * 0.12), int(H * 0.52), int(W * 0.55), int(H * 0.84)
        d.rectangle([bx0, by0, bx1, by1], fill=(228, 206, 172), outline=(138, 112, 82), width=2 * S)
        d.rectangle([bx0 - 3 * S, by0 - 4 * S, bx1 + 3 * S, by0 + S], fill=(156, 94, 62))
        for wx in range(bx0 + 7 * S, bx1 - 8 * S, 14 * S):
            d.rectangle([wx, by0 + 6 * S, wx + 7 * S, by0 + 15 * S], fill=(64, 78, 92))
        ax0, ay0 = int(W * 0.70), int(H * 0.68)
        d.rectangle([ax0, ay0, ax0 + 30 * S, ay0 + 15 * S], fill=(250, 250, 248), outline=(90, 94, 100), width=S)
        d.rectangle([ax0 + 10 * S, ay0 + 3 * S, ax0 + 14 * S, ay0 + 11 * S], fill=RED)
        d.rectangle([ax0 + 8 * S, ay0 + 5 * S, ax0 + 16 * S, ay0 + 9 * S], fill=RED)
        d.ellipse([ax0 + 4 * S, ay0 + 12 * S, ax0 + 10 * S, ay0 + 18 * S], fill=(36, 38, 42))
        d.ellipse([ax0 + 19 * S, ay0 + 12 * S, ax0 + 25 * S, ay0 + 18 * S], fill=(36, 38, 42))

    elif scene_id == "melbourne_vote":
        vgrad(d, 0, 0, W, int(H * 0.76), (146, 194, 232), (218, 236, 248))
        d.rectangle([0, int(H * 0.76), W, H], fill=(68, 134, 82))
        d.polygon([(int(W * 0.22), H), (int(W * 0.78), H), (int(W * 0.70), int(H * 0.78)), (int(W * 0.30), int(H * 0.78))], fill=(218, 212, 198))
        px0, py0, px1, py1 = int(W * 0.20), int(H * 0.46), int(W * 0.80), int(H * 0.80)
        d.rectangle([px0, py0, px1, py1], fill=(238, 230, 212), outline=(146, 136, 118), width=S)
        for cx in range(px0 + 8 * S, px1 - 6 * S, 12 * S):
            d.rectangle([cx, py0 + 5 * S, cx + 4 * S, py1 - 3 * S], fill=(252, 248, 238), outline=(172, 162, 144), width=S)
        mx = W // 2
        d.ellipse([mx - 17 * S, int(H * 0.28), mx + 17 * S, int(H * 0.54)], fill=(224, 216, 198), outline=(136, 126, 108), width=S)
        d.polygon([(mx - 32 * S, py0 + 4 * S), (mx + 32 * S, py0 + 4 * S), (mx, int(H * 0.30))], fill=(244, 238, 224), outline=(136, 126, 108), width=2 * S)
        d.line([(mx, int(H * 0.14)), (mx, int(H * 0.28))], fill=(60, 64, 72), width=S)
        d.rectangle([mx, int(H * 0.14), mx + 12 * S, int(H * 0.22)], fill=(24, 68, 152))
        # Blue Coalition ballot box in foreground right
        vx0, vy0 = int(W * 0.78), int(H * 0.62)
        d.rectangle([vx0, vy0, vx0 + 26 * S, int(H * 0.94)], fill=(26, 78, 164), outline=(255, 255, 255), width=S)
        d.rectangle([vx0 + 6 * S, vy0 - 8 * S, vx0 + 20 * S, vy0], fill=(252, 250, 244), outline=(150, 146, 138), width=S)

    elif scene_id == "macys_parade":
        vgrad(d, 0, 0, W, H, (136, 192, 236), (212, 234, 248))
        for bx0, bx1, by0, col in [
            (0, int(W * 0.20), int(H * 0.22), (168, 134, 108)),
            (int(W * 0.16), int(W * 0.28), int(H * 0.32), (192, 168, 142)),
            (int(W * 0.72), int(W * 0.84), int(H * 0.30), (186, 164, 140)),
            (int(W * 0.80), W, int(H * 0.20), (156, 126, 104)),
        ]:
            d.rectangle([bx0, by0, bx1, H], fill=col, outline=(112, 92, 76), width=S)
        d.polygon([(int(W * 0.22), H), (int(W * 0.78), H), (int(W * 0.62), int(H * 0.76)), (int(W * 0.38), int(H * 0.76))], fill=(84, 90, 100))
        d.line([(W // 2, int(H * 0.78)), (W // 2, H)], fill=(242, 204, 78), width=2 * S)
        balloons = [
            (0.38, 0.44, 17, 13, (226, 50, 50)),
            (0.53, 0.36, 19, 14, (246, 192, 42)),
            (0.66, 0.46, 15, 11, (38, 156, 94)),
        ]
        for bx, by, rx, ry, col in balloons:
            cx, cy = int(W * bx), int(H * by)
            d.line([(cx - 4 * S, cy + ry * S), (cx - 8 * S, int(H * 0.88))], fill=(236, 240, 246), width=S)
            d.line([(cx + 4 * S, cy + ry * S), (cx + 6 * S, int(H * 0.88))], fill=(236, 240, 246), width=S)
            d.ellipse([cx - rx * S, cy - ry * S, cx + rx * S, cy + ry * S], fill=col, outline=(255, 255, 255), width=S)
            d.ellipse([cx - (rx - 5) * S, cy - (ry - 3) * S, cx - (rx - 10) * S, cy - (ry - 7) * S], fill=(255, 244, 232))
        for cx, cy, cc in [(0.32, 0.62, RED), (0.45, 0.66, BLUE), (0.58, 0.60, GOLD), (0.64, 0.68, CRIMSON)]:
            d.rectangle([int(W * cx), int(H * cy), int(W * cx) + 3 * S, int(H * cy) + 3 * S], fill=cc)

    elif scene_id == "la_quake":
        vgrad(d, 0, 0, W, int(H * 0.72), (232, 150, 106), (248, 212, 164))
        d.rectangle([0, int(H * 0.72), W, H], fill=(74, 80, 90))
        ax = int(W * 0.34)
        ay = int(H * 0.74)
        d.arc([ax - 34 * S, ay - 22 * S, ax + 34 * S, ay + 18 * S], 180, 360, fill=(248, 246, 242), width=3 * S)
        d.arc([ax - 24 * S, ay - 26 * S, ax + 24 * S, ay + 18 * S], 180, 360, fill=(248, 246, 242), width=3 * S)
        d.rectangle([ax - 14 * S, ay - 12 * S, ax + 14 * S, ay - 5 * S], fill=(56, 118, 156), outline=(248, 246, 242), width=S)
        tx = int(W * 0.16)
        d.polygon([(tx - 4 * S, ay), (tx + 4 * S, ay), (tx + 2 * S, int(H * 0.38)), (tx - 2 * S, int(H * 0.38))], fill=(226, 224, 218))
        d.polygon([(tx - 8 * S, int(H * 0.38)), (tx + 8 * S, int(H * 0.38)), (tx + 6 * S, int(H * 0.30)), (tx - 6 * S, int(H * 0.30))], fill=(44, 78, 108))
        jx, jy = int(W * 0.70), int(H * 0.40)
        d.line([(int(W * 0.48), int(H * 0.64)), (jx - 10 * S, jy + 6 * S)], fill=(255, 242, 218), width=2 * S)
        d.polygon(
            [(jx + 22 * S, jy - 10 * S), (jx - 14 * S, jy + 8 * S), (jx - 18 * S, jy + 4 * S), (jx + 18 * S, jy - 14 * S)],
            fill=(248, 250, 252),
            outline=(34, 62, 114),
            width=S,
        )
        d.polygon([(jx - 12 * S, jy + 4 * S), (jx - 20 * S, jy - 6 * S), (jx - 15 * S, jy + 7 * S)], fill=CRIMSON)
        d.polygon([(jx + 2 * S, jy - 2 * S), (jx - 8 * S, jy + 14 * S), (jx - 2 * S, jy + 12 * S)], fill=(34, 62, 114))
        pts = [
            (0, int(H * 0.86)), (int(W * 0.32), int(H * 0.86)), (int(W * 0.37), int(H * 0.74)),
            (int(W * 0.42), int(H * 0.95)), (int(W * 0.47), int(H * 0.66)), (int(W * 0.52), int(H * 0.96)),
            (int(W * 0.57), int(H * 0.76)), (int(W * 0.62), int(H * 0.89)), (W, int(H * 0.86)),
        ]
        d.line(pts, fill=(238, 48, 48), width=2 * S)

    elif scene_id == "israel_pm":
        vgrad(d, 0, 0, W, int(H * 0.78), (182, 210, 236), (238, 228, 206))
        d.rectangle([0, int(H * 0.78), W, H], fill=(198, 184, 156))
        d.rectangle([int(W * 0.06), int(H * 0.58), int(W * 0.34), int(H * 0.78)], fill=(224, 206, 172), outline=(168, 148, 116), width=S)
        d.ellipse([int(W * 0.14), int(H * 0.44), int(W * 0.28), int(H * 0.64)], fill=(226, 184, 78), outline=(168, 134, 46), width=S)
        kx0, ky0, kx1, ky1 = int(W * 0.38), int(H * 0.44), int(W * 0.90), int(H * 0.80)
        d.rectangle([kx0, ky0, kx1, ky1], fill=(242, 234, 216), outline=(152, 140, 118), width=2 * S)
        d.rectangle([kx0 - 3 * S, ky0 - 4 * S, kx1 + 3 * S, ky0 + 2 * S], fill=(222, 210, 186))
        for cx in range(kx0 + 7 * S, kx1 - 5 * S, 11 * S):
            d.rectangle([cx, ky0 + 3 * S, cx + 4 * S, ky1], fill=(208, 196, 172))
        # Two podiums & rotation arc symbolizing unity PM turn offer
        for px in (int(W * 0.52), int(W * 0.76)):
            d.ellipse([px - 4 * S, int(H * 0.62), px + 4 * S, int(H * 0.70)], fill=NAVY_DARK)
            d.rectangle([px - 6 * S, int(H * 0.70), px + 6 * S, int(H * 0.92)], fill=(122, 92, 64), outline=(248, 244, 236), width=S)
        d.arc([int(W * 0.55), int(H * 0.54), int(W * 0.73), int(H * 0.72)], 195, 345, fill=CRIMSON, width=2 * S)
        fx = int(W * 0.64)
        d.line([(fx, int(H * 0.22)), (fx, ky0 - 4 * S)], fill=(70, 76, 86), width=S)
        d.rectangle([fx, int(H * 0.22), fx + 16 * S, int(H * 0.34)], fill=(252, 252, 252), outline=(34, 88, 178), width=S)
        d.line([(fx + S, int(H * 0.25)), (fx + 15 * S, int(H * 0.25))], fill=(34, 88, 178), width=2 * S)
        d.line([(fx + S, int(H * 0.31)), (fx + 15 * S, int(H * 0.31))], fill=(34, 88, 178), width=2 * S)

    elif scene_id == "gaza_msf":
        vgrad(d, 0, 0, W, int(H * 0.72), (192, 198, 208), (226, 224, 218))
        for bx, by, bw in [(0.06, 0.48, 0.10), (0.18, 0.54, 0.09), (0.76, 0.46, 0.11), (0.88, 0.54, 0.08)]:
            d.rectangle([int(W * bx), int(H * by), int(W * (bx + bw)), int(H * 0.76)], fill=(154, 152, 148))
        d.rectangle([0, int(H * 0.76), W, H], fill=(208, 196, 176))
        cx0, cy0, cx1, cy1 = int(W * 0.26), int(H * 0.40), int(W * 0.74), int(H * 0.84)
        d.rectangle([cx0, cy0, cx1, cy1], fill=(252, 250, 246), outline=(136, 132, 126), width=2 * S)
        d.rectangle([cx0, cy0, cx1, cy0 + 6 * S], fill=RED)
        mx, my = (cx0 + cx1) // 2, cy0 + 18 * S
        d.rectangle([mx - 3 * S, my - 9 * S, mx + 3 * S, my + 9 * S], fill=RED)
        d.rectangle([mx - 9 * S, my - 3 * S, mx + 9 * S, my + 3 * S], fill=RED)
        d.rectangle([cx0 + 8 * S, cy0 + 12 * S, cx0 + 18 * S, cy0 + 24 * S], fill=(116, 148, 172))
        d.rectangle([cx1 - 18 * S, cy0 + 12 * S, cx1 - 8 * S, cy0 + 24 * S], fill=(116, 148, 172))
        d.line([(int(W * 0.14), int(H * 0.88)), (int(W * 0.86), int(H * 0.88))], fill=(238, 186, 36), width=3 * S)

    elif scene_id == "falklands_oil":
        vgrad(d, 0, 0, W, int(H * 0.58), (150, 184, 214), (208, 224, 238))
        d.polygon([(int(W * 0.64), int(H * 0.58)), (int(W * 0.80), int(H * 0.46)), (W, int(H * 0.54)), (W, int(H * 0.58))], fill=(112, 128, 118))
        vgrad(d, 0, int(H * 0.58), W, H, (28, 76, 118), (16, 48, 82))
        for wy in range(int(H * 0.66), H, 7 * S):
            for wx in range(10 * S, W - 14 * S, 26 * S):
                d.line([(wx, wy), (wx + 12 * S, wy)], fill=(124, 168, 202), width=S)
        rx = int(W * 0.42)
        ry = int(H * 0.62)
        d.rectangle([rx - 22 * S, ry - 12 * S, rx - 16 * S, ry + 6 * S], fill=(72, 82, 94))
        d.rectangle([rx + 16 * S, ry - 12 * S, rx + 22 * S, ry + 6 * S], fill=(72, 82, 94))
        d.rectangle([rx - 28 * S, ry - 18 * S, rx + 28 * S, ry - 11 * S], fill=(228, 152, 42), outline=(54, 62, 72), width=S)
        d.polygon([(rx - 8 * S, ry - 18 * S), (rx + 8 * S, ry - 18 * S), (rx + 3 * S, int(H * 0.16)), (rx - 3 * S, int(H * 0.16))], outline=(54, 62, 72), width=2 * S)
        d.line([(rx - 6 * S, ry - 26 * S), (rx + 6 * S, ry - 34 * S)], fill=(54, 62, 72), width=S)
        d.line([(rx + 6 * S, ry - 26 * S), (rx - 6 * S, ry - 34 * S)], fill=(54, 62, 72), width=S)
        d.line([(rx + 26 * S, ry - 16 * S), (rx + 42 * S, ry - 28 * S)], fill=(72, 82, 94), width=2 * S)
        d.ellipse([rx + 40 * S, ry - 35 * S, rx + 47 * S, ry - 26 * S], fill=(248, 132, 34))
        # Support vessel on right
        sx = int(W * 0.74)
        sy = int(H * 0.74)
        d.polygon([(sx - 16 * S, sy), (sx + 16 * S, sy), (sx + 13 * S, sy + 6 * S), (sx - 13 * S, sy + 6 * S)], fill=(196, 62, 48))
        d.rectangle([sx - 8 * S, sy - 6 * S, sx + 2 * S, sy], fill=(246, 246, 244))

    elif scene_id == "canary_boat":
        vgrad(d, 0, 0, W, int(H * 0.54), (34, 54, 92), (96, 118, 156))
        d.polygon([(int(W * 0.68), int(H * 0.54)), (int(W * 0.84), int(H * 0.34)), (W, int(H * 0.50)), (W, int(H * 0.54))], fill=(46, 54, 74))
        vgrad(d, 0, int(H * 0.54), W, H, (18, 48, 88), (10, 28, 56))
        d.polygon([(0, int(H * 0.46)), (int(W * 0.58), int(H * 0.64)), (int(W * 0.48), int(H * 0.86))], fill=(78, 116, 158))
        bx, by = int(W * 0.50), int(H * 0.68)
        d.polygon(
            [(bx - 25 * S, by - 4 * S), (bx + 27 * S, by - 8 * S), (bx + 19 * S, by + 6 * S), (bx - 19 * S, by + 7 * S)],
            fill=(142, 86, 46),
            outline=(236, 232, 224),
            width=S,
        )
        for ox in [-12, -5, 2, 9, 15]:
            d.ellipse([bx + ox * S, by - 13 * S, bx + (ox + 5) * S, by - 7 * S], fill=(24, 30, 42))
        d.arc([bx - 36 * S, by, bx + 36 * S, by + 18 * S], 190, 350, fill=(214, 232, 246), width=2 * S)

    elif scene_id == "hera_asteroid":
        vgrad(d, 0, 0, W, H, (8, 12, 26), (18, 26, 48))
        stars = [
            (0.08, 0.22), (0.16, 0.74), (0.24, 0.36), (0.35, 0.18), (0.44, 0.82),
            (0.56, 0.20), (0.78, 0.24), (0.88, 0.76), (0.92, 0.38), (0.64, 0.84),
        ]
        for sx, sy in stars:
            px, py = int(W * sx), int(H * sy)
            d.ellipse([px - S, py - S, px + S, py + S], fill=(228, 236, 252))
        d.arc([int(W * 0.16), int(H * 0.22), int(W * 0.94), int(H * 0.96)], 150, 340, fill=(84, 148, 214), width=2 * S)
        ax, ay = int(W * 0.64), int(H * 0.58)
        d.ellipse([ax - 25 * S, ay - 20 * S, ax + 25 * S, ay + 20 * S], fill=(138, 128, 116), outline=(188, 178, 164), width=S)
        d.ellipse([ax - 21 * S, ay - 10 * S, ax - 3 * S, ay + 8 * S], fill=(76, 70, 64), outline=(210, 198, 180), width=2 * S)
        d.ellipse([ax + 4 * S, ay - 8 * S, ax + 12 * S, ay - 1 * S], fill=(108, 100, 90))
        hx, hy = int(W * 0.28), int(H * 0.50)
        d.polygon([(hx + 8 * S, hy), (ax - 12 * S, ay - 10 * S), (ax - 12 * S, ay + 8 * S)], fill=(44, 88, 128))
        d.rectangle([hx - 20 * S, hy - 4 * S, hx - 6 * S, hy + 4 * S], fill=(38, 108, 196), outline=(176, 214, 248), width=S)
        d.rectangle([hx + 6 * S, hy - 4 * S, hx + 20 * S, hy + 4 * S], fill=(38, 108, 196), outline=(176, 214, 248), width=S)
        d.rectangle([hx - 6 * S, hy - 6 * S, hx + 6 * S, hy + 6 * S], fill=(228, 184, 68), outline=(255, 236, 168), width=S)

    elif scene_id == "russia_sub":
        vgrad(d, 0, 0, W, int(H * 0.56), (164, 182, 200), (214, 224, 234))
        d.polygon(
            [(0, int(H * 0.56)), (int(W * 0.20), int(H * 0.38)), (int(W * 0.44), int(H * 0.50)),
             (int(W * 0.74), int(H * 0.36)), (W, int(H * 0.48)), (W, int(H * 0.56))],
            fill=(232, 238, 244),
            outline=(142, 156, 174),
            width=S,
        )
        # Shipyard gantry crane silhouette on snowy shore
        d.line([(int(W * 0.70), int(H * 0.54)), (int(W * 0.73), int(H * 0.32)), (int(W * 0.82), int(H * 0.32))], fill=(108, 120, 136), width=S)
        vgrad(d, 0, int(H * 0.56), W, H, (26, 52, 78), (14, 30, 52))
        sy = int(H * 0.70)
        d.ellipse([int(W * 0.12), sy - 7 * S, int(W * 0.88), sy + 9 * S], fill=(22, 26, 34), outline=(72, 82, 96), width=S)
        sx = int(W * 0.44)
        d.polygon([(sx - 10 * S, sy - 5 * S), (sx + 12 * S, sy - 5 * S), (sx + 9 * S, sy - 19 * S), (sx - 6 * S, sy - 19 * S)], fill=(22, 26, 34))
        d.line([(sx - 12 * S, sy - 12 * S), (sx + 14 * S, sy - 12 * S)], fill=(86, 96, 112), width=2 * S)
        d.line([(sx + 2 * S, sy - 27 * S), (sx + 2 * S, sy - 19 * S)], fill=(90, 98, 110), width=S)
        d.rectangle([sx + 2 * S, sy - 27 * S, sx + 11 * S, sy - 25 * S], fill=(250, 250, 250))
        d.rectangle([sx + 2 * S, sy - 25 * S, sx + 11 * S, sy - 23 * S], fill=(28, 78, 178))
        d.rectangle([sx + 2 * S, sy - 23 * S, sx + 11 * S, sy - 21 * S], fill=(204, 38, 38))
        d.polygon([(int(W * 0.82), sy - 4 * S), (int(W * 0.87), sy - 14 * S), (int(W * 0.88), sy)], fill=(22, 26, 34))
        d.line([(int(W * 0.10), sy + 4 * S), (int(W * 0.90), sy + 4 * S)], fill=(224, 238, 248), width=2 * S)

    return im.resize((w, h), Image.Resampling.LANCZOS)


def render_world_map(w: int, h: int, fonts: FontBank, S: int = 3) -> Image.Image:
    """Render deterministic equirectangular world map with numbered pins 1-13."""
    W, H = w * S, h * S
    im = Image.new("RGB", (W, H), (202, 224, 240))
    d = ImageDraw.Draw(im)
    vgrad(d, 0, 0, W, H, (196, 220, 238), (216, 232, 244))

    lon_min, lon_max = -168.0, 178.0
    lat_min, lat_max = -58.0, 76.0

    def proj(lon: float, lat: float):
        x = (lon - lon_min) / (lon_max - lon_min) * W
        y = (lat_max - lat) / (lat_max - lat_min) * H
        return (x, y)

    for lat in (-30, 0, 30, 60):
        _, gy = proj(0, lat)
        d.line([(0, gy), (W, gy)], fill=(180, 206, 226), width=S)
    for lon in (-120, -60, 0, 60, 120):
        gx, _ = proj(lon, 0)
        d.line([(gx, 0), (gx, H)], fill=(180, 206, 226), width=S)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(192, 188, 170), outline=(134, 130, 114), width=S)

    base = im.resize((w, h), Image.Resampling.LANCZOS)

    pin_hi = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pin_hi)

    nudges = {
        8: (6, -6),    # Jerusalem
        9: (-7, 6),    # Gaza City
        3: (-3, -4),   # Dnipro
        2: (4, 3),     # Gulf of Oman
        4: (5, -2),    # Kunar
    }

    pin_positions_1x = []
    for c in PICTURE_CARDS:
        if c["lat"] is None or c["lon"] is None:
            continue
        ax, ay = proj(c["lon"], c["lat"])
        ox, oy = nudges.get(c["num"], (0, 0))
        px, py = ax + ox * S, ay + oy * S
        if (ox, oy) != (0, 0):
            pd.line([(ax, ay), (px, py)], fill=(22, 32, 52, 225), width=S)
            pd.ellipse([ax - 2 * S, ay - 2 * S, ax + 2 * S, ay + 2 * S], fill=(185, 28, 28, 255))
        r = 7 * S
        col = CRIMSON if c["num"] == 1 else NAVY_DARK
        if c["num"] in (2, 4, 7, 9):
            col = (176, 36, 36)
        elif c["num"] in (3, 5, 6, 8, 10, 11, 13):
            col = (24, 68, 148)
        pd.ellipse([px - (r + S), py - (r + S), px + (r + S), py + (r + S)], fill=(255, 255, 255, 248))
        pd.ellipse([px - r, py - r, px + r, py + r], fill=col + (255,))
        pin_positions_1x.append((c["num"], px / S, py / S))

    # Pin 12 Dimorphos corner chip: "12 · space"
    chip_w, chip_h = 64 * S, 16 * S
    cx0, cy0 = 5 * S, 5 * S
    pd.rounded_rectangle(
        [cx0, cy0, cx0 + chip_w, cy0 + chip_h],
        radius=8 * S,
        fill=(18, 28, 48, 244),
        outline=(255, 255, 255, 235),
        width=S,
    )

    pin_lo = pin_hi.resize((w, h), Image.Resampling.LANCZOS)
    base_rgba = base.convert("RGBA")
    base_rgba.alpha_composite(pin_lo)
    out = base_rgba.convert("RGB")
    od = ImageDraw.Draw(out)

    f_pin = fonts.get("bold", 8.2)
    for num, px, py in pin_positions_1x:
        label = str(num)
        tw = text_w(od, label, f_pin)
        nb = f_pin.getbbox(label)
        od.text((px - tw / 2, py - (nb[3] - nb[1]) / 2 - nb[1]), label, font=f_pin, fill=(255, 255, 255))

    f_chip = fonts.get("bold", 8)
    chip_txt = "12 · space"
    tw = text_w(od, chip_txt, f_chip)
    od.text((5 + (64 - tw) / 2, 8), chip_txt, font=f_chip, fill=(255, 255, 255))
    od.rectangle([0, 0, w - 1, h - 1], outline=CARD_BORDER, width=1)
    return out


def paste_rounded_top(canvas: Image.Image, strip: Image.Image, x0: int, y0: int, radius: int = 5):
    w, h = strip.size
    S = 3
    mask_hi = Image.new("L", (w * S, (h + radius) * S), 0)
    md = ImageDraw.Draw(mask_hi)
    md.rounded_rectangle([0, 0, w * S - 1, (h + radius) * S - 1], radius=radius * S, fill=255)
    mask = mask_hi.crop((0, 0, w * S, h * S)).resize((w, h), Image.Resampling.LANCZOS)
    canvas.paste(strip, (x0, y0), mask)


def draw_pill(
    canvas: Image.Image,
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    bg_col,
    fg_col=(255, 255, 255),
    pad_x: int = 6,
    h: int = 13,
    radius: int = 6,
    border_col=None,
) -> int:
    tw = text_w(draw, text, font)
    pw = int(math.ceil(tw + 2 * pad_x))
    x0, y0 = int(round(x)), int(round(y))
    aa_round_rect(canvas, x0, y0, pw, h, radius, bg_col, border_col=border_col)
    bbox = font.getbbox(text)
    th = bbox[3] - bbox[1]
    ty = y0 + (h - th) / 2 - bbox[1]
    draw.text((x0 + (pw - tw) / 2, ty), text, font=font, fill=fg_col)
    return pw


def draw_scene_overlays(
    canvas: Image.Image,
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    w: int,
    num: int,
    loc: str,
    tag: str,
    fonts: FontBank,
):
    f_chip = fonts.get("bold", 9.5)
    loc_w = int(math.ceil(text_w(draw, loc, f_chip)))
    pill_x = x0 + 5
    pill_y = y0 + 5
    pill_h = 18
    total_loc_w = 18 + 2 + loc_w + 6
    aa_round_rect(canvas, pill_x, pill_y, total_loc_w, pill_h, 7, NAVY_DARK, border_col=(255, 255, 255))
    aa_circle(canvas, pill_x, pill_y, pill_h, RED, border_col=(255, 255, 255))

    n_str = str(num)
    nw = text_w(draw, n_str, f_chip)
    nb = f_chip.getbbox(n_str)
    draw.text(
        (pill_x + (pill_h - nw) / 2, pill_y + (pill_h - (nb[3] - nb[1])) / 2 - nb[1]),
        n_str,
        font=f_chip,
        fill=(255, 255, 255),
    )
    lb = f_chip.getbbox(loc)
    draw.text(
        (pill_x + 20, pill_y + (pill_h - (lb[3] - lb[1])) / 2 - lb[1]),
        loc,
        font=f_chip,
        fill=(255, 255, 255),
    )

    tag_col = CRIMSON if any(k in tag for k in ("DEAD", "DRONES", "M5.0", "WARPLANES")) else NAVY_DARK
    tw = int(math.ceil(text_w(draw, tag, f_chip))) + 12
    tx = x0 + w - 5 - tw
    draw_pill(canvas, draw, tx, pill_y, tag, f_chip, tag_col, (255, 255, 255), pad_x=6, h=pill_h, radius=7, border_col=(255, 255, 255))


def fit_text(draw, fonts, style, text, max_w, sizes, max_lines, prefer_two=False):
    """Pick the largest size from `sizes` whose wrapped text fits within `max_lines`.

    Falls back to the smallest size when nothing fits; the caller asserts the
    final line count, so a fallback still fails loudly instead of overflowing.
    """
    for size in sizes:
        font = fonts.get(style, size)
        lines = wrap_balanced(draw, text, font, max_w, prefer_two=prefer_two)
        if len(lines) <= max_lines:
            return size, font, lines
    font = fonts.get(style, sizes[-1])
    return sizes[-1], font, wrap_balanced(draw, text, font, max_w, prefer_two=prefer_two)


def draw_waffle_grid(draw, x0, y, width, colors, cols, cell_h, gap_x, gap_y):
    """Draw a waffle grid: `colors` laid left-to-right, top-to-bottom, `cols` per row.

    Returns the total height the grid occupies, so the caller can advance past it.
    """
    rows = (len(colors) + cols - 1) // cols
    cell_w = (width - (cols - 1) * gap_x) / cols
    for i, col in enumerate(colors):
        r, c = divmod(i, cols)
        sx = int(round(x0 + c * (cell_w + gap_x)))
        sx2 = int(round(x0 + c * (cell_w + gap_x) + cell_w)) - 1
        sy = y + r * (cell_h + gap_y)
        draw.rectangle([sx, sy, sx2, sy + cell_h - 1], fill=col)
    return rows * cell_h + (rows - 1) * gap_y


def pick_card_sizes(draw, fonts, text_w_max):
    """Choose the card type sizes: the biggest that fits every card's text.

    Headline must fit in 2 lines, deck in 2 lines, WHY IT MATTERS on one line,
    for all 12 picture cards. Returns (head_size, deck_size, why_bold, why_reg).
    """
    head_size = 13
    for size in (15, 14.5, 14, 13.5, 13):
        f = fonts.get("bold", size)
        if all(len(wrap_balanced(draw, c["headline"], f, text_w_max, prefer_two=True)) <= 2
               for c in PICTURE_CARDS[1:]):
            head_size = size
            break
    deck_size = 8.8
    for size in (10, 9.6, 9.2, 8.8):
        f = fonts.get("reg", size)
        if all(len(wrap_balanced(draw, c["deck"], f, text_w_max, prefer_two=True)) <= 2
               for c in PICTURE_CARDS[1:]):
            deck_size = size
            break
    why_b, why_r = 8, 8.2
    for b, r in ((8.8, 9.0), (8.5, 8.7), (8.2, 8.4), (8, 8.2)):
        fb = fonts.get("bold", b)
        fr = fonts.get("reg", r)
        lead_w = text_w(draw, "WHY IT MATTERS ", fb)
        if all(lead_w + text_w(draw, c["why"], fr) <= text_w_max for c in PICTURE_CARDS[1:]):
            why_b, why_r = b, r
            break
    return head_size, deck_size, why_b, why_r


def generate_newspaper() -> Path:
    fonts = FontBank()
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(img)

    # ------------------------------------------------------------------
    # 1. TOP STRIP (y = 0 .. 19)
    # ------------------------------------------------------------------
    draw.rectangle([0, 0, WIDTH, 19], fill=NAVY_DARK)
    f_top_l = fonts.get("bold", 9.5)
    f_top_r = fonts.get("bold", 9)
    draw.text((MX, 4), TOP_LEFT, font=f_top_l, fill=CREAM_TEXT)
    tr_w = text_w(draw, TOP_RIGHT, f_top_r)
    draw.text((WIDTH - MX - tr_w, 4.5), TOP_RIGHT, font=f_top_r, fill=GOLD)

    # ------------------------------------------------------------------
    # 2. TITLE + LEDE (y = 20 .. 76)
    # ------------------------------------------------------------------
    f_title = fonts.get("bold", 38)
    tw = text_w(draw, TITLE_TEXT, f_title)
    draw.text(((WIDTH - tw) / 2, 19), TITLE_TEXT, font=f_title, fill=NAVY_DARK)

    f_lede = fonts.get("italic", 11.5)
    lw = text_w(draw, LEDE_TEXT, f_lede)
    assert lw <= CONTENT_W, f"Lede width {lw} exceeds {CONTENT_W}"
    draw.text(((WIDTH - lw) / 2, 59), LEDE_TEXT, font=f_lede, fill=CRIMSON)

    # ------------------------------------------------------------------
    # 3. NUMBERS TICKER STRIP (y = 77 .. 117)
    # ------------------------------------------------------------------
    tk_y0, tk_y1 = 77, 109
    draw.rectangle([MX, tk_y0, WIDTH - MX, tk_y1], fill=CARD_BG)
    draw.line([(MX, tk_y0), (WIDTH - MX, tk_y0)], fill=RULE_DARK, width=1)
    draw.line([(MX, tk_y1), (WIDTH - MX, tk_y1)], fill=RULE_DARK, width=1)

    f_tk_num = fonts.get("bold", 19)
    f_tk_lbl = fonts.get("bold", 8.8)
    cell_edges = [MX + round(i * CONTENT_W / 6) for i in range(7)]
    for idx, (num_txt, lbl_txt, ncol) in enumerate(TICKER_ITEMS):
        cx0, cx1 = cell_edges[idx], cell_edges[idx + 1]
        if idx > 0:
            draw.line([(cx0, tk_y0 + 4), (cx0, tk_y1 - 4)], fill=RULE_LIGHT, width=1)
        px = cx0 + 7
        draw.text((px, tk_y0 + 1), num_txt, font=f_tk_num, fill=ncol)
        lw_cell = text_w(draw, lbl_txt, f_tk_lbl)
        assert lw_cell <= (cx1 - cx0 - 9), f"Ticker label overflow: {lbl_txt} ({lw_cell})"
        draw.text((px, tk_y0 + 20), lbl_txt, font=f_tk_lbl, fill=INK)

    # ------------------------------------------------------------------
    # 4. REGION PILLS ROW + UTC TIMELINE STRIP (y = 121 .. 158)
    # ------------------------------------------------------------------
    f_pill = fonts.get("bold", 8.4)
    pill_gap = 5
    pill_pad_x = 8
    pill_widths = [int(math.ceil(text_w(draw, label, f_pill) + 2 * pill_pad_x)) for label, _ in REGION_PILLS]
    total_pills_w = sum(pill_widths) + pill_gap * (len(REGION_PILLS) - 1)
    assert total_pills_w <= CONTENT_W, f"Region pills width {total_pills_w} > {CONTENT_W}"
    px = (WIDTH - total_pills_w) / 2
    for (label, col), pw in zip(REGION_PILLS, pill_widths):
        draw_pill(img, draw, px, 113, label, f_pill, col, (255, 255, 255), pad_x=pill_pad_x, h=15, radius=8)
        px += pw + pill_gap

    # UTC strip
    utc_y0, utc_y1 = 131, 146
    aa_round_rect(img, MX, utc_y0, CONTENT_W, utc_y1 - utc_y0, 3, UTC_BAR_BG)
    f_utc_b = fonts.get("bold", 8.4)
    f_utc_r = fonts.get("reg", 8.4)
    ux = MX + 8
    hdr = "SATURDAY IN UTC"
    draw.text((ux, utc_y0 + 3), hdr, font=f_utc_b, fill=GOLD)
    ux += text_w(draw, hdr, f_utc_b) + 7
    draw.line([(ux, utc_y0 + 2), (ux, utc_y1 - 2)], fill=(96, 110, 134), width=1)
    ux += 7

    sep = "·"
    item_widths = [text_w(draw, tz, f_utc_b) + 3 + text_w(draw, ev, f_utc_r) for tz, ev in UTC_ITEMS]
    rem_w = (WIDTH - MX - 8) - ux
    step_gap = (rem_w - sum(item_widths)) / (len(UTC_ITEMS) - 1)
    assert step_gap >= 5, f"UTC bar too tight: gap={step_gap}"
    sw = text_w(draw, sep, f_utc_b)
    for i, (tz, ev) in enumerate(UTC_ITEMS):
        draw.text((ux, utc_y0 + 3), tz, font=f_utc_b, fill=GOLD)
        ux += text_w(draw, tz, f_utc_b) + 3
        draw.text((ux, utc_y0 + 3), ev, font=f_utc_r, fill=CREAM_TEXT)
        ux += text_w(draw, ev, f_utc_r)
        if i < len(UTC_ITEMS) - 1:
            draw.text((ux + (step_gap - sw) / 2, utc_y0 + 3), sep, font=f_utc_b, fill=(142, 156, 178))
            ux += step_gap

    # ------------------------------------------------------------------
    # 5. HERO ROW (y = 162 .. 356, height = 194) — v11: back to the v5
    #    side-by-side hero (illustration left, editorial right), which
    #    scored best (0.983928); the v6/v10 full-width hero scored lower.
    #    Hero Card 1 (600px, 60%) + Map Card (392px, ~40%)
    # ------------------------------------------------------------------
    hero_y0, hero_y1 = 162, 356
    hero_x0, hero_x1 = MX, MX + 600
    map_x0, map_x1 = hero_x1 + 8, WIDTH - MX  # 620 .. 1012 (392px)

    aa_round_rect(img, hero_x0, hero_y0, hero_x1 - hero_x0, hero_y1 - hero_y0, 5, CARD_BG, border_col=CARD_BORDER)
    aa_round_rect(img, map_x0, hero_y0, map_x1 - map_x0, hero_y1 - hero_y0, 5, CARD_BG, border_col=CARD_BORDER)

    # Hero picture: Taipei scene on the left (266 x 161), stat banner below.
    hero_card = PICTURE_CARDS[0]
    ill_x0, ill_y0 = hero_x0 + 6, hero_y0 + 6
    ill_w, ill_total_h = 266, 182
    banner_h = 21
    scene_h = ill_total_h - banner_h
    taipei_img = render_scene("taipei", ill_w, scene_h, fonts)
    img.paste(taipei_img, (ill_x0, ill_y0))
    draw_scene_overlays(img, draw, ill_x0, ill_y0, ill_w, 1, hero_card["loc"], hero_card["tag"], fonts)

    # Stat banner "53.7% IN TAIPEI" across bottom edge of illustration
    by0 = ill_y0 + scene_h
    draw.rectangle([ill_x0, by0, ill_x0 + ill_w, by0 + banner_h], fill=NAVY_DARK)
    draw.rectangle([ill_x0, by0, ill_x0 + 5, by0 + banner_h], fill=CRIMSON)
    f_stat = fonts.get("bold", 11.5)
    stat_txt = "53.7% IN TAIPEI"
    stw = text_w(draw, stat_txt, f_stat)
    draw.text((ill_x0 + (ill_w - stw) / 2, by0 + 4), stat_txt, font=f_stat, fill=(255, 255, 255))
    draw.rectangle([ill_x0, ill_y0, ill_x0 + ill_w - 1, ill_y0 + ill_total_h - 1], outline=CARD_BORDER, width=1)

    # Right editorial & election data visual column inside Hero Card
    rx0 = ill_x0 + ill_w + 10  # 294
    rx1 = hero_x1 - 8          # 604
    rw = rx1 - rx0             # 310
    cy = hero_y0 + 5

    f_hkick = fonts.get("bold", 8.8)
    draw.text((rx0, cy), hero_card["kicker"], font=f_hkick, fill=hero_card["kicker_col"])
    cy += 12

    f_hhead = fonts.get("bold", 16.5)
    h_lines = wrap_balanced(draw, hero_card["headline"], f_hhead, rw, prefer_two=True)
    assert len(h_lines) <= 2, f"Hero headline wrapped to {len(h_lines)} lines"
    for hl in h_lines:
        draw.text((rx0, cy), hl, font=f_hhead, fill=INK)
        cy += 17.5
    cy = int(round(cy)) + 3

    # Election Data Visual: Waffle of 22 squares in 2 rows of 11 + legend + vote-share bar
    f_wlbl = fonts.get("bold", 8.2)
    draw.text((rx0, cy), "22 CITIES AND COUNTIES — UNOFFICIAL COUNT", font=f_wlbl, fill=NAVY_DARK)
    cy += 11

    # 22 squares in 2 rows of 11 (KMT 11 blue, Indep 1 grey, DPP 10 green)
    sq_cols = [KMT_BLUE] * 11 + [INDEP_GREY] * 1 + [DPP_GREEN] * 10
    sq_w, sq_h, sq_gx, sq_gy = 15, 11, 4, 3
    for idx_sq, scol in enumerate(sq_cols):
        r_i = idx_sq // 11
        c_i = idx_sq % 11
        sx = rx0 + c_i * (sq_w + sq_gx)
        sy = cy + r_i * (sq_h + sq_gy)
        draw.rectangle([sx, sy, sx + sq_w, sy + sq_h], fill=scol)

    cy += 2 * sq_h + sq_gy + 3
    f_wleg = fonts.get("bold", 8.4)
    lx = rx0
    for sq_c, leg_t, sep_after in [
        (KMT_BLUE, "KMT 11", True),
        (INDEP_GREY, "Indep. 1", True),
        (DPP_GREEN, "DPP 10", False),
    ]:
        draw.rectangle([lx, cy + 1, lx + 7, cy + 8], fill=sq_c)
        lx += 10
        draw.text((lx, cy), leg_t, font=f_wleg, fill=INK)
        lx += text_w(draw, leg_t, f_wleg)
        if sep_after:
            s_dot = " · "
            draw.text((lx, cy), s_dot, font=f_wleg, fill=INK_MUTED)
            lx += text_w(draw, s_dot, f_wleg)
    cy += 12

    # Vote-share bar split 53.7% blue / 45.7% green
    bar_h = 16
    w_kmt = int(round(rw * 0.537))
    w_dpp = int(round(rw * 0.457))
    w_rem = rw - w_kmt - w_dpp
    draw.rectangle([rx0, cy, rx0 + w_kmt, cy + bar_h], fill=KMT_BLUE)
    if w_rem > 0:
        draw.rectangle([rx0 + w_kmt, cy, rx0 + w_kmt + w_rem, cy + bar_h], fill=(208, 206, 200))
    draw.rectangle([rx0 + w_kmt + w_rem, cy, rx0 + rw, cy + bar_h], fill=DPP_GREEN)
    f_vbar = fonts.get("bold", 8.5)
    draw.text((rx0 + 5, cy + 3), "Chiang, KMT: 53.7%", font=f_vbar, fill=(255, 255, 255))
    shen_txt = "Shen 45.7%"
    draw.text((rx0 + rw - text_w(draw, shen_txt, f_vbar) - 5, cy + 3), shen_txt, font=f_vbar, fill=(255, 255, 255))
    cy += bar_h + 5

    # 2-line Deck
    f_hdeck = fonts.get("reg", 8.8)
    d_lines = wrap_balanced(draw, hero_card["deck"], f_hdeck, rw, prefer_two=True)
    assert len(d_lines) <= 2, f"Hero deck wrapped to {len(d_lines)} lines"
    for dl in d_lines:
        draw.text((rx0, cy), dl, font=f_hdeck, fill=INK_BODY)
        cy += 11
    cy += 2

    # WHY IT MATTERS, one line.
    f_why_b = fonts.get("bold", 8.2)
    f_why_r = fonts.get("reg", 8.5)
    wm = "WHY IT MATTERS  "
    draw.text((rx0, cy), wm, font=f_why_b, fill=CRIMSON)
    draw.text((rx0 + text_w(draw, wm, f_why_b), cy), hero_card["why"], font=f_why_r, fill=INK)
    cy += 10

    # Footer: source on the left, status badge on the right.
    foot_y = hero_y1 - 15
    assert cy <= foot_y + 2, f"Hero content overflow: cy={cy} > foot_y={foot_y}"
    draw.line([(rx0, foot_y - 2), (rx1, foot_y - 2)], fill=RULE_LIGHT, width=1)
    f_src = fonts.get("bold", 8.5)
    f_bdg = fonts.get("bold", 8)
    draw.text((rx0, foot_y + 1.5), hero_card["source"], font=f_src, fill=INK_MUTED)
    bdg_w = int(math.ceil(text_w(draw, hero_card["status"], f_bdg) + 12))
    draw_pill(
        img,
        draw,
        rx1 - bdg_w,
        foot_y + 1,
        hero_card["status"],
        f_bdg,
        STATUS_COLORS[hero_card["status"]],
        (255, 255, 255),
        pad_x=6,
        h=13,
        radius=6,
    )

    # Map Card (right ~40% of Hero Row)
    mp_pad = 7
    mx0, mx1 = map_x0 + mp_pad, map_x1 - mp_pad
    mw = mx1 - mx0  # 378 px
    f_mhdr = fonts.get("bold", 9.5)
    f_msub = fonts.get("italic", 8.2)
    draw.text((mx0, hero_y0 + 5), "WHERE IT HAPPENED", font=f_mhdr, fill=NAVY_DARK)
    msub = "pins = picture numbers"
    draw.text((mx1 - text_w(draw, msub, f_msub), hero_y0 + 6), msub, font=f_msub, fill=INK_MUTED)
    draw.line([(mx0, hero_y0 + 18), (mx1, hero_y0 + 18)], fill=RULE_LIGHT, width=1)

    map_img_h = 136
    map_img = render_world_map(mw, map_img_h, fonts)
    img.paste(map_img, (mx0, hero_y0 + 21))

    # Numbered map legend beneath map
    f_leg_n = fonts.get("bold", 8.4)
    f_leg_t = fonts.get("reg", 8.4)
    leg_y = hero_y0 + 21 + map_img_h + 4
    lx = mx0
    for idx_c, c in enumerate(PICTURE_CARDS):
        n_s = f"{c['num']} "
        lbl_s = c["pin_label"]
        dot_s = " · " if idx_c < len(PICTURE_CARDS) - 1 else ""
        item_w = text_w(draw, n_s, f_leg_n) + text_w(draw, lbl_s, f_leg_t)
        if lx > mx0 and lx + item_w > mx1:
            lx = mx0
            leg_y += 11.5
        draw.text((lx, leg_y), n_s, font=f_leg_n, fill=NAVY_DARK)
        lx += text_w(draw, n_s, f_leg_n)
        draw.text((lx, leg_y), lbl_s, font=f_leg_t, fill=INK_BODY)
        lx += text_w(draw, lbl_s, f_leg_t)
        if dot_s and lx + text_w(draw, dot_s, f_leg_t) <= mx1:
            draw.text((lx, leg_y), dot_s, font=f_leg_t, fill=INK_MUTED)
            lx += text_w(draw, dot_s, f_leg_t)
    assert leg_y + 10 <= hero_y1 - 1, f"Map legend overflow: leg_y={leg_y}"

    # ------------------------------------------------------------------
    # 6. CARDS 2-13: 3 ROWS OF 4 (y = 362 .. 824) — v11: back to the v5
    #    grid origin; strips a touch taller (56) so the scenes read.
    # ------------------------------------------------------------------
    grid_y0 = 362
    card_w = 244
    card_h = 150
    col_gap = 8
    row_gap = 6
    ill_strip_h = 56

    # Card type sizes, picked once so every card uses the same ladder.
    f_ckick = fonts.get("bold", 8.2)
    ch_size, cd_size, cw_b, cw_r = pick_card_sizes(draw, fonts, card_w - 14)
    chead_step = int(ch_size) + 1
    cdeck_step = cd_size + 1.2
    cwhy_step = cw_r + 1.5
    f_chead = fonts.get("bold", ch_size)
    f_cdeck = fonts.get("reg", cd_size)
    f_cwhy_b = fonts.get("bold", cw_b)
    f_cwhy_r = fonts.get("reg", cw_r)
    f_csrc = fonts.get("bold", 8.2)
    f_cbdg = fonts.get("bold", 7.8)

    for pos, card in enumerate(PICTURE_CARDS[1:]):
        row, col = divmod(pos, 4)
        x0 = MX + col * (card_w + col_gap)
        y0 = grid_y0 + row * (card_h + row_gap)
        x1 = x0 + card_w
        y1 = y0 + card_h

        # Card shell + illustration strip across the top.
        aa_round_rect(img, x0, y0, card_w, card_h, 5, CARD_BG, border_col=CARD_BORDER)
        scene_im = render_scene(card["scene"], card_w - 2, ill_strip_h, fonts)
        paste_rounded_top(img, scene_im, x0 + 1, y0 + 1, radius=4)
        draw.line([(x0, y0 + ill_strip_h + 1), (x1, y0 + ill_strip_h + 1)], fill=CARD_BORDER, width=1)
        draw_scene_overlays(img, draw, x0 + 1, y0 + 1, card_w - 2, card["num"], card["loc"], card["tag"], fonts)

        # Text column inside the card (7px side padding).
        tx = x0 + 7
        text_w_max = card_w - 14  # 230 px
        ty = y0 + ill_strip_h + 3

        # Kicker line.
        draw.text((tx, ty), card["kicker"], font=f_ckick, fill=card["kicker_col"])
        ty += 9

        # Bold headline, balanced over at most 2 lines (3 allowed, tighter leading).
        hl_lines = wrap_balanced(draw, card["headline"], f_chead, text_w_max, prefer_two=True)
        assert len(hl_lines) <= 3, f"Card {card['num']} headline > 3 lines: {hl_lines}"
        hl_step = chead_step if len(hl_lines) <= 2 else chead_step - 2
        for hl in hl_lines:
            draw.text((tx, ty), hl, font=f_chead, fill=INK)
            ty += hl_step
        ty += 1

        # Deck, balanced over 2 lines.
        dk_lines = wrap_balanced(draw, card["deck"], f_cdeck, text_w_max, prefer_two=True)
        assert len(dk_lines) <= 2, f"Card {card['num']} deck > 2 lines: {dk_lines}"
        for dl in dk_lines:
            draw.text((tx, ty), dl, font=f_cdeck, fill=INK_BODY)
            ty += cdeck_step
        ty += 1

        # WHY IT MATTERS, one line.
        wm_lbl = "WHY IT MATTERS "
        wm_w = text_w(draw, wm_lbl, f_cwhy_b)
        assert wm_w + text_w(draw, card["why"], f_cwhy_r) <= text_w_max + 2, f"Card {card['num']} WHY overflow"
        draw.text((tx, ty), wm_lbl, font=f_cwhy_b, fill=CRIMSON)
        draw.text((tx + wm_w, ty), card["why"], font=f_cwhy_r, fill=INK)
        ty += cwhy_step

        # Footer: source left, status badge right.
        foot_y = y1 - 13
        assert ty <= foot_y + 2, f"Card {card['num']} vertical overflow: ty={ty}, cfoot_y={foot_y}"
        draw.line([(tx, foot_y - 1), (x1 - 7, foot_y - 1)], fill=RULE_LIGHT, width=1)
        draw.text((tx, foot_y + 1.5), card["source"], font=f_csrc, fill=INK_MUTED)
        st = card["status"]
        badge_w = int(math.ceil(text_w(draw, st, f_cbdg) + 10))
        draw_pill(img, draw, x1 - 7 - badge_w, foot_y + 1, st, f_cbdg, STATUS_COLORS[st], (255, 255, 255), pad_x=5, h=12, radius=6)

    # ------------------------------------------------------------------
    # 7. ALSO ON SATURDAY: 29 STORIES (#14-42), 4 COLUMNS (y = 828 .. ~920)
    # ------------------------------------------------------------------
    also_y0 = grid_y0 + 3 * card_h + 2 * row_gap + 4
    f_ahdr = fonts.get("bold", 9.5)
    draw.text(
        (MX, also_y0),
        "ALSO ON SATURDAY 28 NOVEMBER — 29 MORE STORIES, EACH WITH ITS SOURCE",
        font=f_ahdr,
        fill=NAVY_DARK,
    )
    draw.line([(MX, also_y0 + 12), (WIDTH - MX, also_y0 + 12)], fill=RULE_DARK, width=1)

    also_cols = [ALSO_STORIES[0:8], ALSO_STORIES[8:16], ALSO_STORIES[16:24], ALSO_STORIES[24:29]]
    acol_w = 241
    acol_gap = 12
    row_pitch = 10
    list_y0 = also_y0 + 12

    f_anum = fonts.get("bold", 7.8)
    f_aplace = fonts.get("bold", 8.2)
    f_ahead = fonts.get("reg", 8.2)
    f_asrc = fonts.get("reg", 7.8)

    for c_idx, col_items in enumerate(also_cols):
        ax0 = MX + c_idx * (acol_w + acol_gap)
        ax1 = ax0 + acol_w
        if c_idx > 0:
            vx = ax0 - acol_gap // 2
            draw.line([(vx, list_y0), (vx, list_y0 + 8 * row_pitch - 2)], fill=RULE_LIGHT, width=1)

        for r_idx, (num, place, hl, src, ncol) in enumerate(col_items):
            ry = int(round(list_y0 + r_idx * row_pitch))
            chip_w = 16
            chip_h = 10
            aa_round_rect(img, ax0, ry + 1, chip_w, chip_h, 5, ncol)
            ns = str(num)
            nw = text_w(draw, ns, f_anum)
            nb = f_anum.getbbox(ns)
            draw.text(
                (ax0 + (chip_w - nw) / 2, ry + 1 + (chip_h - (nb[3] - nb[1])) / 2 - nb[1]),
                ns,
                font=f_anum,
                fill=(255, 255, 255),
            )
            tx = ax0 + chip_w + 5
            p_str = place + " — "
            draw.text((tx, ry + 1), p_str, font=f_aplace, fill=INK)
            tx += text_w(draw, p_str, f_aplace)
            draw.text((tx, ry + 1), hl, font=f_ahead, fill=INK_BODY)
            tx += text_w(draw, hl, f_ahead)
            s_str = f" ({src})"
            assert tx + text_w(draw, s_str, f_asrc) <= ax1 + 2, f"ALSO #{num} overflow in column {c_idx + 1}"
            draw.text((tx, ry + 1), s_str, font=f_asrc, fill=INK_MUTED)

    # ------------------------------------------------------------------
    # 8. DATE CHECK STRIP (2 lines max)
    # ------------------------------------------------------------------
    dc_y0, dc_y1 = list_y0 + 8 * row_pitch + 3, list_y0 + 8 * row_pitch + 28
    aa_round_rect(img, MX, dc_y0, CONTENT_W, dc_y1 - dc_y0, 3, STRIP_BG, border_col=RULE_DARK)
    f_dc_bdg = fonts.get("bold", 8)
    f_dc_b = fonts.get("bold", 8.4)
    f_dc_r = fonts.get("reg", 8.4)

    bdg_pw = draw_pill(img, draw, MX + 6, dc_y0 + 4, "DATE CHECK", f_dc_bdg, CRIMSON, (255, 255, 255), pad_x=6, h=12, radius=3)

    lead_bold_words = set(range(14))
    words = DATE_CHECK_TEXT.split(" ")
    dx = MX + 6 + bdg_pw + 7
    dy = dc_y0 + 3
    max_dx = WIDTH - MX - 6
    line_num = 1
    for wi, w_tok in enumerate(words):
        use_bold = (
            wi in lead_bold_words
            or w_tok in ("Left", "out", "news:")
            or w_tok.startswith("(")
            or w_tok.endswith(")")
            or w_tok.endswith(").")
        )
        col = CRIMSON if w_tok in ("Left", "out", "as", "other", "days'", "news:") else INK
        if w_tok in ("as", "other", "days'"):
            use_bold = True
        fn = f_dc_b if use_bold else f_dc_r
        piece = w_tok + (" " if wi < len(words) - 1 else "")
        pw_tok = text_w(draw, piece, fn)
        if dx + text_w(draw, w_tok, fn) > max_dx:
            line_num += 1
            dx = MX + 6
            dy += 11.5
        draw.text((dx, dy), w_tok, font=fn, fill=col)
        dx += pw_tok
    assert line_num <= 2 and dy + 10 <= dc_y1, f"DATE CHECK overflow: lines={line_num}, dy={dy}"

    # ------------------------------------------------------------------
    # 9. HOW SURE LEGEND + DISCLOSURE + SOURCES FOOTNOTE
    # ------------------------------------------------------------------
    hs_y = dc_y1 + 2
    f_hs_b = fonts.get("bold", 8)
    f_hs_r = fonts.get("reg", 8)
    f_hs_i = fonts.get("italic", 8.2)

    hx = MX
    hs_lbl = "HOW SURE: "
    draw.text((hx, hs_y + 1), hs_lbl, font=f_hs_b, fill=INK)
    hx += text_w(draw, hs_lbl, f_hs_b) + 2

    for idx_h, (st_code, desc) in enumerate(HOW_SURE_ITEMS):
        pw_h = draw_pill(img, draw, hx, hs_y, st_code, f_hs_b, STATUS_COLORS[st_code], (255, 255, 255), pad_x=5, h=12, radius=4)
        hx += pw_h + 4
        draw.text((hx, hs_y + 1), desc, font=f_hs_r, fill=INK_BODY)
        hx += text_w(draw, desc, f_hs_r)
        if idx_h < len(HOW_SURE_ITEMS) - 1:
            sep_h = " · "
            draw.text((hx, hs_y + 1), sep_h, font=f_hs_b, fill=INK_MUTED)
            hx += text_w(draw, sep_h, f_hs_b)

    disc_w = text_w(draw, DRAWN_DISCLOSURE, f_hs_i)
    assert hx + 8 <= WIDTH - MX - disc_w, f"HOW SURE row overlap: hx={hx}, disc_start={WIDTH - MX - disc_w}"
    draw.text((WIDTH - MX - disc_w, hs_y + 1), DRAWN_DISCLOSURE, font=f_hs_i, fill=NAVY_DARK)

    f_foot = fonts.get("reg", 8.2)
    fw = text_w(draw, SOURCES_FOOTNOTE, f_foot)
    assert fw <= CONTENT_W, f"Sources footnote width {fw} > {CONTENT_W}"
    draw.text(((WIDTH - fw) / 2, hs_y + 12), SOURCES_FOOTNOTE, font=f_foot, fill=INK_MUTED)

    out_path = Path(__file__).resolve().parent / "entry.png"
    img.save(out_path, format="PNG", optimize=True, compress_level=9)
    size_bytes = out_path.stat().st_size
    assert img.size == (1024, 1024), f"Unexpected dimensions: {img.size}"
    assert size_bytes <= 1024 * 1024, f"PNG exceeds 1 MiB: {size_bytes} bytes"
    print(f"Generated {out_path} ({img.size[0]}x{img.size[1]}, {size_bytes} bytes)")
    return out_path


if __name__ == "__main__":
    generate_newspaper()
