#!/usr/bin/env python3
"""Deterministic 1024x1024 newspaper front page generator for Saturday 28 November 2026."""

import math
import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

WIDTH = 1024
HEIGHT = 1024

PALETTE = {
    "PAPER": (248, 243, 233),
    "CARD_BG": (255, 253, 248),
    "CARD_BORDER": (210, 202, 188),
    "CARD_SHADOW": (30, 26, 20, 22),
    "STRIP_BG": (238, 230, 214),
    "NAVY_DARK": (18, 32, 56),
    "NAVY_PANEL": (20, 33, 54),
    "UTC_BAR_BG": (26, 38, 56),
    "INK": (22, 22, 26),
    "INK_BODY": (46, 46, 52),
    "INK_MUTED": (104, 100, 94),
    "RULE_LIGHT": (204, 196, 182),
    "RULE_DARK": (132, 124, 112),
    "CRIMSON": (164, 28, 28),
    "RED": (185, 28, 28),
    "BLUE": (29, 78, 216),
    "GOLD": (242, 202, 104),
    "CREAM_TEXT": (248, 244, 234),
}

STATUS_COLORS = {
    "OFFICIAL": (20, 118, 66),
    "CONFIRMED": (28, 86, 176),
    "REPORTED": (188, 116, 22),
    "CLAIM": (172, 36, 36),
}

URGENT_SCENES = {"taipei", "ukraine_drones", "kunar_blast", "la_quake", "canary_boat"}

PIN_COLORS = {
    1: (32, 88, 178),
    2: (185, 32, 32),
    3: (185, 32, 32),
    4: (185, 32, 32),
    5: (32, 88, 178),
    6: (32, 88, 178),
    7: (22, 124, 70),
    8: (32, 88, 178),
    9: (185, 32, 32),
    10: (22, 124, 70),
    11: (185, 32, 32),
    12: (32, 88, 178),
    13: (185, 32, 32),
}

ALL_SOURCES_ORDER = [
    "AP",
    "Reuters",
    "USGS",
    "ITLOS",
    "ESA",
    "MSF",
    "UKMTO",
    "ABC",
    "Dawn",
    "Japan Times",
    "The Hindu",
    "NDTV",
    "The Hear",
    "Open Chronicle",
]

HERO_SECTION_TITLE = "LEAD STORIES"

HERO_STORIES = [
    {
        "accent": (185, 28, 28),
        "kicker": "IRAN BLOCKADE - GULF OF OMAN",
        "source": "[AP]",
        "headline": "US HALTS IRAN SHIP",
        "deck": "US forces disabled a Palau-flagged ship in the Gulf of Oman over Iran's port blockade; Iran vowed to resist.",
    },
    {
        "accent": (29, 78, 216),
        "kicker": "MACY'S PARADE - NEW YORK",
        "source": "[AP]",
        "headline": "100TH MACY'S PARADE",
        "deck": "NYC staged its 1st weather-delayed Parade 2 days after a nor'easter, with 100 balloons and 1,000 clowns.",
    },
    {
        "accent": (185, 28, 28),
        "kicker": "CALIFORNIA QUAKE - SO. CALIF.",
        "source": "[USGS]",
        "headline": "5.0 QUAKE HITS LAX",
        "deck": "Off Manhattan Beach, 2nd shock & aftershocks followed; LAX glass shattered, Delta jet aborted landing.",
    },
]

COLUMN_SECTIONS = [
    [
        {
            "title": "MIDDLE EAST",
            "accent": (185, 28, 28),
            "stories": [
                ((185, 28, 28), "GAZA CLINIC", "[MSF]", "2 MSF Clinic Guards Killed", "MSF sought Gaza strike probe; Hamas chief's son survived."),
                ((29, 78, 216), "ISRAEL POLITICS", "[Reuters]", "Netanyahu Unity PM Offer", "Offered Gadi Eisenkot a rotation to serve first as unity PM."),
                ((185, 28, 28), "RED SEA", "[UKMTO]", "Crew Safe Off Yemen Coast", "Vessel resumed its journey after armed boarding off Yemen."),
                ((29, 78, 216), "KUWAIT-IRAN - DRONE ATTACK ROW", "[NDTV]", "Kuwait Summons Iran Envoy", "Kuwait summoned Iran's envoy after a drone attack killed 2."),
                ((185, 28, 28), "IRAQ-IRAN - TEHRAN TALKS", "[Open Chronicle]", "Iraq Envoy in Tehran", "Iraq's adviser in Tehran; Iran urged Baghdad to resist US."),
            ],
        },
        {
            "title": "EUROPE",
            "accent": (29, 78, 216),
            "stories": [
                ((185, 28, 28), "UK CYBER", "[Reuters]", "Attack Hits UK DWP Portals", "Work & Pensions went offline; benefit payments run normally."),
                ((29, 78, 216), "FRANCE RATINGS", "[Reuters]", "S&P Holds France at A+", "Negative outlook kept; Paris holds 5% 2027 deficit target."),
                ((185, 28, 28), "SPAIN & CANARIES", "[Dawn]", "Spain Poll Eve; Boat Deaths", "Spain reflects before Sunday vote; 8 dead on Canary boat."),
                ((29, 78, 216), "SERBIA", "[Dawn]", "Students Pick Poll Nominee", "Victorious students picked an academic for president."),
                ((185, 28, 28), "GERMANY & POLAND", "[The Hear]", "BSW Vote & Poland Buffer", "Dresden BSW rejected AfD split; Poland kept Belarus zone."),
                ((185, 28, 28), "TIRANA & TBILISI", "[Open Chronicle]", "Albania & Georgia Protests", "Tirana crowds urged PM Rama to quit; Georgia rallies went on."),
            ],
        },
        {
            "title": "ASIA-PACIFIC",
            "accent": (185, 28, 28),
            "stories": [
                ((29, 78, 216), "TAIWAN VOTE", "[Reuters]", "KMT Holds Taipei in Poll", "KMT kept Taipei as China sent warplanes around the island."),
                ((185, 28, 28), "AUSTRALIA", "[ABC]", "Coalition Wins Victoria", "Ended 12 yrs of Labor; Jess Wilson 1st woman elected premier."),
                ((29, 78, 216), "INDIA LOK SABHA", "[The Hindu]", "INDIA Bloc Hits Seat Plan", "Gandhi calls 850-seat Lok Sabha bill a BJP escape plan."),
                ((29, 78, 216), "KOREA & CHINA", "[Japan Times]", "Seoul Eyes Kim China Trip", "Seoul monitors signs of a possible China visit by Kim."),
                ((185, 28, 28), "KUNAR & MYANMAR", "[AP]", "School Blast & Junta Raids", "Kunar blast killed 7, injured 97; Myanmar civilian raids cited."),
            ],
        },
    ],
    [
        {
            "title": "AMERICAS",
            "accent": (29, 78, 216),
            "stories": [
                ((29, 78, 216), "FALKLANDS", "[ITLOS]", "Tribunal Backs Oil, 18-3", "Rejected Argentina bid to halt Falklands oil drilling 18-3."),
                ((29, 78, 216), "INDIA-US TRADE", "[Reuters]", "India, US Near Trade Pact", "India and the US are close to concluding a bilateral deal."),
                ((185, 28, 28), "CANADA", "[Dawn]", "Quebec Symbols Ban Upheld", "Court upheld Quebec ban on display of religious symbols."),
                ((185, 28, 28), "MEXICO-US - CROSS-BORDER SECURITY", "[Open Chronicle]", "Cartel Push Joint", "Mexico and the US wage a joint fight against cartels."),
                ((29, 78, 216), "UN - RAPPORTEUR", "[Open Chronicle]", "UN Envoy in Mexico", "UN expert Albanese in Mexico after Costa Rica denied entry."),
            ],
        },
        {
            "title": "RUSSIA AND SECURITY",
            "accent": (185, 28, 28),
            "stories": [
                ((185, 28, 28), "UKRAINE", "[AP]", "162 Drones Hit Ukraine", "Dnipro hit on Holodomor; Zelenskyy hit Trump on Putin line."),
                ((29, 78, 216), "MEDITERRANEAN", "[Japan Times]", "Libya Flotilla Turns Back", "Russian flotilla bound for Libya turned back as ship sank."),
                ((185, 28, 28), "RUSSIAN NAVY", "[NDTV]", "Putin Unveils Nuclear Sub", "Putin unveiled a new nuclear submarine on Saturday."),
                ((29, 78, 216), "US-RUSSIA", "[Dawn]", "Trump on Putin Pullback", "Trump said he asked Putin to pull back all over Europe."),
            ],
        },
        {
            "title": "AFRICA",
            "accent": (29, 78, 216),
            "stories": [
                ((185, 28, 28), "SOMALIA", "[Open Chronicle]", "AU Backs Somalia Borders", "African Union rejected interference in Somalia's integrity."),
                ((29, 78, 216), "SOUTH SUDAN", "[Open Chronicle]", "Voter Roll Drive Starts", "Voter registration began ahead of uncertain elections."),
                ((185, 28, 28), "NIGERIA", "[Open Chronicle]", "2027 Mock Vote Glitches", "Low turnout and glitches hit mock voting for 2027 polls."),
            ],
        },
    ],
    [
        {
            "title": "TECH AND CYBER",
            "accent": (185, 28, 28),
            "stories": [
                ((29, 78, 216), "OPENAI V APPLE", "[Reuters]", "OpenAI Counterclaim vs Apple", "Alleged Apple pushed suppliers & misused confidential info."),
                ((185, 28, 28), "USAF CLOUD", "[AP]", "Air Force Cloud Breached", "Hackers breached the USAF flagship Cloud One platform."),
                ((185, 28, 28), "DATA BREACHES", "[Reuters]", "Todoist 6% & 1Password", "6% of Todoist users exposed; 1Password vaults stayed safe."),
                ((29, 78, 216), "CRYPTO CRIME", "[Japan Times]", "NK Moves Binance Haul", "NK launderers move Binance haul via obscure crypto tools."),
            ],
        },
        {
            "title": "SCIENCE AND SPACE",
            "accent": (29, 78, 216),
            "stories": [
                ((29, 78, 216), "ASTEROID HERA", "[ESA]", "Dimorphos Stadium Crater", "Hera found DART crater; impact cut orbit by 33 minutes."),
                ((185, 28, 28), "EL NINO FLOODS", "[Open Chronicle]", "Peru & Ecuador Rivers Rise", "El Nino rains overflowed rivers, raising flood concerns."),
            ],
        },
        {
            "title": "SPORT",
            "accent": (185, 28, 28),
            "stories": [
                ((185, 28, 28), "F1 QATAR", "[Reuters]", "Mercedes Qualifying Tense", "Qatar F1 qualifying sparked Antonelli & Mercedes tension."),
                ((29, 78, 216), "FOOTBALL & RUGBY", "[AP]", "Brentford & NZ Rugby Win", "NZ beat England, Man U lost; Rangers won late, Bayern drew."),
            ],
        },
        {
            "title": "CULTURE AND MARKETS",
            "accent": (29, 78, 216),
            "stories": [
                ((29, 78, 216), "RETAIL", "[Open Chronicle]", "Black Friday Budget Pinch", "Shoppers weigh Black Friday deals amid budget pressure."),
                ((185, 28, 28), "CORP & AUTO", "[Open Chronicle]", "JT-Imperial & VW Tax Row", "JT-Imperial bid talk; VW India tax row clouds auto investment."),
                ((29, 78, 216), "FILM & WWE", "[Open Chronicle]", "Bond Film & WWE AI Debate", "New James Bond chapter; AI voice in WWE tribute debated."),
            ],
        },
    ],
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

PICTURE_CARDS = [
    {
        "num": 1, "v1_id": 15, "scene": "taipei", "loc": "TAIPEI", "tag": "WARPLANES NEARBY",
        "kicker": "EAST ASIA · ELECTION", "kicker_col": (162, 36, 94),
        "headline": "KMT holds Taipei in vote as China flies warplanes",
        "deck": "Taiwan's opposition kept the capital at the polls while Chinese military aircraft flew around the island.",
        "why": "Strait pressure framed the vote.", "source": "Reuters", "status": "CONFIRMED",
        "lat": 25.0, "lon": 121.5, "pin_label": "Taipei",
    },
    {
        "num": 2, "v1_id": 1, "scene": "oman_ship", "loc": "GULF OF OMAN", "tag": "SHIP DISABLED",
        "kicker": "MIDDLE EAST · MARITIME", "kicker_col": (156, 68, 24),
        "headline": "US forces disable ship in Gulf of Oman blockade",
        "deck": "American forces halted a Palau-flagged vessel over Iran's port blockade; Tehran vowed to resist.",
        "why": "Standoff on a vital oil lane.", "source": "AP", "status": "CONFIRMED",
        "lat": 24.5, "lon": 58.5, "pin_label": "Gulf of Oman",
    },
    {
        "num": 3, "v1_id": 25, "scene": "ukraine_drones", "loc": "DNIPRO", "tag": "162 DRONES",
        "kicker": "RUS / UKR · CONFLICT", "kicker_col": (54, 66, 96),
        "headline": "162 drones strike Ukraine on Holodomor day",
        "deck": "Strikes hit Dnipro as Ukraine marked Holodomor; Zelenskyy criticised Trump's line on Putin.",
        "why": "Tests winter air defence & talks.", "source": "AP", "status": "CONFIRMED",
        "lat": 48.5, "lon": 35.0, "pin_label": "Dnipro",
    },
    {
        "num": 4, "v1_id": 19, "scene": "kunar_blast", "loc": "KUNAR", "tag": "7 DEAD · 97 HURT",
        "kicker": "ASIA · BLAST & RAIDS", "kicker_col": (34, 112, 70),
        "headline": "Kunar school blast kills 7; junta raids hit Myanmar",
        "deck": "Blast in Kunar killed 7 and hurt 97; civilian raids cited in Myanmar.",
        "why": "Civilians bear conflict toll.", "source": "AP", "status": "CONFIRMED",
        "lat": 34.9, "lon": 71.1, "pin_label": "Kunar",
    },
    {
        "num": 5, "v1_id": 16, "scene": "melbourne_vote", "loc": "MELBOURNE", "tag": "12-YR RULE ENDS",
        "kicker": "OCEANIA · ELECTION", "kicker_col": (22, 118, 142),
        "headline": "Coalition wins Victoria, ending 12 years of Labor",
        "deck": "Voters ended Labor rule; Jess Wilson is 1st woman elected premier.",
        "why": "Shifts state politics.", "source": "ABC", "status": "CONFIRMED",
        "lat": -37.8, "lon": 145.0, "pin_label": "Melbourne",
    },
    {
        "num": 6, "v1_id": 2, "scene": "macys_parade", "loc": "NEW YORK", "tag": "100TH PARADE",
        "kicker": "N. AMERICA · CULTURE", "kicker_col": (162, 36, 42),
        "headline": "100th Macy's Parade marches two days late",
        "deck": "1st weather delay after a nor'easter; 100 balloons and 1,000 clowns.",
        "why": "100th overcomes storm.", "source": "AP", "status": "CONFIRMED",
        "lat": 40.7, "lon": -74.0, "pin_label": "New York",
    },
    {
        "num": 7, "v1_id": 3, "scene": "la_quake", "loc": "LOS ANGELES", "tag": "M5.0 AT LAX",
        "kicker": "N. AMERICA · DISASTER", "kicker_col": (162, 36, 42),
        "headline": "M5.0 quake hits LAX; Delta jet aborts landing",
        "deck": "Off Manhattan Beach with 2nd shock & aftershocks; LAX glass broke.",
        "why": "Fault jolts major hub.", "source": "USGS", "status": "OFFICIAL",
        "lat": 33.9, "lon": -118.4, "pin_label": "Los Angeles",
    },
    {
        "num": 8, "v1_id": 5, "scene": "israel_pm", "loc": "JERUSALEM", "tag": "UNITY PM OFFER",
        "kicker": "MIDDLE EAST · POLITICS", "kicker_col": (142, 74, 32),
        "headline": "Netanyahu offers rival Eisenkot first turn as PM",
        "deck": "Proposed a unity rotation letting Gadi Eisenkot serve first as PM.",
        "why": "Bid to break deadlock.", "source": "Reuters", "status": "CONFIRMED",
        "lat": 31.8, "lon": 35.2, "pin_label": "Jerusalem",
    },
    {
        "num": 9, "v1_id": 4, "scene": "gaza_msf", "loc": "GAZA CITY", "tag": "MSF PROBE CALL",
        "kicker": "MIDDLE EAST · CONFLICT", "kicker_col": (142, 74, 32),
        "headline": "Two MSF clinic guards killed; probe sought",
        "deck": "MSF sought a Gaza strike inquiry; a Hamas chief's son survived.",
        "why": "Clinic safety demanded.", "source": "MSF", "status": "OFFICIAL",
        "lat": 31.5, "lon": 34.4, "pin_label": "Gaza City",
    },
    {
        "num": 10, "v1_id": 20, "scene": "falklands_oil", "loc": "FALKLANDS", "tag": "18–3 RULING",
        "kicker": "LATIN AM. · SEA LAW", "kicker_col": (118, 52, 132),
        "headline": "Tribunal rejects bid to halt Falklands oil, 18–3",
        "deck": "ITLOS voted 18–3 against Argentina's bid to stop offshore drilling.",
        "why": "Clears offshore oil path.", "source": "ITLOS", "status": "OFFICIAL",
        "lat": -51.7, "lon": -59.0, "pin_label": "Falklands",
    },
    {
        "num": 11, "v1_id": 11, "scene": "canary_boat", "loc": "CANARY IS.", "tag": "8 DEAD AT SEA",
        "kicker": "EUROPE · VOTE & SEA", "kicker_col": (34, 84, 152),
        "headline": "Eight die on Canary boat on Spanish poll eve",
        "deck": "Spain reflected ahead of Sunday's vote as 8 died on a Canary boat.",
        "why": "Sea toll on poll eve.", "source": "Dawn", "status": "REPORTED",
        "lat": 28.3, "lon": -15.5, "pin_label": "Canary Is.",
    },
    {
        "num": 12, "v1_id": 36, "scene": "hera_asteroid", "loc": "DIMORPHOS", "tag": "-33 MIN ORBIT",
        "kicker": "SPACE · ASTEROID HERA", "kicker_col": (66, 76, 92),
        "headline": "ESA's Hera finds stadium crater on Dimorphos",
        "deck": "Survey revealed DART's crater; the impact cut orbit by 33 minutes.",
        "why": "Deflection test proven.", "source": "ESA", "status": "OFFICIAL",
        "lat": None, "lon": None, "pin_label": "Dimorphos (space)",
    },
    {
        "num": 13, "v1_id": 27, "scene": "russia_sub", "loc": "N. RUSSIA", "tag": "NUCLEAR SUB",
        "kicker": "RUSSIA · NAVY", "kicker_col": (64, 72, 98),
        "headline": "Putin unveils new Russian nuclear submarine",
        "deck": "President Putin unveiled a newly built nuclear submarine Saturday.",
        "why": "Fleet push amid tensions.", "source": "NDTV", "status": "CLAIM",
        "lat": 64.6, "lon": 39.8, "pin_label": "N. Russia",
    },
]

ALSO_STORIES = [
    (14, 6, "Red Sea", "Ship safe after Yemen boarding", "UKMTO", (142, 74, 32)),
    (15, 7, "Kuwait", "Iran envoy called; drone killed 2", "NDTV", (142, 74, 32)),
    (16, 8, "Tehran", "Iraq urged to resist US", "Open Chronicle", (142, 74, 32)),
    (17, 38, "Qatar GP", "Qualifying stirs Mercedes row", "Reuters", (142, 74, 32)),
    (18, 9, "London", "Cyberattack hits DWP portals", "Reuters", (34, 84, 152)),
    (19, 10, "Paris", "S&P keeps France A+, neg. view", "Reuters", (34, 84, 152)),
    (20, 12, "Serbia", "Students pick academic nominee", "Dawn", (34, 84, 152)),
    (21, 13, "Dresden", "BSW vote; Poland keeps buffer", "The Hear", (34, 84, 152)),
    (22, 14, "Tirana", "Rama protests & Georgia", "Open Chronicle", (34, 84, 152)),
    (23, 26, "Med. Sea", "Russian flotilla turns back", "Japan Times", (64, 72, 98)),
    (24, 28, "US–Russia", "Trump: asked Putin pullback", "Dawn", (64, 72, 98)),
    (25, 21, "India–US", "Near bilateral trade pact", "Reuters", (34, 118, 76)),
    (26, 22, "Quebec", "Court upholds symbols ban", "Dawn", (166, 38, 44)),
    (27, 23, "US–Mex.", "Joint push against cartels", "Open Chronicle", (118, 52, 132)),
    (28, 24, "Mexico", "Albanese in after CR bar", "Open Chronicle", (118, 52, 132)),
    (29, 17, "New Delhi", "Gandhi hits 850-seat bill", "The Hindu", (34, 118, 76)),
    (30, 18, "Seoul", "Eyes Kim China trip signs", "Japan Times", (172, 42, 102)),
    (31, 29, "Somalia", "AU backs border integrity", "Open Chronicle", (128, 104, 34)),
    (32, 30, "S. Sudan", "Voter roll drive begins", "Open Chronicle", (128, 104, 34)),
    (33, 31, "Nigeria", "2027 mock vote glitches", "Open Chronicle", (128, 104, 34)),
    (34, 32, "US Tech", "OpenAI counterclaims Apple", "Reuters", (166, 38, 44)),
    (35, 33, "Pentagon", "USAF Cloud One breached", "AP", (166, 38, 44)),
    (36, 34, "Cyber", "Todoist 6% hit; 1Password ok", "Reuters", (78, 82, 88)),
    (37, 35, "N. Korea", "Binance haul moved", "Japan Times", (172, 42, 102)),
    (38, 37, "Andes", "El Nino floods Peru, Ecuador", "Open Chronicle", (118, 52, 132)),
    (39, 39, "Sport", "NZ beat England; Brentford win", "AP", (24, 126, 148)),
    (40, 40, "US Retail", "Black Friday budget pinch", "Open Chronicle", (166, 38, 44)),
    (41, 41, "Business", "JT-Imperial & VW tax row", "Open Chronicle", (34, 118, 76)),
    (42, 42, "Culture", "Bond film & WWE AI row", "Open Chronicle", (78, 82, 88)),
]

DAY_NUMBERS = [
    ("162", (124, 198, 250), "drones launched at Ukraine on Holodomor (AP)"),
    ("97 hurt", (246, 142, 132), "and 7 killed in Kunar school blast (AP)"),
    ("1,000", (246, 204, 104), "clowns & 100 balloons at 100th Macy's (AP)"),
    ("18–3", (126, 224, 168), "ITLOS vote backing Falklands oil (ITLOS)"),
    ("33 min", (202, 182, 252), "Dimorphos orbit cut found by Hera (ESA)"),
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


_FONT_CACHE = {}
_FONT_FILES = {
    "regular": "LiberationSerif-Regular.ttf",
    "bold": "LiberationSerif-Bold.ttf",
    "italic": "LiberationSerif-Italic.ttf",
}


def get_font(style: str = "regular", size: float = 12.0) -> ImageFont.FreeTypeFont:
    key = (style, float(size))
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    fname = _FONT_FILES[style]
    rel_path = Path(fname)
    if not rel_path.exists():
        rel_path = Path(__file__).resolve().parent / fname
    try:
        fnt = ImageFont.truetype(str(rel_path), size)
    except TypeError:
        fnt = ImageFont.truetype(str(rel_path), int(round(size)))
    _FONT_CACHE[key] = fnt
    return fnt


def verify_story_integrity() -> None:
    """Self-check assertions verifying all 42 stories, region counts, and sources."""
    assert HERO_SECTION_TITLE == "LEAD STORIES"
    assert len(HERO_STORIES) == 3, f"Expected 3 hero stories, got {len(HERO_STORIES)}"

    canonical = []
    for h in HERO_STORIES:
        src = h["source"].strip("[]")
        canonical.append((h["kicker"], src, h["headline"], h["deck"]))

    sections_flat = [sec for col in COLUMN_SECTIONS for sec in col]
    assert len(sections_flat) == 10, f"Expected 10 column sections, got {len(sections_flat)}"
    for sec in sections_flat:
        for _acc, kicker, raw_src, headline, deck in sec["stories"]:
            canonical.append((kicker, raw_src.strip("[]"), headline, deck))

    assert len(canonical) == 42, f"Expected 42 canonical stories, got {len(canonical)}"
    headlines = [item[2] for item in canonical]
    assert len(set(headlines)) == 42, "Duplicate headlines detected in canonical 42 stories"

    v1_map = {idx + 1: item for idx, item in enumerate(canonical)}

    assert len(PICTURE_CARDS) == 13, f"Expected 13 picture cards, got {len(PICTURE_CARDS)}"
    assert [c["num"] for c in PICTURE_CARDS] == list(range(1, 14)), "Picture card numbers must be 1..13"
    assert len(ALSO_STORIES) == 29, f"Expected 29 ALSO stories, got {len(ALSO_STORIES)}"
    assert [a[0] for a in ALSO_STORIES] == list(range(14, 43)), "ALSO story numbers must be 14..42"

    all_nums = [c["num"] for c in PICTURE_CARDS] + [a[0] for a in ALSO_STORIES]
    assert len(all_nums) == 42 and set(all_nums) == set(range(1, 43)), "Display numbers 1..42 incomplete"

    covered_v1 = [c["v1_id"] for c in PICTURE_CARDS] + [a[1] for a in ALSO_STORIES]
    assert len(covered_v1) == 42 and set(covered_v1) == set(range(1, 43)), "v1_id 1..42 coverage mismatch"

    for c in PICTURE_CARDS:
        expected_src = v1_map[c["v1_id"]][1]
        assert c["source"] == expected_src, f"Card {c['num']} source {c['source']} != {expected_src}"
    for num, v1_id, _place, _sum, src, _col in ALSO_STORIES:
        expected_src = v1_map[v1_id][1]
        assert src == expected_src, f"ALSO #{num} source {src} != {expected_src}"

    canonical_sources = {item[1] for item in canonical}
    displayed_sources = {c["source"] for c in PICTURE_CARDS} | {a[4] for a in ALSO_STORIES}
    assert canonical_sources == set(ALL_SOURCES_ORDER), "Canonical sources mismatch 14 expected sources"
    assert displayed_sources == set(ALL_SOURCES_ORDER), "Displayed sources mismatch 14 expected sources"

    assert len(REGION_PILLS) == 10, "Expected 10 region pills"
    pill_total = sum(int(label.rsplit(" ", 1)[1]) for label, _ in REGION_PILLS)
    assert pill_total == 42, f"Region pill counts must sum to 42, got {pill_total}"
    assert len(DAY_NUMBERS) == 5, "Expected 5 DAY_NUMBERS items"


def lerp_color(c1: tuple, c2: tuple, t: float) -> tuple:
    t = max(0.0, min(1.0, t))
    return (
        int(round(c1[0] + (c2[0] - c1[0]) * t)),
        int(round(c1[1] + (c2[1] - c1[1]) * t)),
        int(round(c1[2] + (c2[2] - c1[2]) * t)),
    )


def draw_vertical_gradient(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, top_col: tuple, bot_col: tuple) -> None:
    span = max(1, y1 - y0 - 1)
    for y in range(y0, y1):
        col = lerp_color(top_col, bot_col, (y - y0) / span)
        draw.line([(x0, y), (x1, y)], fill=col)


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: float) -> list[str]:
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        cand = w if not cur else f"{cur} {w}"
        if draw.textlength(cand, font=font) <= max_width or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_wrapped_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    style: str,
    start_size: float,
    min_size: float,
    max_width: float,
    max_lines: int,
) -> tuple[ImageFont.FreeTypeFont, list[str]]:
    sz = start_size
    while sz >= min_size - 1e-6:
        fnt = get_font(style, sz)
        lines = wrap_text(draw, text, fnt, max_width)
        if len(lines) <= max_lines and all(draw.textlength(ln, font=fnt) <= max_width + 1.5 for ln in lines):
            return fnt, lines
        sz -= 0.5
    fnt = get_font(style, min_size)
    return fnt, wrap_text(draw, text, fnt, max_width)


def render_scene_illustration(scene: str, w: int, h: int) -> Image.Image:
    """Render a crisp 2x supersampled PIL vector scene for each of the 13 picture cards."""
    sw, sh = w * 2, h * 2
    img = Image.new("RGB", (sw, sh), (210, 220, 232))
    d = ImageDraw.Draw(img)

    if scene == "taipei":
        draw_vertical_gradient(d, 0, 0, sw, sh, (158, 198, 232), (226, 236, 244))
        d.polygon([(0, sh), (0, int(sh * 0.72)), (int(sw * 0.22), int(sh * 0.58)), (int(sw * 0.48), int(sh * 0.68)),
                   (int(sw * 0.78), int(sh * 0.55)), (sw, int(sh * 0.66)), (sw, sh)], fill=(142, 168, 192))
        blocks = [(0.04, 0.62, 0.11, 1.0), (0.13, 0.56, 0.21, 1.0), (0.23, 0.65, 0.31, 1.0),
                  (0.34, 0.60, 0.41, 1.0), (0.59, 0.56, 0.67, 1.0), (0.70, 0.62, 0.79, 1.0), (0.82, 0.65, 0.94, 1.0)]
        for bx0, by0, bx1, by1 in blocks:
            rx0, ry0, rx1, ry1 = int(sw * bx0), int(sh * by0), int(sw * bx1), int(sh * by1)
            d.rectangle([rx0, ry0, rx1, ry1], fill=(74, 96, 118))
            for wy in range(ry0 + 6, ry1 - 6, 8):
                for wx in range(rx0 + 5, rx1 - 5, 8):
                    d.rectangle([wx, wy, wx + 3, wy + 3], fill=(214, 228, 240))
        cx = int(sw * 0.50)
        d.rectangle([cx - 18, int(sh * 0.76), cx + 18, sh], fill=(42, 86, 108))
        for tier in range(6):
            ty1 = int(sh * 0.76) - tier * int(sh * 0.09)
            ty0 = ty1 - int(sh * 0.085)
            tw_bot = 15 - tier * 1
            tw_top = tw_bot + 5
            d.polygon([(cx - tw_top, ty0), (cx + tw_top, ty0), (cx + tw_bot, ty1), (cx - tw_bot, ty1)],
                      fill=(52, 108, 132), outline=(30, 68, 86))
        d.rectangle([cx - 4, int(sh * 0.14), cx + 4, int(sh * 0.23)], fill=(52, 108, 132))
        d.line([(cx, int(sh * 0.04)), (cx, int(sh * 0.14))], fill=(32, 66, 86), width=3)
        for jx, jy, sc in [(0.28, 0.34, 1.0), (0.70, 0.30, 0.90), (0.85, 0.40, 0.76)]:
            px, py = int(sw * jx), int(sh * jy)
            s = int(16 * sc)
            d.line([(px - s * 2, py + 6), (px - s, py + 2)], fill=(242, 246, 250), width=2)
            d.polygon([(px + s, py - 3), (px - s, py - 1), (px - int(s * 0.6), py + 6), (px - s, py + 4)], fill=(44, 54, 68))
        bx0, by0 = int(sw * 0.07), int(sh * 0.73)
        d.rectangle([bx0, by0, bx0 + 54, sh - 4], fill=(246, 244, 238), outline=(70, 80, 94), width=2)
        d.line([(bx0 + 12, by0 + 8), (bx0 + 42, by0 + 8)], fill=(40, 46, 56), width=3)
        d.polygon([(bx0 + 18, by0 + 7), (bx0 + 26, by0 - 12), (bx0 + 42, by0 - 8), (bx0 + 35, by0 + 7)],
                  fill=(255, 255, 255), outline=(120, 120, 130))
        d.ellipse([bx0 + 25, by0 - 6, bx0 + 33, by0 + 2], fill=(196, 36, 36))

    elif scene == "oman_ship":
        draw_vertical_gradient(d, 0, 0, sw, int(sh * 0.56), (68, 92, 122), (228, 174, 114))
        d.polygon([(int(sw * 0.52), int(sh * 0.56)), (int(sw * 0.66), int(sh * 0.38)),
                   (int(sw * 0.84), int(sh * 0.43)), (sw, int(sh * 0.34)), (sw, int(sh * 0.56))], fill=(134, 102, 80))
        draw_vertical_gradient(d, 0, int(sh * 0.56), sw, sh, (28, 76, 112), (16, 46, 74))
        hx0, hy0 = int(sw * 0.14), int(sh * 0.54)
        d.polygon([(hx0, hy0), (hx0 + 190, hy0), (hx0 + 176, hy0 + 24), (hx0 + 12, hy0 + 24)], fill=(38, 46, 58))
        d.line([(hx0 + 10, hy0 + 21), (hx0 + 178, hy0 + 21)], fill=(178, 44, 38), width=4)
        d.rectangle([hx0 + 20, hy0 - 22, hx0 + 52, hy0], fill=(238, 238, 242), outline=(90, 98, 110))
        d.rectangle([hx0 + 28, hy0 - 32, hx0 + 44, hy0 - 22], fill=(220, 224, 232))
        for cx, col in [(62, (196, 92, 44)), (96, (56, 112, 154)), (130, (176, 126, 48))]:
            d.rectangle([hx0 + cx, hy0 - 14, hx0 + cx + 30, hy0], fill=col)
        nx0, ny0 = int(sw * 0.68), int(sh * 0.63)
        d.polygon([(nx0 - 10, ny0 + 14), (nx0 + 112, ny0 + 14), (nx0 + 98, ny0 + 26), (nx0 + 8, ny0 + 26)], fill=(128, 138, 150))
        d.polygon([(nx0 + 26, ny0 + 14), (nx0 + 44, ny0 - 4), (nx0 + 70, ny0 + 14)], fill=(148, 158, 170))
        d.line([(nx0 - 22, ny0 + 25), (nx0 + 116, ny0 + 25)], fill=(224, 240, 250), width=3)
        for wy in [0.68, 0.80, 0.90]:
            d.line([(int(sw * 0.06), int(sh * wy)), (int(sw * 0.42), int(sh * wy))], fill=(82, 132, 168), width=2)

    elif scene == "ukraine_drones":
        draw_vertical_gradient(d, 0, 0, sw, sh, (14, 22, 42), (32, 46, 74))
        beam = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        bd = ImageDraw.Draw(beam)
        bd.polygon([(int(sw * 0.24), sh), (int(sw * 0.44), 0), (int(sw * 0.54), 0), (int(sw * 0.30), sh)], fill=(190, 214, 245, 38))
        bd.polygon([(int(sw * 0.68), sh), (int(sw * 0.46), 0), (int(sw * 0.56), 0), (int(sw * 0.74), sh)], fill=(190, 214, 245, 34))
        img = Image.alpha_composite(img.convert("RGBA"), beam).convert("RGB")
        d = ImageDraw.Draw(img)
        skyline = [(0.0, 0.78, 0.12), (0.12, 0.68, 0.22), (0.22, 0.74, 0.35), (0.35, 0.64, 0.46),
                   (0.46, 0.76, 0.60), (0.60, 0.66, 0.72), (0.72, 0.72, 0.86), (0.86, 0.69, 1.0)]
        for x0f, yf, x1f in skyline:
            d.rectangle([int(sw * x0f), int(sh * yf), int(sw * x1f), sh], fill=(12, 18, 30))
        d.arc([int(sw * 0.36), int(sh * 0.30), int(sw * 0.78), int(sh * 1.10)], 200, 315, fill=(248, 164, 62), width=3)
        for ex, ey, er in [(0.56, 0.42, 14), (0.72, 0.52, 11)]:
            cx, cy = int(sw * ex), int(sh * ey)
            d.ellipse([cx - er, cy - er, cx + er, cy + er], fill=(246, 128, 38))
            d.ellipse([cx - er // 2, cy - er // 2, cx + er // 2, cy + er // 2], fill=(255, 232, 142))
        for dx, dy in [(0.26, 0.38), (0.40, 0.28), (0.50, 0.48), (0.64, 0.34)]:
            px, py = int(sw * dx), int(sh * dy)
            d.polygon([(px + 12, py + 4), (px - 10, py - 8), (px - 4, py + 2), (px - 12, py + 8)], fill=(154, 176, 204))
        kx, ky = int(sw * 0.83), int(sh * 0.74)
        d.rectangle([kx - 4, ky, kx + 4, sh - 6], fill=(238, 228, 206))
        d.ellipse([kx - 7, ky - 16, kx + 7, ky], fill=(255, 196, 68))

    elif scene == "kunar_blast":
        draw_vertical_gradient(d, 0, 0, sw, sh, (164, 176, 190), (218, 196, 168))
        d.polygon([(0, int(sh * 0.68)), (int(sw * 0.24), int(sh * 0.38)), (int(sw * 0.52), int(sh * 0.52)),
                   (int(sw * 0.80), int(sh * 0.36)), (sw, int(sh * 0.50)), (sw, sh), (0, sh)], fill=(138, 110, 88))
        bx, by = int(sw * 0.47), int(sh * 0.54)
        for sx, sy, sr in [(bx - 8, by - 22, 22), (bx + 10, by - 34, 25), (bx - 4, by - 46, 19)]:
            d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(78, 76, 78))
        d.ellipse([bx - 24, by - 20, bx + 24, by + 18], fill=(236, 98, 36))
        d.ellipse([bx - 12, by - 10, bx + 12, by + 10], fill=(254, 206, 92))
        d.rectangle([int(sw * 0.10), int(sh * 0.58), int(sw * 0.88), int(sh * 0.86)], fill=(214, 186, 144), outline=(146, 118, 84), width=2)
        for wx in range(int(sw * 0.16), int(sw * 0.82), 34):
            d.rectangle([wx, int(sh * 0.65), wx + 16, int(sh * 0.77)], fill=(76, 64, 54))
        d.rectangle([0, int(sh * 0.86), sw, sh], fill=(176, 152, 122))
        ax, ay = int(sw * 0.64), int(sh * 0.74)
        d.rectangle([ax, ay, ax + 56, ay + 22], fill=(248, 248, 248), outline=(90, 90, 96), width=2)
        d.line([(ax + 16, ay + 11), (ax + 28, ay + 11)], fill=(200, 32, 32), width=4)
        d.line([(ax + 22, ay + 5), (ax + 22, ay + 17)], fill=(200, 32, 32), width=4)

    elif scene == "melbourne_vote":
        draw_vertical_gradient(d, 0, 0, sw, sh, (124, 168, 212), (214, 226, 238))
        d.rectangle([0, int(sh * 0.84), sw, sh], fill=(92, 128, 96))
        px0, px1 = int(sw * 0.12), int(sw * 0.88)
        d.rectangle([px0 - 10, int(sh * 0.78), px1 + 10, int(sh * 0.88)], fill=(198, 184, 160))
        d.rectangle([px0, int(sh * 0.50), px1, int(sh * 0.78)], fill=(228, 214, 188), outline=(156, 142, 118), width=2)
        for cx in range(px0 + 16, px1 - 10, 24):
            d.rectangle([cx, int(sh * 0.52), cx + 8, int(sh * 0.78)], fill=(244, 236, 218))
        mid = sw // 2
        d.polygon([(mid - 74, int(sh * 0.50)), (mid, int(sh * 0.34)), (mid + 74, int(sh * 0.50))],
                  fill=(216, 200, 172), outline=(148, 134, 110), width=2)
        d.pieslice([mid - 34, int(sh * 0.24), mid + 34, int(sh * 0.52)], 180, 360, fill=(138, 152, 164))
        d.line([(mid, int(sh * 0.12)), (mid, int(sh * 0.25))], fill=(70, 80, 94), width=3)
        d.rectangle([mid, int(sh * 0.12), mid + 22, int(sh * 0.20)], fill=(26, 74, 168))

    elif scene == "macys_parade":
        draw_vertical_gradient(d, 0, 0, sw, sh, (126, 182, 232), (206, 228, 246))
        d.rectangle([0, int(sh * 0.18), int(sw * 0.22), sh], fill=(158, 132, 112))
        d.rectangle([int(sw * 0.78), int(sh * 0.14), sw, sh], fill=(124, 136, 152))
        for bx0, bx1 in [(6, int(sw * 0.20)), (int(sw * 0.80), sw - 6)]:
            for wy in range(int(sh * 0.24), sh - 14, 14):
                for wx in range(bx0 + 6, bx1 - 8, 14):
                    d.rectangle([wx, wy, wx + 6, wy + 8], fill=(228, 234, 240))
        d.rectangle([int(sw * 0.22), int(sh * 0.84), int(sw * 0.78), sh], fill=(82, 88, 98))
        balloons = [(0.35, 0.48, 26, 20, (218, 52, 52)), (0.52, 0.38, 30, 24, (244, 192, 48)), (0.67, 0.50, 24, 19, (46, 168, 98))]
        for bx, by, rx, ry, col in balloons:
            cx, cy = int(sw * bx), int(sh * by)
            d.line([(cx - 6, cy + ry), (cx - 12, int(sh * 0.86))], fill=(245, 245, 245), width=2)
            d.line([(cx + 6, cy + ry), (cx + 12, int(sh * 0.86))], fill=(245, 245, 245), width=2)
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col, outline=(255, 255, 255), width=2)
            d.ellipse([cx - rx // 2, cy - ry // 2, cx - rx // 6, cy - ry // 6], fill=(255, 245, 225))
        for cx in range(int(sw * 0.24), int(sw * 0.76), 12):
            col = (232, 68, 68) if (cx // 12) % 3 == 0 else ((246, 202, 64) if (cx // 12) % 3 == 1 else (58, 138, 224))
            d.ellipse([cx, int(sh * 0.82), cx + 7, int(sh * 0.89)], fill=col)

    elif scene == "la_quake":
        draw_vertical_gradient(d, 0, 0, sw, int(sh * 0.74), (104, 114, 154), (238, 162, 128))
        d.rectangle([0, int(sh * 0.74), sw, sh], fill=(64, 70, 82))
        d.arc([int(sw * 0.10), int(sh * 0.46), int(sw * 0.54), int(sh * 0.98)], 180, 360, fill=(244, 244, 248), width=5)
        d.arc([int(sw * 0.16), int(sh * 0.50), int(sw * 0.48), int(sh * 0.96)], 180, 360, fill=(230, 232, 240), width=4)
        d.rectangle([int(sw * 0.30), int(sh * 0.56), int(sw * 0.34), int(sh * 0.74)], fill=(240, 240, 246))
        d.rectangle([int(sw * 0.08), int(sh * 0.36), int(sw * 0.13), int(sh * 0.74)], fill=(78, 86, 102))
        d.polygon([(int(sw * 0.06), int(sh * 0.36)), (int(sw * 0.15), int(sh * 0.36)),
                   (int(sw * 0.13), int(sh * 0.42)), (int(sw * 0.08), int(sh * 0.42))], fill=(214, 228, 242))
        jx, jy = int(sw * 0.68), int(sh * 0.42)
        d.polygon([(jx - 38, jy + 12), (jx + 38, jy - 10), (jx + 44, jy - 4), (jx - 34, jy + 18)], fill=(244, 246, 250))
        d.polygon([(jx - 38, jy + 12), (jx - 48, jy - 6), (jx - 30, jy + 8)], fill=(28, 64, 138))
        d.polygon([(jx - 44, jy - 2), (jx - 38, jy + 10), (jx - 32, jy + 8)], fill=(198, 36, 42))
        d.polygon([(jx - 6, jy + 8), (jx + 14, jy + 22), (jx + 20, jy + 18), (jx + 6, jy + 4)], fill=(208, 216, 228))
        pts = [(0, int(sh * 0.87)), (int(sw * 0.32), int(sh * 0.87)), (int(sw * 0.37), int(sh * 0.78)),
               (int(sw * 0.41), int(sh * 0.95)), (int(sw * 0.46), int(sh * 0.68)), (int(sw * 0.50), int(sh * 0.97)),
               (int(sw * 0.55), int(sh * 0.76)), (int(sw * 0.60), int(sh * 0.91)), (int(sw * 0.65), int(sh * 0.87)), (sw, int(sh * 0.87))]
        d.line(pts, fill=(248, 86, 72), width=3)

    elif scene == "israel_pm":
        draw_vertical_gradient(d, 0, 0, sw, sh, (168, 196, 224), (234, 224, 204))
        d.rectangle([0, int(sh * 0.82), sw, sh], fill=(168, 158, 138))
        for tx in [int(sw * 0.10), int(sw * 0.16), int(sw * 0.84), int(sw * 0.90)]:
            d.polygon([(tx, int(sh * 0.44)), (tx - 9, int(sh * 0.82)), (tx + 9, int(sh * 0.82))], fill=(48, 86, 58))
        kx0, kx1 = int(sw * 0.22), int(sw * 0.78)
        mid = sw // 2
        d.line([(mid, int(sh * 0.16)), (mid, int(sh * 0.40))], fill=(90, 98, 110), width=3)
        d.rectangle([mid, int(sh * 0.17), mid + 24, int(sh * 0.29)], fill=(252, 252, 252), outline=(28, 88, 184), width=2)
        d.rectangle([kx0, int(sh * 0.44), kx1, int(sh * 0.82)], fill=(228, 214, 186), outline=(158, 142, 114), width=2)
        d.rectangle([kx0 - 6, int(sh * 0.40), kx1 + 6, int(sh * 0.46)], fill=(238, 226, 202), outline=(158, 142, 114), width=2)
        for cx in range(kx0 + 14, kx1 - 8, 22):
            d.rectangle([cx, int(sh * 0.46), cx + 8, int(sh * 0.82)], fill=(196, 180, 152))
        d.rectangle([int(sw * 0.38), int(sh * 0.86), int(sw * 0.62), int(sh * 0.94)], fill=(28, 88, 184))

    elif scene == "gaza_msf":
        draw_vertical_gradient(d, 0, 0, sw, sh, (146, 154, 166), (208, 198, 184))
        for sx, sy, sr in [(int(sw * 0.22), int(sh * 0.36), 22), (int(sw * 0.26), int(sh * 0.24), 26)]:
            d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(112, 114, 120))
        d.rectangle([int(sw * 0.06), int(sh * 0.48), int(sw * 0.24), int(sh * 0.86)], fill=(138, 132, 126))
        d.rectangle([int(sw * 0.78), int(sh * 0.52), int(sw * 0.94), int(sh * 0.86)], fill=(132, 126, 120))
        d.rectangle([0, int(sh * 0.84), sw, sh], fill=(178, 164, 142))
        cx0, cx1 = int(sw * 0.30), int(sw * 0.72)
        d.rectangle([cx0, int(sh * 0.44), cx1, int(sh * 0.86)], fill=(248, 246, 242), outline=(140, 136, 130), width=2)
        d.rectangle([cx0, int(sh * 0.44), cx1, int(sh * 0.52)], fill=(196, 34, 34))
        mx, my = (cx0 + cx1) // 2, int(sh * 0.66)
        d.rectangle([mx - 16, my - 5, mx + 16, my + 5], fill=(196, 34, 34))
        d.rectangle([mx - 5, my - 16, mx + 5, my + 16], fill=(196, 34, 34))

    elif scene == "falklands_oil":
        draw_vertical_gradient(d, 0, 0, sw, int(sh * 0.62), (138, 172, 206), (198, 216, 232))
        draw_vertical_gradient(d, 0, int(sh * 0.62), sw, sh, (26, 72, 114), (14, 42, 74))
        d.polygon([(0, int(sh * 0.62)), (int(sw * 0.16), int(sh * 0.52)), (int(sw * 0.30), int(sh * 0.62))], fill=(96, 118, 92))
        rx = int(sw * 0.47)
        d.rectangle([rx - 38, int(sh * 0.50), rx + 38, int(sh * 0.80)], fill=(72, 82, 96))
        d.rectangle([rx - 52, int(sh * 0.44), rx + 52, int(sh * 0.54)], fill=(96, 108, 124), outline=(48, 56, 68), width=2)
        d.rectangle([rx - 26, int(sh * 0.54), rx - 6, int(sh * 0.80)], fill=(26, 72, 114))
        d.rectangle([rx + 6, int(sh * 0.54), rx + 26, int(sh * 0.80)], fill=(26, 72, 114))
        d.polygon([(rx - 14, int(sh * 0.44)), (rx - 4, int(sh * 0.16)), (rx + 4, int(sh * 0.16)), (rx + 14, int(sh * 0.44))],
                  outline=(58, 66, 78), width=3)
        d.line([(rx + 30, int(sh * 0.44)), (rx + 46, int(sh * 0.28))], fill=(72, 80, 92), width=3)
        d.ellipse([rx + 42, int(sh * 0.18), rx + 58, int(sh * 0.30)], fill=(248, 134, 34))
        d.ellipse([rx + 46, int(sh * 0.21), rx + 54, int(sh * 0.28)], fill=(255, 218, 98))
        for wy in [0.72, 0.84, 0.93]:
            d.line([(int(sw * 0.12), int(sh * wy)), (int(sw * 0.88), int(sh * wy))], fill=(188, 218, 240), width=2)

    elif scene == "canary_boat":
        draw_vertical_gradient(d, 0, 0, sw, int(sh * 0.58), (76, 92, 122), (228, 138, 82))
        d.polygon([(0, int(sh * 0.58)), (int(sw * 0.18), int(sh * 0.36)), (int(sw * 0.36), int(sh * 0.58))], fill=(64, 68, 84))
        draw_vertical_gradient(d, 0, int(sh * 0.58), sw, sh, (24, 58, 104), (12, 34, 68))
        bx, by = int(sw * 0.58), int(sh * 0.66)
        d.polygon([(bx - 48, by - 4), (bx + 52, by - 4), (bx + 36, by + 16), (bx - 34, by + 16)],
                  fill=(178, 48, 38), outline=(242, 232, 218), width=2)
        for px in range(bx - 28, bx + 32, 14):
            d.ellipse([px, by - 16, px + 8, by - 6], fill=(34, 38, 48))
        d.arc([int(sw * 0.10), int(sh * 0.72), int(sw * 0.90), int(sh * 0.94)], 180, 360, fill=(154, 196, 232), width=3)

    elif scene == "hera_asteroid":
        draw_vertical_gradient(d, 0, 0, sw, sh, (10, 16, 32), (22, 32, 56))
        for idx in range(28):
            sx = (idx * 73 + 19) % (sw - 8) + 4
            sy = (idx * 47 + 11) % (sh - 8) + 4
            d.ellipse([sx, sy, sx + 2, sy + 2], fill=(216, 228, 252))
        d.arc([int(sw * 0.08), int(sh * 0.28), int(sw * 0.94), int(sh * 1.25)], 190, 338, fill=(84, 152, 236), width=3)
        ax, ay = int(sw * 0.70), int(sh * 0.58)
        d.ellipse([ax - 44, ay - 34, ax + 44, ay + 34], fill=(138, 134, 128), outline=(92, 88, 84), width=2)
        d.pieslice([ax - 42, ay - 22, ax - 4, ay + 18], 135, 245, fill=(68, 66, 68), outline=(176, 172, 164), width=2)
        d.ellipse([ax + 6, ay - 14, ax + 22, ay], fill=(112, 108, 102))
        hx, hy = int(sw * 0.28), int(sh * 0.52)
        d.polygon([(hx - 38, hy - 18), (hx - 12, hy - 8), (hx - 12, hy + 2), (hx - 38, hy - 8)], fill=(48, 118, 214), outline=(180, 214, 250))
        d.polygon([(hx + 12, hy + 4), (hx + 38, hy + 14), (hx + 38, hy + 24), (hx + 12, hy + 14)], fill=(48, 118, 214), outline=(180, 214, 250))
        d.rectangle([hx - 11, hy - 10, hx + 11, hy + 12], fill=(218, 178, 72), outline=(248, 224, 140), width=2)
        d.pieslice([hx + 8, hy - 12, hx + 24, hy + 8], 90, 270, fill=(232, 236, 244))

    elif scene == "russia_sub":
        draw_vertical_gradient(d, 0, 0, sw, int(sh * 0.60), (116, 136, 158), (186, 202, 218))
        d.polygon([(0, int(sh * 0.60)), (int(sw * 0.20), int(sh * 0.44)), (int(sw * 0.42), int(sh * 0.55)),
                   (int(sw * 0.72), int(sh * 0.42)), (sw, int(sh * 0.56)), (sw, int(sh * 0.60))], fill=(228, 236, 244))
        draw_vertical_gradient(d, 0, int(sh * 0.60), sw, sh, (26, 56, 86), (14, 34, 56))
        sx0, sx1, sy = int(sw * 0.10), int(sw * 0.90), int(sh * 0.68)
        d.ellipse([sx0, sy - 12, sx1, sy + 16], fill=(28, 34, 44))
        d.rectangle([int(sw * 0.36), sy - 28, int(sw * 0.50), sy - 6], fill=(28, 34, 44))
        d.line([(int(sw * 0.44), sy - 42), (int(sw * 0.44), sy - 28)], fill=(54, 62, 74), width=3)
        d.line([(sx0 + 10, sy + 8), (sx1 - 10, sy + 8)], fill=(176, 42, 42), width=3)
        d.line([(sx0 - 8, sy + 11), (sx1 + 8, sy + 11)], fill=(216, 234, 248), width=3)

    return img.resize((w, h), Image.Resampling.LANCZOS)


def paste_rounded_top(canvas: Image.Image, patch: Image.Image, x0: int, y0: int, radius: int) -> None:
    w, h = patch.size
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, w - 1, h + radius * 2], radius=radius, fill=255)
    md.rectangle([0, h - radius, w - 1, h - 1], fill=255)
    canvas.paste(patch, (x0, y0), mask)


def draw_pill_box(
    draw: ImageDraw.ImageDraw,
    x0: float,
    y0: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    bg: tuple,
    fg: tuple = (255, 255, 255),
    pad_x: float = 6.5,
    height: int = 15,
    radius: int = 7,
    outline: tuple | None = None,
) -> int:
    tw = draw.textlength(text, font=font)
    pw = int(round(tw + pad_x * 2))
    ix0, iy0 = int(round(x0)), int(round(y0))
    draw.rounded_rectangle([ix0, iy0, ix0 + pw, iy0 + height], radius=radius, fill=bg, outline=outline)
    draw.text((ix0 + pw / 2.0, iy0 + height / 2.0), text, font=font, fill=fg, anchor="mm")
    return pw


def draw_story_card(canvas: Image.Image, card: dict, x0: int, y0: int, w: int, h: int, is_hero: bool) -> None:
    draw = ImageDraw.Draw(canvas)
    radius = 8
    x1, y1 = x0 + w, y0 + h

    draw.rounded_rectangle([x0, y0 + 2, x1, y1 + 2], radius=radius, fill=(38, 46, 62))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=PALETTE["CARD_BG"], outline=PALETTE["CARD_BORDER"], width=1)

    scene_h = 78 if is_hero else 60
    scene_img = render_scene_illustration(card["scene"], w - 2, scene_h)
    paste_rounded_top(canvas, scene_img, x0 + 1, y0 + 1, radius=radius - 1)
    draw.line([(x0 + 1, y0 + scene_h), (x1 - 1, y0 + scene_h)], fill=PALETTE["CARD_BORDER"], width=1)

    loc_font = get_font("bold", 7.8 if not is_hero else 8.2)
    num_font = get_font("bold", 8.5 if not is_hero else 9.0)
    loc_tw = draw.textlength(card["loc"], font=loc_font)
    pill_x0 = x0 + 14
    pill_y0 = y0 + 5
    pill_h = 14
    pill_w = int(round(loc_tw + 15))
    draw.rounded_rectangle(
        [pill_x0, pill_y0, pill_x0 + pill_w, pill_y0 + pill_h],
        radius=7,
        fill=(18, 30, 48),
        outline=(224, 230, 240),
        width=1,
    )
    draw.text((pill_x0 + 8 + loc_tw / 2.0, pill_y0 + pill_h / 2.0), card["loc"], font=loc_font, fill=(255, 255, 255), anchor="mm")
    cx, cy, cr = x0 + 12, pill_y0 + pill_h // 2, 8
    draw.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=PALETTE["RED"], outline=(255, 255, 255), width=1)
    draw.text((cx, cy), str(card["num"]), font=num_font, fill=(255, 255, 255), anchor="mm")

    tag_font = get_font("bold", 7.5 if not is_hero else 8.0)
    tag_tw = draw.textlength(card["tag"], font=tag_font)
    tag_w = int(round(tag_tw + 11))
    tag_x0 = x1 - 5 - tag_w
    tag_bg = (178, 34, 34) if card["scene"] in URGENT_SCENES else (20, 32, 52)
    draw.rounded_rectangle(
        [tag_x0, pill_y0, tag_x0 + tag_w, pill_y0 + pill_h],
        radius=7,
        fill=tag_bg,
        outline=(232, 236, 242),
        width=1,
    )
    draw.text((tag_x0 + tag_w / 2.0, pill_y0 + pill_h / 2.0), card["tag"], font=tag_font, fill=(255, 255, 255), anchor="mm")

    pad = 8 if is_hero else 7
    inner_w = w - pad * 2
    cur_y = y0 + scene_h + 4

    kicker_font = get_font("bold", 8.5 if is_hero else 7.6)
    draw.text((x0 + pad, cur_y), card["kicker"], font=kicker_font, fill=card["kicker_col"])
    cur_y += 11 if is_hero else 10

    hl_target = 16.0 if is_hero else 11.5
    hl_min = 14.0 if is_hero else 10.0
    hl_font, hl_lines = fit_wrapped_text(draw, card["headline"], "bold", hl_target, hl_min, inner_w, max_lines=2)
    hl_step = 16.8 if is_hero else 12.2
    for ln in hl_lines[:2]:
        draw.text((x0 + pad, cur_y), ln, font=hl_font, fill=PALETTE["INK"])
        cur_y += hl_step
    cur_y += 2.0

    dk_target = 9.4 if is_hero else 8.4
    dk_min = 8.4 if is_hero else 7.6
    dk_font, dk_lines = fit_wrapped_text(draw, card["deck"], "regular", dk_target, dk_min, inner_w, max_lines=2)
    dk_step = 10.6 if is_hero else 9.8
    for ln in dk_lines[:2]:
        draw.text((x0 + pad, cur_y), ln, font=dk_font, fill=PALETTE["INK_BODY"])
        cur_y += dk_step
    cur_y += 2.0 if is_hero else 2.5

    why_prefix = "WHY IT MATTERS "
    why_sz = 8.6 if is_hero else 7.8
    while why_sz >= 7.0:
        wb_font = get_font("bold", why_sz)
        wr_font = get_font("regular", why_sz)
        if draw.textlength(why_prefix, font=wb_font) + draw.textlength(card["why"], font=wr_font) <= inner_w + 1.5:
            break
        why_sz -= 0.4
    pw_why = draw.textlength(why_prefix, font=wb_font)
    draw.text((x0 + pad, cur_y), why_prefix, font=wb_font, fill=PALETTE["CRIMSON"])
    draw.text((x0 + pad + pw_why, cur_y), card["why"], font=wr_font, fill=PALETTE["INK_BODY"])

    bot_y = y1 - 17
    src_font = get_font("regular", 8.2 if is_hero else 7.8)
    draw.text((x0 + pad, bot_y + 6.5), card["source"].upper(), font=src_font, fill=PALETTE["INK_MUTED"], anchor="lm")

    st_label = card["status"]
    st_font = get_font("bold", 7.6 if is_hero else 7.3)
    st_tw = draw.textlength(st_label, font=st_font)
    st_w = int(round(st_tw + 12))
    st_h = 13
    st_x0 = x1 - pad - st_w
    draw.rounded_rectangle([st_x0, bot_y, st_x0 + st_w, bot_y + st_h], radius=6, fill=STATUS_COLORS[st_label])
    draw.text((st_x0 + st_w / 2.0, bot_y + st_h / 2.0), st_label, font=st_font, fill=(255, 255, 255), anchor="mm")


def draw_day_in_numbers(canvas: Image.Image, x0: int, y0: int, w: int, h: int) -> None:
    draw = ImageDraw.Draw(canvas)
    x1, y1 = x0 + w, y0 + h
    draw.rounded_rectangle([x0, y0 + 2, x1, y1 + 2], radius=8, fill=(10, 18, 32))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=PALETTE["NAVY_PANEL"], outline=(44, 60, 86), width=1)

    hdr_font = get_font("bold", 10.5)
    draw.text((x0 + 11, y0 + 7), "THE DAY IN NUMBERS", font=hdr_font, fill=PALETTE["GOLD"])

    num_font = get_font("bold", 24.0)
    desc_font = get_font("regular", 8.4)
    line_spacing = 35.2
    start_y = y0 + 21.5

    for idx, (val_str, col_rgb, desc_str) in enumerate(DAY_NUMBERS):
        ry = start_y + idx * line_spacing
        if idx > 0:
            rule_y = int(round(ry - 1.2))
            draw.line([(x0 + 11, rule_y), (x1 - 11, rule_y)], fill=(42, 58, 84), width=1)
        draw.text((x0 + 11, ry - 2.2), val_str, font=num_font, fill=col_rgb)
        desc_y = ry + 22.0 + 2.0
        d_fnt = desc_font
        if draw.textlength(desc_str, font=d_fnt) > w - 20:
            d_fnt = get_font("regular", 7.9)
        draw.text((x0 + 11, desc_y), desc_str, font=d_fnt, fill=PALETTE["CREAM_TEXT"])


def draw_also_section(canvas: Image.Image, x0: int, y0: int, w: int) -> None:
    draw = ImageDraw.Draw(canvas)
    hdr_font = get_font("bold", 10.4)
    title = "ALSO ON SATURDAY 28 NOVEMBER — 29 MORE STORIES, EACH WITH ITS SOURCE"
    draw.text((x0, y0), title, font=hdr_font, fill=PALETTE["INK"])

    rule_y = y0 + 16
    draw.line([(x0, rule_y), (x0 + w, rule_y)], fill=PALETTE["RULE_DARK"], width=2)

    col_splits = [ALSO_STORIES[0:10], ALSO_STORIES[10:20], ALSO_STORIES[20:29]]
    col_gap = 12
    col_w = (w - col_gap * 2) / 3.0
    row_h = 19.0
    list_top = rule_y + 4
    list_bot = int(round(list_top + 10 * row_h - 2))

    for c_idx in (1, 2):
        sep_x = int(round(x0 + c_idx * col_w + (c_idx - 0.5) * col_gap))
        draw.line([(sep_x, list_top + 1), (sep_x, list_bot)], fill=PALETTE["RULE_DARK"], width=1)

    num_font = get_font("bold", 7.6)
    for c_idx, items in enumerate(col_splits):
        cx0 = x0 + c_idx * (col_w + col_gap)
        max_text_w = col_w - 17.5
        for r_idx, (num, _v1_id, place_bold, summary, source, badge_col) in enumerate(items):
            ry = list_top + r_idx * row_h
            cy = ry + row_h / 2.0 - 0.5

            if r_idx < 9:
                div_y = int(round(ry + row_h - 1))
                draw.line([(int(round(cx0)), div_y), (int(round(cx0 + col_w - 2)), div_y)], fill=(158, 150, 136), width=1)

            bx, by, br = cx0 + 7.0, cy, 6.8
            draw.ellipse([bx - br, by - br, bx + br, by + br], fill=badge_col)
            draw.text((bx, by), str(num), font=num_font, fill=(255, 255, 255), anchor="mm")

            tx = cx0 + 16.5
            sz = 8.4
            src_part = f" ({source})"
            sum_part = f" {summary}"
            while sz >= 6.8:
                fb = get_font("bold", sz)
                fr = get_font("regular", sz)
                fs = get_font("regular", max(6.6, sz - 0.5))
                tot = (
                    draw.textlength(place_bold, font=fb)
                    + draw.textlength(sum_part, font=fr)
                    + draw.textlength(src_part, font=fs)
                )
                if tot <= max_text_w + 1.0:
                    break
                sz -= 0.3

            draw.text((tx, cy), place_bold, font=fb, fill=PALETTE["INK"], anchor="lm")
            tx += draw.textlength(place_bold, font=fb)
            draw.text((tx, cy), sum_part, font=fr, fill=PALETTE["INK_BODY"], anchor="lm")
            tx += draw.textlength(sum_part, font=fr)
            draw.text((tx, cy), src_part, font=fs, fill=PALETTE["INK_MUTED"], anchor="lm")


WORLD_POLYGONS = [
    [(-166, 66), (-150, 71), (-125, 70), (-95, 68), (-80, 63), (-62, 58), (-55, 48), (-68, 44),
     (-75, 36), (-81, 26), (-88, 29), (-97, 26), (-96, 19), (-84, 10), (-78, 8), (-85, 11),
     (-94, 16), (-105, 20), (-114, 29), (-122, 37), (-125, 49), (-138, 59), (-154, 58), (-164, 61)],
    [(-54, 60), (-42, 60), (-22, 70), (-18, 76), (-52, 76), (-60, 68)],
    [(-78, 9), (-62, 10), (-50, 1), (-35, -6), (-39, -18), (-48, -28), (-58, -38),
     (-66, -48), (-72, -54), (-75, -46), (-71, -30), (-76, -14), (-81, -4)],
    [(-61, -51), (-58, -51), (-58, -52.5), (-61, -52.5)],
    [(-10, 52), (-6, 58), (1, 58), (2, 51), (-6, 50)],
    [(-9, 37), (-9, 43), (-2, 44), (-5, 48), (3, 51), (9, 55), (6, 61), (16, 69), (28, 71),
     (42, 68), (58, 70), (74, 72), (104, 75), (140, 73), (178, 70), (178, 65), (162, 59),
     (141, 53), (132, 43), (129, 35), (122, 39), (122, 31), (118, 24), (109, 21), (105, 10),
     (101, 3), (96, 16), (89, 22), (83, 16), (77, 8), (72, 20), (66, 25), (56, 27), (50, 29),
     (59, 23), (54, 16), (44, 13), (35, 30), (36, 36), (27, 38), (29, 41), (38, 44), (34, 46),
     (29, 45), (24, 38), (20, 40), (14, 45), (16, 39), (12, 42), (8, 44), (3, 42), (-5, 36)],
    [(-17, 15), (-13, 28), (-6, 35), (10, 37), (12, 33), (25, 32), (33, 31), (42, 12), (51, 12),
     (41, -3), (40, -15), (33, -26), (26, -34), (18, -34), (14, -22), (12, -6), (9, 4), (-8, 5), (-16, 11)],
    [(44, -25), (47, -13), (50, -15), (47, -25)],
    [(96, 5), (105, -6), (114, -8), (106, -3)],
    [(109, 1), (117, 6), (118, -3), (111, -3)],
    [(120, 22), (122, 25.5), (121.5, 22)],
    [(130, 32), (136, 35), (141, 41), (145, 44), (141, 37), (133, 33)],
    [(114, -22), (122, -17), (132, -12), (142, -11), (149, -20), (153, -28), (150, -37),
     (143, -39), (136, -35), (129, -32), (116, -34), (114, -27)],
    [(167, -46), (175, -37), (178, -39), (170, -46)],
]


def project_lon_lat(lon: float, lat: float, w: float, h: float) -> tuple[float, float]:
    lon_min, lon_max = -168.0, 180.0
    lat_min, lat_max = -60.0, 76.0
    px = (lon - lon_min) / (lon_max - lon_min) * w
    py = (lat_max - lat) / (lat_max - lat_min) * h
    return px, py


def compute_map_pins(map_x0: int, map_y0: int, map_w: int, map_h: int) -> list[dict]:
    """Compute screen coordinates for all 13 pins with Europe/Levant spreading and >=15px spacing."""
    manual_offsets = {
        3: (-5.0, -3.5),
        8: (7.5, -5.5),
        9: (-10.0, 6.5),
        2: (2.5, 3.0),
        4: (4.0, -2.0),
        13: (0.0, 2.5),
        10: (0.0, -2.5),
    }

    pins = []
    for c in PICTURE_CARDS:
        num = c["num"]
        if c["lat"] is None or c["lon"] is None:
            pins.append({
                "num": num,
                "x": map_x0 + 15.0,
                "y": map_y0 + 14.0,
                "anchor_x": None,
                "anchor_y": None,
                "is_space": True,
                "color": PIN_COLORS[num],
            })
        else:
            rx, ry = project_lon_lat(c["lon"], c["lat"], map_w, map_h)
            ax, ay = map_x0 + rx, map_y0 + ry
            dx, dy = manual_offsets.get(num, (0.0, 0.0))
            px = max(map_x0 + 10.0, min(map_x0 + map_w - 10.0, ax + dx))
            py = max(map_y0 + 10.0, min(map_y0 + map_h - 10.0, ay + dy))
            pins.append({
                "num": num,
                "x": px,
                "y": py,
                "anchor_x": ax,
                "anchor_y": ay,
                "is_space": False,
                "color": PIN_COLORS[num],
            })

    target_dist = 16.8
    for _step in range(80):
        moved = False
        for i in range(len(pins)):
            for j in range(i + 1, len(pins)):
                if pins[i]["is_space"] or pins[j]["is_space"]:
                    continue
                dx = pins[j]["x"] - pins[i]["x"]
                dy = pins[j]["y"] - pins[i]["y"]
                dist = math.hypot(dx, dy)
                if dist < target_dist:
                    ux, uy = (1.0, 0.0) if dist < 1e-6 else (dx / dist, dy / dist)
                    push = (target_dist - dist) * 0.52
                    pins[i]["x"] = max(map_x0 + 10.0, min(map_x0 + map_w - 10.0, pins[i]["x"] - ux * push))
                    pins[i]["y"] = max(map_y0 + 10.0, min(map_y0 + map_h - 10.0, pins[i]["y"] - uy * push))
                    pins[j]["x"] = max(map_x0 + 10.0, min(map_x0 + map_w - 10.0, pins[j]["x"] + ux * push))
                    pins[j]["y"] = max(map_y0 + 10.0, min(map_y0 + map_h - 10.0, pins[j]["y"] + uy * push))
                    moved = True
        if not moved:
            break

    min_d = float("inf")
    for i in range(len(pins)):
        for j in range(i + 1, len(pins)):
            d = math.hypot(pins[j]["x"] - pins[i]["x"], pins[j]["y"] - pins[i]["y"])
            min_d = min(min_d, d)
    assert min_d >= 15.0, f"Map pin minimum spacing {min_d:.2f}px violates 15px requirement"
    return pins


def draw_world_map_section(canvas: Image.Image, x0: int, y0: int, w: int) -> list[dict]:
    draw = ImageDraw.Draw(canvas)
    hdr_font = get_font("bold", 10.4)
    sub_font = get_font("italic", 8.8)
    draw.text((x0, y0), "WHERE IT HAPPENED", font=hdr_font, fill=PALETTE["INK"])
    draw.text((x0 + w, y0 + 1), "pins = picture stories", font=sub_font, fill=PALETTE["INK_MUTED"], anchor="ra")

    rule_y = y0 + 16
    draw.line([(x0, rule_y), (x0 + w, rule_y)], fill=PALETTE["RULE_DARK"], width=2)

    map_x0, map_y0 = x0, rule_y + 5
    map_w, map_h = w, 142

    sw, sh = map_w * 2, map_h * 2
    m_img = Image.new("RGB", (sw, sh), (214, 228, 240))
    md = ImageDraw.Draw(m_img)

    for lon_g in range(-120, 180, 60):
        gx, _ = project_lon_lat(lon_g, 0, sw, sh)
        md.line([(gx, 0), (gx, sh)], fill=(198, 214, 228), width=1)
    for lat_g in (-30, 0, 30, 60):
        _, gy = project_lon_lat(0, lat_g, sw, sh)
        md.line([(0, gy), (sw, gy)], fill=(194, 210, 225) if lat_g == 0 else (200, 215, 228), width=2 if lat_g == 0 else 1)

    for poly in WORLD_POLYGONS:
        pts = [project_lon_lat(lon, lat, sw, sh) for lon, lat in poly]
        md.polygon(pts, fill=(184, 204, 182), outline=(142, 166, 144))

    map_base = m_img.resize((map_w, map_h), Image.Resampling.LANCZOS)
    canvas.paste(map_base, (map_x0, map_y0))
    draw.rectangle([map_x0, map_y0, map_x0 + map_w, map_y0 + map_h], outline=PALETTE["RULE_DARK"], width=1)

    sp_x0, sp_y0, sp_w, sp_h = map_x0 + 4, map_y0 + 3, 68, 21
    draw.rounded_rectangle([sp_x0, sp_y0, sp_x0 + sp_w, sp_y0 + sp_h], radius=10, fill=(18, 30, 52), outline=(230, 236, 246), width=1)
    sp_font = get_font("italic", 8.2)
    draw.text((sp_x0 + 38, sp_y0 + sp_h / 2.0), "space", font=sp_font, fill=(214, 228, 248), anchor="mm")
    draw.arc([sp_x0 + 49, sp_y0 + 5, sp_x0 + 64, sp_y0 + 16], 0, 360, fill=(120, 168, 232), width=1)
    draw.ellipse([sp_x0 + 54, sp_y0 + 7, sp_x0 + 60, sp_y0 + 13], fill=(168, 164, 158))

    pins = compute_map_pins(map_x0, map_y0, map_w, map_h)

    for p in pins:
        if not p["is_space"] and p["anchor_x"] is not None:
            if math.hypot(p["x"] - p["anchor_x"], p["y"] - p["anchor_y"]) > 3.5:
                draw.line([(p["anchor_x"], p["anchor_y"]), (p["x"], p["y"])], fill=(64, 70, 82), width=1)
                draw.ellipse([p["anchor_x"] - 1.5, p["anchor_y"] - 1.5, p["anchor_x"] + 1.5, p["anchor_y"] + 1.5], fill=(42, 46, 54))

    pin_r = 7.4
    ring_r = pin_r + 1.4
    pin_font = get_font("bold", 9.0)
    for p in sorted(pins, key=lambda item: item["num"]):
        px, py = p["x"], p["y"]
        draw.ellipse([px - ring_r, py - ring_r, px + ring_r, py + ring_r], fill=(255, 255, 255))
        draw.ellipse([px - pin_r, py - pin_r, px + pin_r, py + pin_r], fill=p["color"])
        draw.text((px, py), str(p["num"]), font=pin_font, fill=(255, 255, 255), anchor="mm")

    leg_lines = [
        "1 Taipei · 2 Gulf of Oman · 3 Dnipro · 4 Kunar · 5 Melbourne",
        "6 New York · 7 Los Angeles · 8 Jerusalem · 9 Gaza City · 10 Falklands",
        "11 Canary Is. · 12 Dimorphos (ESA space) · 13 N. Russia",
    ]
    leg_y0 = map_y0 + map_h + 5.0
    leg_spacing = 13.5
    leg_font = get_font("regular", 7.9)
    for idx, line in enumerate(leg_lines):
        f_use = leg_font
        if draw.textlength(line, font=f_use) > w + 2:
            f_use = get_font("regular", 7.5)
        draw.text((x0, leg_y0 + idx * leg_spacing), line, font=f_use, fill=PALETTE["INK_BODY"])

    return pins


def draw_footer(canvas: Image.Image) -> None:
    draw = ImageDraw.Draw(canvas)
    margin = 16
    x0, x1 = margin, WIDTH - margin

    box_y0, box_y1 = 945, 982
    draw.rounded_rectangle([x0, box_y0, x1, box_y1], radius=5, fill=PALETTE["STRIP_BG"], outline=PALETTE["RULE_DARK"], width=1)

    badge_font = get_font("bold", 8.2)
    bw = draw_pill_box(draw, x0 + 8, box_y0 + 5, "DATE CHECK", badge_font, PALETTE["RED"], pad_x=7.0, height=14, radius=4)

    dc_main = "Every story on this page happened or was reported on Saturday 28 November 2026 (Holodomor Memorial Day, 4th Saturday of Nov)."
    dc_bold_font = get_font("bold", 9.2)
    draw.text((x0 + 8 + bw + 8, box_y0 + 12), dc_main, font=dc_bold_font, fill=PALETTE["INK"], anchor="lm")

    dc_sub = (
        "Date boundaries: Macy's Parade delayed 2 days from Thu 26 Nov storm · "
        "Black Friday price war Fri 27 Nov (Sat retail follow-up) · "
        "Spain election opens Sun 29 Nov (Sat reflection eve)."
    )
    dc_sub_font = get_font("regular", 8.3)
    draw.text((x0 + 8, box_y0 + 28), dc_sub, font=dc_sub_font, fill=PALETTE["INK_BODY"], anchor="lm")

    hs_y = 995
    hs_hdr_font = get_font("bold", 8.5)
    hs_pill_font = get_font("bold", 7.5)
    hs_desc_font = get_font("regular", 8.2)
    cur_x = float(x0)
    hs_label = "HOW SURE:"
    draw.text((cur_x, hs_y), hs_label, font=hs_hdr_font, fill=PALETTE["INK"], anchor="lm")
    cur_x += draw.textlength(hs_label, font=hs_hdr_font) + 10.0

    how_sure_items = [
        ("OFFICIAL", "court/agency or aid-body record"),
        ("CONFIRMED", "major wire or multi-outlet report"),
        ("REPORTED", "single named outlet dispatch"),
        ("CLAIM", "single source or party statement, attributed"),
    ]
    for st_key, st_desc in how_sure_items:
        pw = draw_pill_box(draw, cur_x, hs_y - 6.5, st_key, hs_pill_font, STATUS_COLORS[st_key], pad_x=5.5, height=13, radius=4)
        cur_x += pw + 5.0
        draw.text((cur_x, hs_y), st_desc, font=hs_desc_font, fill=PALETTE["INK_BODY"], anchor="lm")
        cur_x += draw.textlength(st_desc, font=hs_desc_font) + 10.0

    fn_text = (
        "Sources (all 14 in v1): AP, Reuters, USGS, ITLOS, ESA, MSF, UKMTO, ABC, Dawn, "
        "Japan Times, The Hindu, NDTV, The Hear, Open Chronicle. Original deterministic vector art & map."
    )
    fn_font = get_font("regular", 8.5)
    draw.text((WIDTH / 2.0, 1014.0), fn_text, font=fn_font, fill=PALETTE["INK_MUTED"], anchor="mm")


def render_front_page() -> Image.Image:
    verify_story_integrity()

    canvas = Image.new("RGB", (WIDTH, HEIGHT), PALETTE["PAPER"])
    draw = ImageDraw.Draw(canvas)
    margin = 16

    draw.rectangle([0, 0, WIDTH, 22], fill=PALETTE["NAVY_DARK"])
    left_mast_font = get_font("bold", 11.0)
    right_mast_font = get_font("bold", 9.4)
    draw.text((margin, 11.0), "THE WORLD IN ONE DAY", font=left_mast_font, fill=PALETTE["CREAM_TEXT"], anchor="lm")
    top_summary = "42 STORIES · 10 REGIONS · 13 DRAWN SCENES · 14 SOURCES · 11 FIELDS — ALL FROM SATURDAY 28 NOVEMBER 2026"
    draw.text((WIDTH - margin, 11.0), top_summary, font=right_mast_font, fill=PALETTE["GOLD"], anchor="rm")

    title_font = get_font("bold", 56.0)
    draw.text((WIDTH / 2.0, 53.0), "Saturday 28 November 2026", font=title_font, fill=PALETTE["INK"], anchor="mm")
    draw.line([(margin, 85), (WIDTH - margin, 85)], fill=PALETTE["RULE_DARK"], width=1)

    lede_text = (
        "KMT holds Taipei as warplanes circle · US disables ship off Oman & 162 drones hit Ukraine · "
        "100th Macy's Parade, LAX M5.0 quake"
    )
    lede_font = get_font("italic", 14.2)
    draw.text((WIDTH / 2.0, 97.5), lede_text, font=lede_font, fill=PALETTE["CRIMSON"], anchor="mm")

    pill_font = get_font("bold", 9.0)
    pill_pad_x = 8.0
    pill_gap = 6
    pill_h = 17
    pill_widths = [int(round(draw.textlength(lbl, font=pill_font) + pill_pad_x * 2)) for lbl, _ in REGION_PILLS]
    total_pills_w = sum(pill_widths) + pill_gap * (len(REGION_PILLS) - 1)
    px = (WIDTH - total_pills_w) / 2.0
    py = 111
    for (lbl, col_rgb), pw in zip(REGION_PILLS, pill_widths):
        ix = int(round(px))
        draw.rounded_rectangle([ix, py, ix + pw, py + pill_h], radius=8, fill=col_rgb)
        draw.text((ix + pw / 2.0, py + pill_h / 2.0), lbl, font=pill_font, fill=(255, 255, 255), anchor="mm")
        px += pw + pill_gap

    utc_y0, utc_y1 = 133, 153
    draw.rounded_rectangle([margin, utc_y0, WIDTH - margin, utc_y1], radius=4, fill=PALETTE["UTC_BAR_BG"])
    utc_mid_y = (utc_y0 + utc_y1) / 2.0
    utc_hdr_font = get_font("bold", 9.0)
    utc_lbl_font = get_font("bold", 8.8)
    utc_txt_font = get_font("regular", 8.8)

    hdr_str = "SATURDAY IN UTC"
    draw.text((margin + 8, utc_mid_y), hdr_str, font=utc_hdr_font, fill=PALETTE["GOLD"], anchor="lm")
    div_x = int(round(margin + 8 + draw.textlength(hdr_str, font=utc_hdr_font) + 7))
    draw.line([(div_x, utc_y0 + 4), (div_x, utc_y1 - 4)], fill=(84, 102, 128), width=1)

    avail_x0 = div_x + 8.0
    avail_x1 = WIDTH - margin - 8.0
    item_widths = []
    for u_lbl, u_desc in UTC_ITEMS:
        w_i = draw.textlength(u_lbl + " ", font=utc_lbl_font) + draw.textlength(u_desc, font=utc_txt_font)
        item_widths.append(w_i)
    gap_utc = (avail_x1 - avail_x0 - sum(item_widths)) / (len(UTC_ITEMS) - 1)

    ux = avail_x0
    for idx, ((u_lbl, u_desc), iw) in enumerate(zip(UTC_ITEMS, item_widths)):
        lbl_w = draw.textlength(u_lbl + " ", font=utc_lbl_font)
        draw.text((ux, utc_mid_y), u_lbl + " ", font=utc_lbl_font, fill=PALETTE["GOLD"], anchor="lm")
        draw.text((ux + lbl_w, utc_mid_y), u_desc, font=utc_txt_font, fill=PALETTE["CREAM_TEXT"], anchor="lm")
        if idx < len(UTC_ITEMS) - 1:
            dot_x = ux + iw + gap_utc / 2.0
            draw.text((dot_x, utc_mid_y), "·", font=utc_lbl_font, fill=(148, 164, 188), anchor="mm")
        ux += iw + gap_utc

    row1_y, row1_h = 159, 202
    hero_w, hero_gap = 242, 8
    for idx in range(3):
        hx = margin + idx * (hero_w + hero_gap)
        draw_story_card(canvas, PICTURE_CARDS[idx], hx, row1_y, hero_w, row1_h, is_hero=True)

    numbers_x = margin + 3 * (hero_w + hero_gap)
    numbers_w = (WIDTH - margin) - numbers_x
    draw_day_in_numbers(canvas, numbers_x, row1_y, numbers_w, row1_h)

    small_w, small_gap, small_h = 192, 8, 171
    row2_y = row1_y + row1_h + 8
    for idx in range(5):
        sx = margin + idx * (small_w + small_gap)
        draw_story_card(canvas, PICTURE_CARDS[3 + idx], sx, row2_y, small_w, small_h, is_hero=False)

    row3_y = row2_y + small_h + 8
    for idx in range(5):
        sx = margin + idx * (small_w + small_gap)
        draw_story_card(canvas, PICTURE_CARDS[8 + idx], sx, row3_y, small_w, small_h, is_hero=False)

    lower_y = row3_y + small_h + 9
    also_w = 684
    draw_also_section(canvas, margin, lower_y, also_w)

    map_x = margin + also_w + 12
    map_w = (WIDTH - margin) - map_x
    draw_world_map_section(canvas, map_x, lower_y, map_w)

    draw_footer(canvas)

    return canvas


def resolve_output_path() -> Path:
    if len(sys.argv) > 1 and sys.argv[1].strip():
        arg = Path(sys.argv[1].strip())
        return arg if arg.suffix.lower() == ".png" else arg / "entry.png"
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if env_dir:
        return Path(env_dir) / "entry.png"
    return Path("/tmp/mf-v3-carbon/output/entry.png")


def main() -> None:
    out_path = resolve_output_path()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img = render_front_page()
    assert img.size == (WIDTH, HEIGHT), f"Unexpected dimensions: {img.size}"
    img.save(out_path, format="PNG", optimize=True, compress_level=9)
    byte_len = out_path.stat().st_size
    assert byte_len <= 1024 * 1024, f"Output PNG exceeds 1 MiB limit: {byte_len} bytes"
    print(f"Wrote {out_path} ({img.size[0]}x{img.size[1]}, {byte_len} bytes)")


if __name__ == "__main__":
    main()
