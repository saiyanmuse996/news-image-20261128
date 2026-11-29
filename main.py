#!/usr/bin/env python3
"""Generate a deterministic 1024x1024 PNG newspaper front page for Saturday 28 Nov 2026 (v2.1)."""

from __future__ import annotations

import io
import math
import os
import struct
import zlib
from pathlib import Path

try:
    if os.environ.get("MAKEFUN_FORCE_FALLBACK") == "1":
        raise ImportError("Forced stdlib fallback via MAKEFUN_FORCE_FALLBACK=1")
    from PIL import Image, ImageDraw, ImageFont

    HAS_PIL = True
except Exception:
    HAS_PIL = False

WIDTH = 1024
HEIGHT = 1024
SS = 3  # 3x3 (9-sample) MSAA supersampling for PIL vector graphics

# =============================================================================
# EDITORIAL BROADSHEET PALETTE (RGB / RGBA)
# =============================================================================
PAPER = (248, 243, 233)
CARD_BG = (255, 253, 248)
CARD_BORDER = (210, 202, 188)
CARD_SHADOW = (30, 26, 20, 22)
STRIP_BG = (238, 230, 214)
NAVY_DARK = (18, 32, 56)
NAVY_PANEL = (20, 33, 54)
UTC_BAR_BG = (26, 38, 56)
INK = (22, 22, 26)
INK_BODY = (46, 46, 52)
INK_MUTED = (104, 100, 94)
RULE_LIGHT = (204, 196, 182)
RULE_DARK = (132, 124, 112)

CRIMSON = (164, 28, 28)
RED = (185, 28, 28)
BLUE = (29, 78, 216)
GOLD = (242, 202, 104)
CREAM_TEXT = (248, 244, 234)

# Status badge palette (HOW SURE)
BADGE_STYLES: dict[str, tuple[tuple[int, int, int], tuple[int, int, int]]] = {
    "OFFICIAL": ((22, 108, 66), (255, 255, 255)),
    "CONFIRMED": ((28, 86, 176), (255, 255, 255)),
    "REPORTED": ((186, 116, 18), (255, 255, 255)),
    "CLAIM": ((184, 42, 34), (255, 255, 255)),
}

# =============================================================================
# VERBATIM v1 STORY DATA (42 stories, 11 sections, 14 sources — UNCHANGED)
# =============================================================================
HERO_SECTION_TITLE = "LEAD STORIES"

HERO_STORIES = [
    {
        "accent": RED,
        "kicker": "IRAN BLOCKADE - GULF OF OMAN",
        "source": "[AP]",
        "headline": "US HALTS IRAN SHIP",
        "deck": (
            "US forces disabled a Palau-flagged ship in the Gulf of Oman "
            "over Iran's port blockade; Iran vowed to resist."
        ),
    },
    {
        "accent": BLUE,
        "kicker": "MACY'S PARADE - NEW YORK",
        "source": "[AP]",
        "headline": "100TH MACY'S PARADE",
        "deck": (
            "NYC staged its 1st weather-delayed Parade 2 days after "
            "a nor'easter, with 100 balloons and 1,000 clowns."
        ),
    },
    {
        "accent": RED,
        "kicker": "CALIFORNIA QUAKE - SO. CALIF.",
        "source": "[USGS]",
        "headline": "5.0 QUAKE HITS LAX",
        "deck": (
            "Off Manhattan Beach, 2nd shock & aftershocks followed; "
            "LAX glass shattered, Delta jet aborted landing."
        ),
    },
]

COLUMN_SECTIONS = [
    [
        {
            "title": "MIDDLE EAST",
            "accent": RED,
            "stories": [
                (
                    RED,
                    "GAZA CLINIC",
                    "[MSF]",
                    "2 MSF Clinic Guards Killed",
                    "MSF sought Gaza strike probe; Hamas chief's son survived.",
                ),
                (
                    BLUE,
                    "ISRAEL POLITICS",
                    "[Reuters]",
                    "Netanyahu Unity PM Offer",
                    "Offered Gadi Eisenkot a rotation to serve first as unity PM.",
                ),
                (
                    RED,
                    "RED SEA",
                    "[UKMTO]",
                    "Crew Safe Off Yemen Coast",
                    "Vessel resumed its journey after armed boarding off Yemen.",
                ),
                (
                    BLUE,
                    "KUWAIT-IRAN - DRONE ATTACK ROW",
                    "[NDTV]",
                    "Kuwait Summons Iran Envoy",
                    "Kuwait summoned Iran's envoy after a drone attack killed 2.",
                ),
                (
                    RED,
                    "IRAQ-IRAN - TEHRAN TALKS",
                    "[Open Chronicle]",
                    "Iraq Envoy in Tehran",
                    "Iraq's adviser in Tehran; Iran urged Baghdad to resist US.",
                ),
            ],
        },
        {
            "title": "EUROPE",
            "accent": BLUE,
            "stories": [
                (
                    RED,
                    "UK CYBER",
                    "[Reuters]",
                    "Attack Hits UK DWP Portals",
                    "Work & Pensions went offline; benefit payments run normally.",
                ),
                (
                    BLUE,
                    "FRANCE RATINGS",
                    "[Reuters]",
                    "S&P Holds France at A+",
                    "Negative outlook kept; Paris holds 5% 2027 deficit target.",
                ),
                (
                    RED,
                    "SPAIN & CANARIES",
                    "[Dawn]",
                    "Spain Poll Eve; Boat Deaths",
                    "Spain reflects before Sunday vote; 8 dead on Canary boat.",
                ),
                (
                    BLUE,
                    "SERBIA",
                    "[Dawn]",
                    "Students Pick Poll Nominee",
                    "Victorious students picked an academic for president.",
                ),
                (
                    RED,
                    "GERMANY & POLAND",
                    "[The Hear]",
                    "BSW Vote & Poland Buffer",
                    "Dresden BSW rejected AfD split; Poland kept Belarus zone.",
                ),
                (
                    RED,
                    "TIRANA & TBILISI",
                    "[Open Chronicle]",
                    "Albania & Georgia Protests",
                    "Tirana crowds urged PM Rama to quit; Georgia rallies went on.",
                ),
            ],
        },
        {
            "title": "ASIA-PACIFIC",
            "accent": RED,
            "stories": [
                (
                    BLUE,
                    "TAIWAN VOTE",
                    "[Reuters]",
                    "KMT Holds Taipei in Poll",
                    "KMT kept Taipei as China sent warplanes around the island.",
                ),
                (
                    RED,
                    "AUSTRALIA",
                    "[ABC]",
                    "Coalition Wins Victoria",
                    "Ended 12 yrs of Labor; Jess Wilson 1st woman elected premier.",
                ),
                (
                    BLUE,
                    "INDIA LOK SABHA",
                    "[The Hindu]",
                    "INDIA Bloc Hits Seat Plan",
                    "Gandhi calls 850-seat Lok Sabha bill a BJP escape plan.",
                ),
                (
                    BLUE,
                    "KOREA & CHINA",
                    "[Japan Times]",
                    "Seoul Eyes Kim China Trip",
                    "Seoul monitors signs of a possible China visit by Kim.",
                ),
                (
                    RED,
                    "KUNAR & MYANMAR",
                    "[AP]",
                    "School Blast & Junta Raids",
                    "Kunar blast killed 7, injured 97; Myanmar civilian raids cited.",
                ),
            ],
        },
    ],
    [
        {
            "title": "AMERICAS",
            "accent": BLUE,
            "stories": [
                (
                    BLUE,
                    "FALKLANDS",
                    "[ITLOS]",
                    "Tribunal Backs Oil, 18-3",
                    "Rejected Argentina bid to halt Falklands oil drilling 18-3.",
                ),
                (
                    BLUE,
                    "INDIA-US TRADE",
                    "[Reuters]",
                    "India, US Near Trade Pact",
                    "India and the US are close to concluding a bilateral deal.",
                ),
                (
                    RED,
                    "CANADA",
                    "[Dawn]",
                    "Quebec Symbols Ban Upheld",
                    "Court upheld Quebec ban on display of religious symbols.",
                ),
                (
                    RED,
                    "MEXICO-US - CROSS-BORDER SECURITY",
                    "[Open Chronicle]",
                    "Cartel Push Joint",
                    "Mexico and the US wage a joint fight against cartels.",
                ),
                (
                    BLUE,
                    "UN - RAPPORTEUR",
                    "[Open Chronicle]",
                    "UN Envoy in Mexico",
                    "UN expert Albanese in Mexico after Costa Rica denied entry.",
                ),
            ],
        },
        {
            "title": "RUSSIA AND SECURITY",
            "accent": RED,
            "stories": [
                (
                    RED,
                    "UKRAINE",
                    "[AP]",
                    "162 Drones Hit Ukraine",
                    "Dnipro hit on Holodomor; Zelenskyy hit Trump on Putin line.",
                ),
                (
                    BLUE,
                    "MEDITERRANEAN",
                    "[Japan Times]",
                    "Libya Flotilla Turns Back",
                    "Russian flotilla bound for Libya turned back as ship sank.",
                ),
                (
                    RED,
                    "RUSSIAN NAVY",
                    "[NDTV]",
                    "Putin Unveils Nuclear Sub",
                    "Putin unveiled a new nuclear submarine on Saturday.",
                ),
                (
                    BLUE,
                    "US-RUSSIA",
                    "[Dawn]",
                    "Trump on Putin Pullback",
                    "Trump said he asked Putin to pull back all over Europe.",
                ),
            ],
        },
        {
            "title": "AFRICA",
            "accent": BLUE,
            "stories": [
                (
                    RED,
                    "SOMALIA",
                    "[Open Chronicle]",
                    "AU Backs Somalia Borders",
                    "African Union rejected interference in Somalia's integrity.",
                ),
                (
                    BLUE,
                    "SOUTH SUDAN",
                    "[Open Chronicle]",
                    "Voter Roll Drive Starts",
                    "Voter registration began ahead of uncertain elections.",
                ),
                (
                    RED,
                    "NIGERIA",
                    "[Open Chronicle]",
                    "2027 Mock Vote Glitches",
                    "Low turnout and glitches hit mock voting for 2027 polls.",
                ),
            ],
        },
    ],
    [
        {
            "title": "TECH AND CYBER",
            "accent": RED,
            "stories": [
                (
                    BLUE,
                    "OPENAI V APPLE",
                    "[Reuters]",
                    "OpenAI Counterclaim vs Apple",
                    "Alleged Apple pushed suppliers & misused confidential info.",
                ),
                (
                    RED,
                    "USAF CLOUD",
                    "[AP]",
                    "Air Force Cloud Breached",
                    "Hackers breached the USAF flagship Cloud One platform.",
                ),
                (
                    RED,
                    "DATA BREACHES",
                    "[Reuters]",
                    "Todoist 6% & 1Password",
                    "6% of Todoist users exposed; 1Password vaults stayed safe.",
                ),
                (
                    BLUE,
                    "CRYPTO CRIME",
                    "[Japan Times]",
                    "NK Moves Binance Haul",
                    "NK launderers move Binance haul via obscure crypto tools.",
                ),
            ],
        },
        {
            "title": "SCIENCE AND SPACE",
            "accent": BLUE,
            "stories": [
                (
                    BLUE,
                    "ASTEROID HERA",
                    "[ESA]",
                    "Dimorphos Stadium Crater",
                    "Hera found DART crater; impact cut orbit by 33 minutes.",
                ),
                (
                    RED,
                    "EL NINO FLOODS",
                    "[Open Chronicle]",
                    "Peru & Ecuador Rivers Rise",
                    "El Nino rains overflowed rivers, raising flood concerns.",
                ),
            ],
        },
        {
            "title": "SPORT",
            "accent": RED,
            "stories": [
                (
                    RED,
                    "F1 QATAR",
                    "[Reuters]",
                    "Mercedes Qualifying Tense",
                    "Qatar F1 qualifying sparked Antonelli & Mercedes tension.",
                ),
                (
                    BLUE,
                    "FOOTBALL & RUGBY",
                    "[AP]",
                    "Brentford & NZ Rugby Win",
                    "NZ beat England, Man U lost; Rangers won late, Bayern drew.",
                ),
            ],
        },
        {
            "title": "CULTURE AND MARKETS",
            "accent": BLUE,
            "stories": [
                (
                    BLUE,
                    "RETAIL",
                    "[Open Chronicle]",
                    "Black Friday Budget Pinch",
                    "Shoppers weigh Black Friday deals amid budget pressure.",
                ),
                (
                    RED,
                    "CORP & AUTO",
                    "[Open Chronicle]",
                    "JT-Imperial & VW Tax Row",
                    "JT-Imperial bid talk; VW India tax row clouds auto investment.",
                ),
                (
                    BLUE,
                    "FILM & WWE",
                    "[Open Chronicle]",
                    "Bond Film & WWE AI Debate",
                    "New James Bond chapter; AI voice in WWE tribute debated.",
                ),
            ],
        },
    ],
]


def _flatten_v1_catalog() -> dict[int, dict[str, str]]:
    """Build 1-based lookup of all 42 v1 stories for strict fidelity verification."""
    out: dict[int, dict[str, str]] = {}
    idx = 1
    for h in HERO_STORIES:
        out[idx] = {
            "section": HERO_SECTION_TITLE,
            "kicker": h["kicker"],
            "source": h["source"].strip("[]"),
            "headline": h["headline"],
            "deck": h["deck"],
        }
        idx += 1
    for col in COLUMN_SECTIONS:
        for sec in col:
            for _acc, kicker, src, hl, deck in sec["stories"]:
                out[idx] = {
                    "section": sec["title"],
                    "kicker": kicker,
                    "source": src.strip("[]"),
                    "headline": hl,
                    "deck": deck,
                }
                idx += 1
    assert len(out) == 42, f"Expected 42 v1 stories, got {len(out)}"
    return out


V1_CATALOG = _flatten_v1_catalog()


# =============================================================================
# EDITORIAL PRESENTATION OF THE EXACT 42 v1 STORIES (13 CARDS + 29 ALSO)
# =============================================================================
REGION_PILLS: list[tuple[str, tuple[int, int, int]]] = [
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

PICTURE_CARDS: list[dict[str, object]] = [
    # ROW 1: 3 HERO CARDS (1..3)
    {
        "num": 1,
        "v1_id": 15,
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
        "v1_id": 1,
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
        "v1_id": 25,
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
    # ROW 2: 5 CARDS (4..8)
    {
        "num": 4,
        "v1_id": 19,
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
        "v1_id": 16,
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
        "v1_id": 2,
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
        "v1_id": 3,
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
        "v1_id": 5,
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
    # ROW 3: 5 CARDS (9..13)
    {
        "num": 9,
        "v1_id": 4,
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
        "v1_id": 20,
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
        "v1_id": 11,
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
        "v1_id": 36,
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
        "lat": None,  # Deep space inset
        "lon": None,
        "pin_label": "Dimorphos (space)",
    },
    {
        "num": 13,
        "v1_id": 27,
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

# Remaining 29 stories from v1 (14..42), preserving exact v1 facts and sources
ALSO_STORIES: list[tuple[int, int, str, str, str, tuple[int, int, int]]] = [
    # (num, v1_id, place_bold, summary, source, badge_col)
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

DAY_NUMBERS: list[tuple[str, tuple[int, int, int], str]] = [
    ("162", (124, 198, 250), "drones launched at Ukraine on Holodomor (AP)"),
    ("97 hurt", (246, 142, 132), "and 7 killed in Kunar school blast (AP)"),
    ("1,000", (246, 204, 104), "clowns & 100 balloons at 100th Macy's (AP)"),
    ("18–3", (126, 224, 168), "ITLOS vote backing Falklands oil (ITLOS)"),
    ("33 min", (202, 182, 252), "Dimorphos orbit cut found by Hera (ESA)"),
]


def _verify_story_mapping() -> None:
    """Assert 1-to-1 bijection and exact source fidelity with v1's 42 stories."""
    seen: set[int] = set()
    for c in PICTURE_CARDS:
        vid = int(c["v1_id"])
        assert vid not in seen, f"Duplicate v1_id {vid}"
        seen.add(vid)
        assert c["source"] == V1_CATALOG[vid]["source"], (
            f"Source mismatch on card {c['num']}: {c['source']} != {V1_CATALOG[vid]['source']}"
        )
    for num, vid, _pl, _sum, src, _col in ALSO_STORIES:
        assert vid not in seen, f"Duplicate v1_id {vid} in ALSO story {num}"
        seen.add(vid)
        assert src == V1_CATALOG[vid]["source"], (
            f"Source mismatch on ALSO {num}: {src} != {V1_CATALOG[vid]['source']}"
        )
    assert seen == set(range(1, 43)), f"Missing/extra v1 stories: { set(range(1, 43)) ^ seen }"
    pill_total = sum(int(lbl.rsplit(" ", 1)[1]) for lbl, _ in REGION_PILLS)
    assert pill_total == 42, f"Region pills sum to {pill_total}, expected 42"


# =============================================================================
# STDLIB 5x7 BITMAP FONT & PURE-PYTHON FALLBACK RASTERIZER
# =============================================================================
FONT_5X7: dict[str, tuple[str, str, str, str, str, str, str]] = {
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".###.", "#...#", "#....", ".###.", "....#", "#...#", ".###."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".###.", "#...#", "#....", "#...#", ".###."),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".####"),
    "f": ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".####", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#...#", "#...#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "####.", "#....", "#...."),
    "q": (".....", ".....", ".####", "#...#", ".####", "....#", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": ("..#..", "..#..", "####.", "..#..", "..#..", "..#..", "...##"),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#...#", "#.#.#", "##.##", "#...#"),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "#...#", ".###."),
    ".": (".....", ".....", ".....", ".....", ".....", "..#..", "..#.."),
    ",": (".....", ".....", ".....", ".....", "..#..", "..#..", ".#..."),
    ";": (".....", ".....", "..#..", ".....", "..#..", "..#..", ".#..."),
    ":": (".....", ".....", "..#..", ".....", ".....", "..#..", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "&": (".##..", "#..#.", ".##..", ".###.", "#.#.#", "#..#.", ".##.#"),
    "%": ("##..#", "##..#", "...#.", "..#..", ".#...", "#..##", "#..##"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "~": (".....", ".....", ".#...", "#.#.#", "...#.", ".....", "....."),
    "·": (".....", ".....", ".....", "..#..", ".....", ".....", "....."),
    "–": (".....", ".....", ".....", "####.", ".....", ".....", "....."),
    "—": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "→": (".....", "..#..", "...#.", "#####", "...#.", "..#..", "....."),
}


def _build_5x7_metrics() -> dict[str, tuple[int, tuple[tuple[int, int], ...]]]:
    out: dict[str, tuple[int, tuple[tuple[int, int], ...]]] = {}
    for ch, rows in FONT_5X7.items():
        if ch == " ":
            out[ch] = (2, ())
            continue
        pts: list[tuple[int, int]] = []
        min_c, max_c = 5, -1
        for r, row in enumerate(rows):
            for c, px in enumerate(row):
                if px == "#":
                    pts.append((c, r))
                    min_c = min(min_c, c)
                    max_c = max(max_c, c)
        if max_c < min_c:
            out[ch] = (2, ())
        else:
            out[ch] = (max_c - min_c + 1, tuple((c - min_c, r) for c, r in pts))
    return out


GLYPH_5X7 = _build_5x7_metrics()


def _lerp_col(
    c0: tuple[int, int, int], c1: tuple[int, int, int], t: float
) -> tuple[int, int, int]:
    t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
    return (
        int(c0[0] + (c1[0] - c0[0]) * t + 0.5),
        int(c0[1] + (c1[1] - c0[1]) * t + 0.5),
        int(c0[2] + (c1[2] - c0[2]) * t + 0.5),
    )


class Viewport:
    """Abstract clipped vector canvas for scenes and world map (works on PIL and stdlib)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h

    def vgrad(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        c_top: tuple[int, int, int],
        c_bot: tuple[int, int, int],
    ) -> None:
        steps = max(1, int(h))
        for i in range(steps):
            col = _lerp_col(c_top, c_bot, i / max(1, steps - 1))
            self.rect(x, y + i, w, 1.4, col)

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: tuple[int, ...] | None,
        outline: tuple[int, ...] | None = None,
        width: float = 1.0,
    ) -> None:
        raise NotImplementedError

    def rrect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        r: float,
        fill: tuple[int, ...] | None = None,
        outline: tuple[int, ...] | None = None,
        width: float = 1.0,
    ) -> None:
        raise NotImplementedError

    def poly(
        self,
        pts: list[tuple[float, float]],
        fill: tuple[int, ...] | None = None,
        outline: tuple[int, ...] | None = None,
        width: float = 1.0,
    ) -> None:
        raise NotImplementedError

    def circle(
        self,
        cx: float,
        cy: float,
        r: float,
        fill: tuple[int, ...] | None = None,
        outline: tuple[int, ...] | None = None,
        width: float = 1.0,
    ) -> None:
        self.ellipse(cx - r, cy - r, 2 * r, 2 * r, fill=fill, outline=outline, width=width)

    def ellipse(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: tuple[int, ...] | None = None,
        outline: tuple[int, ...] | None = None,
        width: float = 1.0,
    ) -> None:
        raise NotImplementedError

    def line(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        color: tuple[int, ...],
        width: float = 1.0,
    ) -> None:
        raise NotImplementedError


class PILViewport(Viewport):
    """3x supersampled RGBA viewport using PIL ImageDraw."""

    def __init__(self, w: int, h: int, bg: tuple[int, int, int, int] = (0, 0, 0, 0)) -> None:
        super().__init__(w, h)
        self.im = Image.new("RGBA", (int(w * SS), int(h * SS)), bg)

    @staticmethod
    def _rgba(col: tuple[int, ...] | None) -> tuple[int, int, int, int] | None:
        if col is None:
            return None
        return (col[0], col[1], col[2], col[3] if len(col) > 3 else 255)

    def _draw(self) -> ImageDraw.ImageDraw:
        return ImageDraw.Draw(self.im, "RGBA")

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: tuple[int, ...] | None,
        outline: tuple[int, ...] | None = None,
        width: float = 1.0,
    ) -> None:
        if w <= 0 or h <= 0:
            return
        box = [
            int(round(x * SS)),
            int(round(y * SS)),
            int(round((x + w) * SS)) - 1,
            int(round((y + h) * SS)) - 1,
        ]
        if box[2] < box[0] or box[3] < box[1]:
            return
        self._draw().rectangle(
            box,
            fill=self._rgba(fill),
            outline=self._rgba(outline),
            width=max(1, int(round(width * SS))),
        )

    def rrect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        r: float,
        fill: tuple[int, ...] | None = None,
        outline: tuple[int, ...] | None = None,
        width: float = 1.0,
    ) -> None:
        if w <= 0 or h <= 0:
            return
        box = [
            int(round(x * SS)),
            int(round(y * SS)),
            int(round((x + w) * SS)) - 1,
            int(round((y + h) * SS)) - 1,
        ]
        if box[2] < box[0] or box[3] < box[1]:
            return
        self._draw().rounded_rectangle(
            box,
            radius=max(1, int(round(r * SS))),
            fill=self._rgba(fill),
            outline=self._rgba(outline),
            width=max(1, int(round(width * SS))),
        )

    def poly(
        self,
        pts: list[tuple[float, float]],
        fill: tuple[int, ...] | None = None,
        outline: tuple[int, ...] | None = None,
        width: float = 1.0,
    ) -> None:
        if len(pts) < 3:
            return
        spts = [(p[0] * SS, p[1] * SS) for p in pts]
        d = self._draw()
        if fill is not None:
            d.polygon(spts, fill=self._rgba(fill))
        if outline is not None:
            d.line(spts + [spts[0]], fill=self._rgba(outline), width=max(1, int(round(width * SS))))

    def ellipse(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: tuple[int, ...] | None = None,
        outline: tuple[int, ...] | None = None,
        width: float = 1.0,
    ) -> None:
        if w <= 0 or h <= 0:
            return
        box = [x * SS, y * SS, (x + w) * SS, (y + h) * SS]
        self._draw().ellipse(
            box,
            fill=self._rgba(fill),
            outline=self._rgba(outline),
            width=max(1, int(round(width * SS))),
        )

    def line(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        color: tuple[int, ...],
        width: float = 1.0,
    ) -> None:
        self._draw().line(
            [(x0 * SS, y0 * SS), (x1 * SS, y1 * SS)],
            fill=self._rgba(color),
            width=max(1, int(round(width * SS))),
        )


class StdlibViewport(Viewport):
    """Clipped pure-Python RGB rasterizer with alpha blending (stdlib fallback)."""

    def __init__(
        self,
        buf: bytearray,
        stride_w: int,
        stride_h: int,
        ox: int,
        oy: int,
        w: int,
        h: int,
    ) -> None:
        super().__init__(w, h)
        self.buf = buf
        self.sw = stride_w
        self.sh = stride_h
        self.ox = ox
        self.oy = oy
        self.cx0 = max(0, ox)
        self.cy0 = max(0, oy)
        self.cx1 = min(stride_w, ox + w)
        self.cy1 = min(stride_h, oy + h)

    def _blend_px(self, px: int, py: int, col: tuple[int, ...]) -> None:
        if not (self.cx0 <= px < self.cx1 and self.cy0 <= py < self.cy1):
            return
        off = (py * self.sw + px) * 3
        a = col[3] if len(col) > 3 else 255
        if a >= 255:
            self.buf[off] = col[0]
            self.buf[off + 1] = col[1]
            self.buf[off + 2] = col[2]
        elif a > 0:
            ia = 255 - a
            self.buf[off] = (col[0] * a + self.buf[off] * ia) // 255
            self.buf[off + 1] = (col[1] * a + self.buf[off + 1] * ia) // 255
            self.buf[off + 2] = (col[2] * a + self.buf[off + 2] * ia) // 255

    def _span(self, y: int, x0: int, x1: int, col: tuple[int, ...]) -> None:
        if y < self.cy0 or y >= self.cy1:
            return
        xa = max(self.cx0, x0)
        xb = min(self.cx1, x1)
        if xb <= xa:
            return
        a = col[3] if len(col) > 3 else 255
        if a >= 255:
            off0 = (y * self.sw + xa) * 3
            cnt = xb - xa
            self.buf[off0 : off0 + cnt * 3] = bytes((col[0], col[1], col[2])) * cnt
        elif a > 0:
            for px in range(xa, xb):
                self._blend_px(px, y, col)

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: tuple[int, ...] | None,
        outline: tuple[int, ...] | None = None,
        width: float = 1.0,
    ) -> None:
        x0 = self.ox + int(round(x))
        y0 = self.oy + int(round(y))
        x1 = self.ox + int(round(x + w))
        y1 = self.oy + int(round(y + h))
        if fill is not None:
            for py in range(y0, y1):
                self._span(py, x0, x1, fill)
        if outline is not None:
            t = max(1, int(round(width)))
            for i in range(t):
                self._span(y0 + i, x0, x1, outline)
                self._span(y1 - 1 - i, x0, x1, outline)
            for py in range(y0, y1):
                for i in range(t):
                    self._blend_px(x0 + i, py, outline)
                    self._blend_px(x1 - 1 - i, py, outline)

    def rrect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        r: float,
        fill: tuple[int, ...] | None = None,
        outline: tuple[int, ...] | None = None,
        width: float = 1.0,
    ) -> None:
        self.rect(x, y, w, h, fill=fill, outline=outline, width=width)

    def poly(
        self,
        pts: list[tuple[float, float]],
        fill: tuple[int, ...] | None = None,
        outline: tuple[int, ...] | None = None,
        width: float = 1.0,
    ) -> None:
        if len(pts) < 3:
            return
        ipts = [(self.ox + int(round(p[0])), self.oy + int(round(p[1]))) for p in pts]
        if fill is not None:
            min_y = max(self.cy0, min(p[1] for p in ipts))
            max_y = min(self.cy1 - 1, max(p[1] for p in ipts))
            n = len(ipts)
            for py in range(min_y, max_y + 1):
                sy2 = 2 * py + 1
                xs: list[int] = []
                for i in range(n):
                    x0, y0 = ipts[i]
                    x1, y1 = ipts[(i + 1) % n]
                    y0_2, y1_2 = 2 * y0, 2 * y1
                    if (y0_2 < sy2 <= y1_2) or (y1_2 < sy2 <= y0_2):
                        xs.append(x0 + (sy2 - y0_2) * (x1 - x0) // (y1_2 - y0_2))
                xs.sort()
                for j in range(0, len(xs) - 1, 2):
                    self._span(py, xs[j], xs[j + 1] + 1, fill)
        if outline is not None:
            for i in range(len(pts)):
                p0 = pts[i]
                p1 = pts[(i + 1) % len(pts)]
                self.line(p0[0], p0[1], p1[0], p1[1], outline, width)

    def ellipse(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: tuple[int, ...] | None = None,
        outline: tuple[int, ...] | None = None,
        width: float = 1.0,
    ) -> None:
        rx, ry = w / 2.0, h / 2.0
        if rx <= 0 or ry <= 0:
            return
        cx, cy = self.ox + x + rx, self.oy + y + ry
        y0 = max(self.cy0, int(cy - ry))
        y1 = min(self.cy1 - 1, int(cy + ry))
        for py in range(y0, y1 + 1):
            dy = (py + 0.5 - cy) / ry
            if abs(dy) <= 1.0:
                dx = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
                xa, xb = int(cx - dx), int(cx + dx + 0.99)
                if fill is not None:
                    self._span(py, xa, xb, fill)
                if outline is not None:
                    self._blend_px(xa, py, outline)
                    self._blend_px(max(xa, xb - 1), py, outline)

    def line(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        color: tuple[int, ...],
        width: float = 1.0,
    ) -> None:
        ix0, iy0 = self.ox + int(round(x0)), self.oy + int(round(y0))
        ix1, iy1 = self.ox + int(round(x1)), self.oy + int(round(y1))
        dx = abs(ix1 - ix0)
        sx = 1 if ix0 < ix1 else -1
        dy = -abs(iy1 - iy0)
        sy = 1 if iy0 < iy1 else -1
        err = dx + dy
        t = max(1, int(round(width)))
        half = t // 2
        cx, cy = ix0, iy0
        while True:
            if t == 1:
                self._blend_px(cx, cy, color)
            else:
                for oy_i in range(-half, -half + t):
                    self._span(cy + oy_i, cx - half, cx - half + t, color)
            if cx == ix1 and cy == iy1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx += sx
            if e2 <= dx:
                err += dx
                cy += sy


class PageEngine:
    """Unified newspaper layout engine supporting 3x MSAA + FreeType PIL and pure-stdlib fallback."""

    def __init__(self, repo_dir: Path) -> None:
        self.repo_dir = repo_dir
        self.use_pil = HAS_PIL
        self.truncations: list[str] = []
        self._font_cache: dict[tuple[str, float], object] = {}
        self._text_ops: list[tuple[str, float, float, str, float, tuple[int, int, int], str]] = []

        if self.use_pil:
            self.root_vp: Viewport = PILViewport(WIDTH, HEIGHT, (*PAPER, 255))
        else:
            self._stdlib_buf = bytearray(bytes(PAPER) * (WIDTH * HEIGHT))
            self.root_vp = StdlibViewport(self._stdlib_buf, WIDTH, HEIGHT, 0, 0, WIDTH, HEIGHT)

    def _get_pil_font(self, style: str, size: float):
        key = (style, float(size))
        if key not in self._font_cache:
            fname = {
                "regular": "LiberationSerif-Regular.ttf",
                "bold": "LiberationSerif-Bold.ttf",
                "italic": "LiberationSerif-Italic.ttf",
            }[style]
            fpath = self.repo_dir / fname
            self._font_cache[key] = ImageFont.truetype(str(fpath), size)
        return self._font_cache[key]

    @staticmethod
    def _stdlib_scale(size: float) -> int:
        if size >= 44:
            return 5
        if size >= 18:
            return 2
        return 1

    def measure_text(self, text: str, style: str, size: float) -> float:
        if not text:
            return 0.0
        if self.use_pil:
            f = self._get_pil_font(style, size)
            return float(f.getlength(text))
        sc = self._stdlib_scale(size)
        units = 0
        for i, ch in enumerate(text):
            gw, _ = GLYPH_5X7.get(ch, GLYPH_5X7["?"])
            units += gw + (1 if i + 1 < len(text) else 0)
        return float(units * sc)

    def queue_text(
        self,
        text: str,
        x: float,
        y: float,
        style: str,
        size: float,
        color: tuple[int, int, int],
        anchor: str = "lt",
    ) -> None:
        """Queue crisp 1x native FreeType text (drawn after 3x MSAA vector downsample)."""
        self._text_ops.append((text, x, y, style, size, color, anchor))

    def wrap_lines(
        self,
        text: str,
        max_w: float,
        style: str,
        size: float,
        max_lines: int,
        label: str,
    ) -> list[str]:
        words = text.split()
        if not words:
            return []
        lines: list[str] = []
        idx = 0
        while idx < len(words):
            if len(lines) == max_lines - 1:
                rem = " ".join(words[idx:])
                if self.measure_text(rem, style, size) <= max_w:
                    lines.append(rem)
                else:
                    if self.use_pil:
                        self.truncations.append(f"{label}: {rem!r} > {max_w:.1f}px")
                    cur = rem
                    while cur and self.measure_text(cur.rstrip() + "...", style, size) > max_w:
                        cur = cur[:-1]
                    lines.append((cur.rstrip() + "...") if cur else "...")
                break
            cur = words[idx]
            idx += 1
            while idx < len(words):
                cand = cur + " " + words[idx]
                if self.measure_text(cand, style, size) <= max_w:
                    cur = cand
                    idx += 1
                else:
                    break
            lines.append(cur)
        return lines

    def draw_wrapped(
        self,
        text: str,
        x: float,
        y: float,
        max_w: float,
        style: str,
        size: float,
        line_h: float,
        max_lines: int,
        color: tuple[int, int, int],
        label: str,
        align: str = "left",
    ) -> float:
        lines = self.wrap_lines(text, max_w, style, size, max_lines, label)
        cy = y
        for ln in lines:
            if align == "center":
                self.queue_text(ln, x + max_w / 2.0, cy, style, size, color, "mt")
            elif align == "right":
                self.queue_text(ln, x + max_w, cy, style, size, color, "rt")
            else:
                self.queue_text(ln, x, cy, style, size, color, "lt")
            cy += line_h
        return cy

    def mount_subviewport(
        self, x: int, y: int, w: int, h: int, top_radius: int = 0
    ) -> tuple[Viewport, callable]:
        """Create a clipped local viewport (0..w, 0..h) and a commit callback."""
        if self.use_pil:
            sub = PILViewport(w, h, (240, 236, 228, 255))
            parent_im = self.root_vp.im  # type: ignore[attr-defined]

            def commit() -> None:
                if top_radius > 0:
                    mask = Image.new("L", (w * SS, h * SS), 0)
                    md = ImageDraw.Draw(mask)
                    md.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=top_radius * SS, fill=255)
                    md.rectangle([0, top_radius * SS, w * SS - 1, h * SS - 1], fill=255)
                    parent_im.paste(sub.im, (x * SS, y * SS), mask)
                else:
                    parent_im.alpha_composite(sub.im, (x * SS, y * SS))

            return sub, commit
        else:
            sub = StdlibViewport(self._stdlib_buf, WIDTH, HEIGHT, x, y, w, h)
            return sub, (lambda: None)

    def _render_stdlib_text(self) -> None:
        vp = StdlibViewport(self._stdlib_buf, WIDTH, HEIGHT, 0, 0, WIDTH, HEIGHT)
        for text, x, y, style, size, color, anchor in self._text_ops:
            sc = self._stdlib_scale(size)
            tw = self.measure_text(text, style, size)
            th = 7 * sc
            if anchor.startswith("m"):
                tx = int(round(x - tw / 2.0))
            elif anchor.startswith("r"):
                tx = int(round(x - tw))
            else:
                tx = int(round(x))
            if anchor.endswith("m"):
                ty = int(round(y - th / 2.0))
            elif anchor.endswith("b"):
                ty = int(round(y - th))
            else:
                ty = int(round(y))
            cx = tx
            for ch in text:
                gw, pts = GLYPH_5X7.get(ch, GLYPH_5X7["?"])
                for gx, gy in pts:
                    if sc == 1:
                        vp._blend_px(cx + gx, ty + gy, color)
                    else:
                        vp.rect(cx + gx * sc, ty + gy * sc, sc, sc, color)
                cx += (gw + 1) * sc

    def to_png_bytes(self) -> bytes:
        if self.use_pil:
            pil_vp: PILViewport = self.root_vp  # type: ignore[assignment]
            img = pil_vp.im.resize((WIDTH, HEIGHT), Image.Resampling.BOX).convert("RGB")
            dt = ImageDraw.Draw(img)
            for text, x, y, style, size, color, anchor in self._text_ops:
                f = self._get_pil_font(style, size)
                dt.text((x, y), text, fill=color, font=f, anchor=anchor)
            buf = io.BytesIO()
            img.save(buf, format="PNG", compress_level=9, optimize=True)
            return buf.getvalue()

        # Pure-stdlib PNG encoder
        self._render_stdlib_text()
        stride = WIDTH * 3
        raw = bytearray((stride + 1) * HEIGHT)
        dst = 0
        src = 0
        for _ in range(HEIGHT):
            raw[dst] = 0
            dst += 1
            raw[dst : dst + stride] = self._stdlib_buf[src : src + stride]
            dst += stride
            src += stride

        def chunk(ctype: bytes, data: bytes) -> bytes:
            crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
            return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)

        ihdr = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
        idat = zlib.compress(bytes(raw), 9)
        return (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", idat)
            + chunk(b"IEND", b"")
        )


# =============================================================================
# 13 EDITORIAL VECTOR SCENE ILLUSTRATIONS (LOCAL 0..w, 0..h VIEWPORTS)
# =============================================================================
def _draw_jet(vp: Viewport, cx: float, cy: float, sc: float, col: tuple[int, ...]) -> None:
    vp.poly(
        [
            (cx + 12 * sc, cy - 2 * sc),
            (cx + 2 * sc, cy - 2 * sc),
            (cx - 5 * sc, cy - 8 * sc),
            (cx - 8 * sc, cy - 7 * sc),
            (cx - 4 * sc, cy - 1 * sc),
            (cx - 11 * sc, cy - 3 * sc),
            (cx - 12 * sc, cy + 1 * sc),
            (cx - 3 * sc, cy + 2 * sc),
            (cx - 6 * sc, cy + 7 * sc),
            (cx - 3 * sc, cy + 7 * sc),
            (cx + 3 * sc, cy + 1 * sc),
        ],
        fill=col,
    )


def draw_scene(kind: str, vp: Viewport, w: int, h: int) -> None:
    """Render one of the 13 rich atmospheric editorial scenes."""
    if kind == "taipei":
        # Morning sky + clouds + Yangmingshan ridges + skyline + Taipei 101 + PLA jets + ballot box
        vp.vgrad(0, 0, w, h, (148, 192, 226), (232, 238, 240))
        vp.ellipse(w * 0.56, h * 0.14, 58, 14, fill=(255, 255, 255, 130))
        vp.ellipse(w * 0.64, h * 0.10, 42, 14, fill=(255, 255, 255, 150))
        # Distant mountains
        vp.poly([(0, h), (0, h * 0.66), (w * 0.25, h * 0.52), (w * 0.55, h * 0.63), (w * 0.82, h * 0.49), (w, h * 0.58), (w, h)], fill=(122, 156, 154))
        vp.poly([(0, h), (0, h * 0.75), (w * 0.34, h * 0.62), (w * 0.68, h * 0.72), (w, h * 0.64), (w, h)], fill=(86, 124, 118))
        # Mid-rise Taipei skyline
        bldgs = [(18, 0.68, 20), (42, 0.62, 18), (66, 0.70, 22), (152, 0.64, 24), (180, 0.67, 18), (204, 0.61, 24)]
        for bx, byf, bw in bldgs:
            by = h * byf
            vp.rect(bx, by, bw, h - by, fill=(92, 110, 128))
            vp.rect(bx + bw * 0.62, by, bw * 0.38, h - by, fill=(66, 82, 98))
            for wy in range(int(by) + 4, h - 4, 5):
                vp.rect(bx + 3, wy, bw * 0.45, 2, fill=(214, 230, 240, 160))
        # Taipei 101 tiered bamboo tower centered in clear sky gap (x ~ 118)
        tx = w * 0.49
        # Base podium
        vp.poly([(tx - 17, h), (tx + 17, h), (tx + 13, h * 0.75), (tx - 13, h * 0.75)], fill=(68, 128, 138))
        vp.poly([(tx, h), (tx + 17, h), (tx + 13, h * 0.75), (tx, h * 0.75)], fill=(42, 92, 104))
        # 7 flared bamboo tiers
        for tier in range(7):
            y_bot = h * 0.75 - tier * (h * 0.081)
            y_top = y_bot - h * 0.079
            hw_b = 10.2 - tier * 0.42
            hw_t = 12.6 - tier * 0.42
            vp.poly([(tx - hw_b, y_bot), (tx, y_bot), (tx, y_top), (tx - hw_t, y_top)], fill=(86, 164, 174))
            vp.poly([(tx, y_bot), (tx + hw_b, y_bot), (tx + hw_t, y_top), (tx, y_top)], fill=(44, 102, 116))
            vp.line(tx - hw_t, y_top, tx + hw_t, y_top, (206, 234, 232), 1.0)
            vp.circle(tx, y_bot - 2.2, 1.7, fill=(234, 202, 112))
        # Spire
        sp_y = h * 0.75 - 7 * (h * 0.081)
        vp.rect(tx - 4.0, sp_y - 6, 8, 6, fill=(64, 126, 138))
        vp.line(tx, sp_y - 6, tx, 3, (52, 88, 102), 1.9)
        vp.circle(tx, 3.5, 1.5, fill=(246, 212, 118))
        # Two warplanes banking with contrails in sky (left & right of spire)
        vp.line(12, 34, 62, 24, (255, 255, 255, 165), 1.4)
        vp.line(154, 38, 198, 27, (255, 255, 255, 155), 1.3)
        _draw_jet(vp, 66, 23, 0.72, (64, 76, 92))
        _draw_jet(vp, 202, 26, 0.68, (72, 84, 100))
        # Foreground Taiwan ballot box + voter silhouettes
        vp.rect(12, h - 24, 34, 24, fill=(242, 244, 248), outline=(42, 56, 84), width=1.2)
        vp.rect(12, h - 24, 34, 6, fill=(28, 76, 162))
        vp.rect(12, h - 10, 34, 4, fill=(186, 38, 42))
        vp.line(21, h - 24, 37, h - 24, (18, 24, 36), 2.0)
        # Tilted white ballot paper entering slot
        vp.poly([(24, h - 34), (35, h - 31), (33, h - 23), (22, h - 25)], fill=(255, 255, 255), outline=(120, 130, 145), width=0.8)
        vp.line(26, h - 30, 31, h - 28, (186, 38, 42), 1.2)
        # Voter silhouettes on right of box
        for vx, vh in ((56, 17), (68, 15), (79, 16)):
            vp.circle(vx, h - vh - 3, 3.0, fill=(32, 42, 56))
            vp.poly([(vx - 4, h), (vx + 4, h), (vx + 3, h - vh), (vx - 3, h - vh)], fill=(38, 52, 70))

    elif kind == "oman_ship":
        # Dusk Gulf of Oman + Hormuz cliffs + halted cargo vessel + US Navy destroyer + searchlight + heli
        vp.vgrad(0, 0, w, h * 0.56, (34, 54, 88), (232, 154, 84))
        vp.circle(w * 0.44, h * 0.48, 14, fill=(252, 212, 132, 180))
        # Distant Hormuz coast ridge
        vp.poly([(0, h * 0.55), (w * 0.18, h * 0.44), (w * 0.42, h * 0.51), (w * 0.68, h * 0.46), (w, h * 0.53), (w, h * 0.57), (0, h * 0.57)], fill=(78, 68, 76))
        # Sea
        vp.vgrad(0, h * 0.55, w, h * 0.45, (24, 68, 98), (12, 38, 62))
        for wy in (0.62, 0.72, 0.84, 0.93):
            vp.line(8, h * wy, w - 8, h * wy, (64, 118, 148, 95), 1.0)
        # Sun glint on water
        for i in range(4):
            vp.rect(w * 0.39 + i * 2, h * (0.58 + i * 0.06), 22 - i * 4, 2, fill=(248, 196, 116, 150))
        # Halted Palau-flagged cargo ship (left-center)
        sx = 22
        sy = h * 0.62
        # Smoke drift
        vp.circle(sx + 20, sy - 19, 6, fill=(90, 92, 98, 110))
        vp.circle(sx + 14, sy - 25, 8, fill=(110, 110, 116, 85))
        # Superstructure + containers
        vp.rect(sx + 8, sy - 13, 16, 10, fill=(232, 234, 238))
        vp.rect(sx + 10, sy - 11, 12, 3, fill=(44, 62, 82))
        vp.rect(sx + 28, sy - 8, 16, 6, fill=(176, 68, 48))
        vp.rect(sx + 46, sy - 9, 16, 7, fill=(48, 108, 138))
        vp.rect(sx + 64, sy - 7, 14, 5, fill=(192, 142, 48))
        # Hull
        vp.poly([(sx, sy - 3), (sx + 92, sy - 3), (sx + 84, sy + 7), (sx + 5, sy + 7)], fill=(42, 48, 58))
        vp.poly([(sx + 4, sy + 5), (sx + 86, sy + 5), (sx + 83, sy + 9), (sx + 6, sy + 9)], fill=(148, 46, 42))
        # Searchlight cone from US Navy ship (right) onto cargo ship
        vp.poly([(w - 68, h * 0.56), (sx + 20, sy - 14), (sx + 48, sy + 6)], fill=(255, 246, 188, 72))
        # US Navy destroyer on right
        nx = w - 92
        ny = h * 0.66
        vp.poly([(nx, ny + 4), (nx + 28, ny - 4), (nx + 82, ny - 2), (nx + 76, ny + 9), (nx + 8, ny + 9)], fill=(118, 130, 142))
        vp.poly([(nx + 28, ny - 4), (nx + 82, ny - 2), (nx + 76, ny + 9), (nx + 34, ny + 9)], fill=(86, 98, 112))
        vp.poly([(nx + 28, ny - 4), (nx + 38, ny - 14), (nx + 58, ny - 14), (nx + 64, ny - 3)], fill=(104, 116, 130))
        vp.line(nx + 46, ny - 14, nx + 48, ny - 24, (74, 86, 98), 1.6)
        vp.line(nx + 14, ny - 2, nx + 24, ny - 6, (68, 78, 90), 1.5)  # deck gun
        vp.line(nx - 6, ny + 9, nx + 78, ny + 9, (236, 246, 252, 200), 1.6)  # white wake
        # Helicopter overhead
        hx, hy = w * 0.58, h * 0.25
        vp.poly([(hx - 8, hy), (hx + 5, hy - 2), (hx + 14, hy - 1), (hx + 5, hy + 3), (hx - 6, hy + 3)], fill=(36, 44, 56))
        vp.line(hx - 14, hy - 4, hx + 12, hy - 4, (220, 230, 240, 180), 1.2)

    elif kind == "ukraine_drones":
        # Night indigo sky + searchlight cones + Shahed drones + tracer burst + Dnipro blocks & Holodomor candle
        vp.vgrad(0, 0, w, h, (14, 20, 42), (46, 44, 68))
        # Orange glow on right horizon
        vp.ellipse(w * 0.60, h * 0.42, 84, 46, fill=(218, 88, 38, 85))
        # Searchlight cones sweeping sky
        vp.poly([(36, h * 0.78), (88, 0), (118, 0)], fill=(224, 238, 255, 48))
        vp.poly([(132, h * 0.80), (48, 0), (76, 0)], fill=(255, 244, 196, 46))
        vp.poly([(204, h * 0.78), (150, 0), (178, 0)], fill=(224, 238, 255, 42))
        # Anti-air tracer lines & intercept flash
        vp.line(54, h * 0.72, 102, h * 0.28, (255, 196, 92, 190), 1.2)
        vp.circle(102, h * 0.28, 6, fill=(255, 164, 52, 150))
        vp.circle(102, h * 0.28, 3, fill=(255, 244, 196))
        # 3 incoming delta-wing drone silhouettes caught in searchlight beams
        for dx, dy, ds in ((78, 26, 1.05), (142, 20, 0.95), (164, 34, 0.90)):
            vp.poly([(dx + 11 * ds, dy + 2 * ds), (dx - 8 * ds, dy - 6 * ds), (dx - 5 * ds, dy + 1 * ds), (dx - 8 * ds, dy + 7 * ds)], fill=(20, 24, 34), outline=(218, 228, 246, 165), width=0.8)
        # Smoke plume from hit building on right
        for cx, cy, cr in ((182, h * 0.52, 11), (190, h * 0.40, 13), (200, h * 0.28, 15)):
            vp.circle(cx, cy, cr, fill=(42, 40, 48, 175))
        # Dnipro apartment skyline + bridge
        vp.line(0, h * 0.82, w, h * 0.82, (62, 74, 96), 2.0)
        blocks = [(8, 0.62, 26), (38, 0.55, 28), (72, 0.66, 24), (104, 0.58, 30), (140, 0.64, 26), (172, 0.56, 28), (206, 0.63, 28)]
        for bx, byf, bw in blocks:
            by = h * byf
            vp.rect(bx, by, bw, h - by, fill=(22, 28, 44))
            for wy in range(int(by) + 5, h - 5, 6):
                for wx in range(int(bx) + 4, int(bx + bw) - 4, 6):
                    if (wx + wy) % 3 == 0:
                        vp.rect(wx, wy, 3, 3, fill=(246, 206, 108))
        # Blaze on struck right block
        vp.poly([(176, h * 0.64), (184, h * 0.50), (192, h * 0.60), (197, h * 0.53), (200, h * 0.66)], fill=(246, 112, 36))
        vp.poly([(180, h * 0.64), (186, h * 0.55), (194, h * 0.65)], fill=(255, 218, 98))

    elif kind == "kunar_blast":
        # Hindu Kush mountains + tan school compound + blast smoke plume + emergency ambulance
        vp.vgrad(0, 0, w, h, (168, 194, 214), (236, 220, 194))
        vp.poly([(0, h), (0, h * 0.52), (w * 0.28, h * 0.28), (w * 0.56, h * 0.46), (w * 0.84, h * 0.24), (w, h * 0.42), (w, h)], fill=(138, 118, 102))
        vp.poly([(0, h), (w * 0.16, h * 0.48), (w * 0.46, h * 0.62), (w * 0.72, h * 0.42), (w, h * 0.58), (w, h)], fill=(166, 134, 98))
        vp.rect(0, h * 0.72, w, h * 0.28, fill=(198, 172, 134))
        # Rising blast smoke plume behind compound
        for sx, sy, sr, col in (
            (w * 0.60, h * 0.54, 11, (228, 132, 54, 190)),
            (w * 0.58, h * 0.42, 13, (92, 86, 82, 195)),
            (w * 0.64, h * 0.30, 15, (108, 102, 98, 175)),
            (w * 0.54, h * 0.24, 12, (126, 120, 114, 155)),
        ):
            vp.circle(sx, sy, sr, fill=col)
        # School compound + courtyard wall
        vp.rect(24, h * 0.52, 78, 22, fill=(222, 198, 162), outline=(136, 110, 78), width=1.0)
        vp.rect(82, h * 0.52, 20, 22, fill=(182, 154, 118))  # shadowed wing
        vp.rect(22, h * 0.50, 82, 3, fill=(124, 94, 64))
        for wx in range(32, 76, 12):
            vp.rect(wx, h * 0.57, 6, 8, fill=(68, 78, 88))
        # Compound front wall
        vp.rect(14, h * 0.70, 98, 10, fill=(208, 182, 144), outline=(138, 112, 80), width=1.0)
        vp.rect(54, h * 0.68, 12, 12, fill=(92, 68, 48))
        # White emergency ambulance rushing on road
        vp.poly([(0, h), (w * 0.42, h * 0.80), (w, h * 0.82), (w, h)], fill=(154, 136, 114))
        ax, ay = w * 0.66, h * 0.73
        vp.rrect(ax, ay, 36, 15, 2, fill=(250, 250, 252), outline=(80, 86, 96), width=1.0)
        vp.rect(ax, ay + 7, 36, 3, fill=(204, 38, 38))
        vp.rect(ax + 4, ay + 3, 9, 5, fill=(76, 128, 168))
        vp.line(ax + 24, ay + 3, ax + 24, ay + 9, (204, 38, 38), 1.8)
        vp.line(ax + 21, ay + 6, ax + 27, ay + 6, (204, 38, 38), 1.8)
        vp.circle(ax + 8, ay + 15, 3.2, fill=(32, 34, 38))
        vp.circle(ax + 28, ay + 15, 3.2, fill=(32, 34, 38))
        vp.circle(ax + 12, ay - 2, 2.2, fill=(238, 48, 48))

    elif kind == "melbourne_vote":
        # Parliament House Victoria dome, colonnade & column shading + Coalition banner + premier at podium
        vp.vgrad(0, 0, w, h, (52, 104, 166), (194, 220, 242))
        cx_m = w * 0.50
        # Classical cupola / dome drum & ribbed dome rising behind central pediment (in open center sky gap)
        vp.ellipse(cx_m - 15, h * 0.09, 30, 17, fill=(134, 156, 164), outline=(84, 102, 112), width=0.9)
        vp.ellipse(cx_m - 12, h * 0.10, 15, 13, fill=(168, 188, 194))  # sunlit dome highlight
        vp.line(cx_m - 6, h * 0.11, cx_m - 7, h * 0.22, (96, 114, 124), 0.8)
        vp.line(cx_m, h * 0.09, cx_m, h * 0.22, (96, 114, 124), 0.8)
        vp.line(cx_m + 6, h * 0.11, cx_m + 7, h * 0.22, (86, 104, 114), 0.8)
        # Dome lantern + flagpole
        vp.rect(cx_m - 3, h * 0.05, 6, 4, fill=(238, 228, 204), outline=(142, 126, 100), width=0.7)
        vp.line(cx_m, h * 0.05, cx_m, 1.5, (72, 82, 96), 1.1)
        vp.rect(cx_m, 2, 10, 5.5, fill=(24, 62, 148))
        # Stone drum below dome
        vp.rect(cx_m - 17, h * 0.21, 34, h * 0.16, fill=(228, 214, 188), outline=(148, 132, 106), width=0.8)
        vp.rect(cx_m + 2, h * 0.21, 15, h * 0.16, fill=(192, 176, 148))
        # Classical Parliament facade + roof balustrade + entablature shadow
        px, pw = 20, w - 40
        vp.rect(px + 2, h * 0.34, pw - 4, 3, fill=(238, 228, 206), outline=(156, 140, 114), width=0.7)
        vp.rect(px, h * 0.37, pw, h * 0.41, fill=(228, 214, 188), outline=(146, 130, 104), width=1.0)
        vp.rect(px + 2, h * 0.39, pw - 4, 2.5, fill=(154, 136, 110))  # entablature cornice shadow
        vp.rect(px + 9, h * 0.42, pw - 18, h * 0.34, fill=(104, 92, 76))  # deep recessed colonnade shadow
        # Arched dark window bays inside recessed colonnade
        for i in range(7):
            wx = px + 16 + i * ((pw - 32) / 7.0)
            vp.rect(wx - 2.5, h * 0.46, 5, h * 0.26, fill=(68, 60, 50))
        # 8 sandstone columns with sunlit left shaft, 3D shaded right shaft, capital & base
        for i in range(8):
            col_x = px + 13 + i * ((pw - 26) / 7.0)
            vp.rect(col_x - 2.7, h * 0.42, 3.1, h * 0.34, fill=(246, 236, 214))  # sunlit face
            vp.rect(col_x + 0.4, h * 0.42, 2.3, h * 0.34, fill=(182, 166, 138))  # shaded face
            vp.rect(col_x - 3.4, h * 0.41, 6.8, 2.2, fill=(238, 226, 202))  # capital
            vp.rect(col_x - 3.3, h * 0.74, 6.6, 2.2, fill=(214, 200, 174))  # base plinth
        # Central triangular pediment with recessed shadowed tympanum
        vp.poly([(w * 0.29, h * 0.38), (cx_m, h * 0.22), (w * 0.71, h * 0.38)], fill=(240, 228, 204), outline=(146, 130, 104), width=1.0)
        vp.poly([(w * 0.33, h * 0.365), (cx_m, h * 0.25), (w * 0.67, h * 0.365)], fill=(192, 176, 148))
        # Grand tiered sandstone steps with riser shadow lines
        vp.rect(12, h * 0.76, w - 24, 3.5, fill=(222, 208, 184))
        vp.line(12, h * 0.79, w - 12, h * 0.79, (156, 140, 114), 1.0)
        vp.rect(8, h * 0.795, w - 16, 3.5, fill=(204, 188, 164))
        vp.rect(4, h * 0.83, w - 8, h * 0.17, fill=(42, 68, 118))
        # Royal-blue Coalition stage banner + podium + Jess Wilson silhouette + crowd
        vp.rect(w * 0.34, h * 0.73, w * 0.32, h * 0.27, fill=(24, 78, 168), outline=(244, 206, 102), width=1.2)
        vp.circle(cx_m, h * 0.62, 4.2, fill=(32, 36, 48))
        vp.poly([(w * 0.45, h * 0.74), (w * 0.55, h * 0.74), (w * 0.54, h * 0.66), (w * 0.46, h * 0.66)], fill=(186, 42, 64))
        vp.line(w * 0.54, h * 0.68, w * 0.60, h * 0.60, (186, 42, 64), 2.2)  # raised arm
        for cr_x in (20, 34, 48, 144, 158, 172):
            vp.circle(cr_x, h - 7, 4.5, fill=(22, 30, 46))

    elif kind == "macys_parade":
        # Midtown Manhattan avenue canyon + 3 giant festive balloons + tether lines + confetti + crowd
        vp.vgrad(0, 0, w, h, (78, 152, 226), (198, 228, 248))
        # Left & right avenue skyscrapers with 3D perspective depth
        vp.rect(0, 8, 36, h, fill=(182, 146, 118))
        vp.poly([(36, 8), (48, 18), (48, h), (36, h)], fill=(138, 106, 84))
        vp.rect(w - 36, 6, 36, h, fill=(148, 162, 178))
        vp.poly([(w - 36, 6), (w - 48, 16), (w - 48, h), (w - 36, h)], fill=(106, 120, 138))
        vp.rect(48, h * 0.42, 18, h * 0.58, fill=(198, 178, 152))
        vp.rect(w - 66, h * 0.38, 18, h * 0.62, fill=(176, 158, 142))
        for wy in range(16, h - 14, 8):
            for wx in (6, 16, 26, w - 30, w - 20, w - 10):
                vp.rect(wx, wy, 5, 4, fill=(232, 240, 248, 190))
        # Street + crowd
        vp.rect(36, h - 12, w - 72, 12, fill=(74, 78, 86))
        # Tether strings to handlers
        for bx, by in ((78, 30), (116, 24), (100, 40)):
            vp.line(bx - 4, by + 10, bx - 10, h - 8, (255, 255, 255, 195), 0.9)
            vp.line(bx + 4, by + 10, bx + 8, h - 8, (255, 255, 255, 195), 0.9)
        # Giant crimson balloon (left-center)
        vp.ellipse(60, 14, 34, 24, fill=(218, 44, 48), outline=(156, 24, 28), width=1.0)
        vp.circle(88, 22, 9, fill=(232, 58, 62))
        vp.ellipse(66, 18, 10, 5, fill=(255, 196, 196, 180))
        # Giant golden-yellow balloon (right-center)
        vp.circle(118, 24, 13, fill=(246, 194, 42), outline=(188, 138, 18), width=1.0)
        vp.circle(114, 20, 4, fill=(255, 242, 176, 190))
        # Emerald/cyan float balloon (mid-low)
        vp.ellipse(86, 36, 26, 14, fill=(38, 168, 142))
        # Parade float + crowd heads + confetti
        vp.rect(74, h - 15, 44, 7, fill=(238, 84, 54))
        vp.rect(80, h - 20, 32, 5, fill=(248, 212, 78))
        for cx in range(42, w - 42, 9):
            vp.circle(cx, h - 5, 3.2, fill=(34, 38, 48))
        for cx, cy, ccol in ((58, 26, (248, 208, 56)), (98, 14, (236, 64, 98)), (136, 34, (64, 196, 132)), (132, 16, (255, 255, 255))):
            vp.circle(cx, cy, 1.6, fill=ccol)

    elif kind == "la_quake":
        # California sunset sky + LAX Theme Building parabolic arches + tower + go-around jet + seismic trace
        vp.vgrad(0, 0, w, h, (68, 104, 162), (242, 178, 128))
        vp.rect(0, h * 0.76, w, h * 0.24, fill=(68, 74, 84))
        # Concentric seismic shockwave rings from coast (bottom-left)
        for r in (22, 38, 56, 76):
            vp.circle(26, h * 0.84, r, fill=None, outline=(224, 52, 48, 135), width=1.3)
        # LAX control tower (left-center)
        vp.poly([(44, h * 0.76), (52, h * 0.76), (50, h * 0.34), (46, h * 0.34)], fill=(214, 220, 228))
        vp.poly([(41, h * 0.34), (55, h * 0.34), (58, h * 0.25), (38, h * 0.25)], fill=(52, 108, 152), outline=(238, 244, 250), width=1.0)
        # LAX Theme Building iconic parabolic arches (center-right)
        ax = w * 0.56
        for dx_s in (-32, 32):
            pts = []
            for i in range(11):
                t = i / 10.0
                px = ax + dx_s * (1.0 - t)
                py = h * 0.76 - math.sin(t * math.pi * 0.5) * (h * 0.32)
                pts.append((px, py))
            for i in range(len(pts) - 1):
                vp.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], (246, 248, 252), 2.4)
        vp.ellipse(ax - 18, h * 0.46, 36, 8, fill=(236, 240, 246), outline=(140, 152, 168), width=1.0)
        vp.rect(ax - 5, h * 0.50, 10, h * 0.26, fill=(198, 206, 218))
        # Delta-style jet climbing sharply in go-around (clear below top-right badge)
        vp.poly([(118, 34), (158, 22), (166, 23), (160, 27), (122, 38)], fill=(244, 246, 252))
        vp.poly([(118, 34), (114, 25), (122, 32)], fill=(196, 34, 44))  # red tail fin
        vp.poly([(134, 30), (146, 40), (152, 38), (142, 28)], fill=(38, 62, 108))
        # Seismograph waveform strip along bottom
        wave = [(6, h - 7), (44, h - 7), (50, h - 12), (55, h - 3), (60, h - 18), (65, h - 2), (70, h - 15), (76, h - 4), (82, h - 10), (92, h - 7), (w - 6, h - 7)]
        for i in range(len(wave) - 1):
            vp.line(wave[i][0], wave[i][1], wave[i + 1][0], wave[i + 1][1], (252, 92, 78), 1.5)

    elif kind == "israel_pm":
        # Jerusalem limestone Knesset colonnade + Israeli flag + Netanyahu & Eisenkot unity podium
        vp.vgrad(0, 0, w, h, (148, 184, 216), (238, 224, 194))
        # Knesset colonnade
        kx, kw = 18, w - 36
        vp.rect(kx, h * 0.30, kw, 6, fill=(236, 222, 192), outline=(168, 148, 118), width=1.0)
        vp.rect(kx + 4, h * 0.36, kw - 8, h * 0.44, fill=(138, 122, 98))
        for i in range(9):
            cx = kx + 8 + i * ((kw - 20) / 8.0)
            vp.rect(cx, h * 0.36, 4.5, h * 0.44, fill=(234, 218, 188))
        # Israeli flag on roof
        vp.line(w * 0.50, h * 0.30, w * 0.50, 12, (92, 98, 108), 1.2)
        vp.rect(w * 0.50, 13, 15, 10, fill=(252, 252, 255), outline=(42, 92, 178), width=0.8)
        vp.line(w * 0.50 + 1, 15, w * 0.50 + 14, 15, (32, 88, 184), 1.2)
        vp.line(w * 0.50 + 1, 21, w * 0.50 + 14, 21, (32, 88, 184), 1.2)
        vp.circle(w * 0.50 + 7.5, 18, 1.8, fill=(32, 88, 184))
        # Foreground negotiating table + two suited leader silhouettes
        vp.rect(0, h * 0.80, w, h * 0.20, fill=(92, 74, 58))
        vp.poly([(w * 0.30, h), (w * 0.70, h), (w * 0.64, h * 0.76), (w * 0.36, h * 0.76)], fill=(154, 112, 72), outline=(228, 198, 152), width=1.0)
        vp.rect(w * 0.44, h * 0.77, w * 0.12, 4, fill=(250, 250, 252))  # rotation agreement folder
        for lx, tilt in ((w * 0.32, 4), (w * 0.68, -4)):
            vp.circle(lx, h * 0.58, 5.5, fill=(32, 36, 46))
            vp.poly([(lx - 9, h), (lx + 9, h), (lx + 7 + tilt, h * 0.65), (lx - 7 + tilt, h * 0.65)], fill=(26, 34, 52))
            vp.line(lx, h * 0.66, lx + tilt * 0.4, h * 0.76, (186, 42, 48) if tilt > 0 else (56, 118, 188), 1.8)

    elif kind == "gaza_msf":
        # Gaza blocks + white MSF clinic compound + red medical cross/banner + aid vehicle + smoke haze
        vp.vgrad(0, 0, w, h, (176, 188, 202), (226, 214, 198))
        # Distant sand-coloured blocks
        for bx, byf, bw in ((10, 0.40, 28), (42, 0.48, 24), (132, 0.36, 32), (166, 0.46, 22)):
            vp.rect(bx, h * byf, bw, h * (1.0 - byf), fill=(188, 172, 152))
        # Dust/smoke plume behind scarred wall on right
        vp.circle(144, h * 0.34, 13, fill=(108, 104, 102, 150))
        vp.circle(154, h * 0.46, 11, fill=(128, 120, 114, 150))
        # White MSF clinic compound
        vp.rect(24, h * 0.46, 98, h * 0.38, fill=(246, 244, 240), outline=(156, 150, 142), width=1.0)
        vp.rect(24, h * 0.46, 98, 5, fill=(204, 38, 42))
        # Red MSF cross emblem on clinic wall
        vp.rect(42, h * 0.55, 18, 14, fill=(255, 255, 255), outline=(196, 36, 40), width=1.0)
        vp.line(51, h * 0.57, 51, h * 0.67, (204, 36, 40), 2.4)
        vp.line(46, h * 0.62, 56, h * 0.62, (204, 36, 40), 2.4)
        vp.rect(68, h * 0.56, 14, 18, fill=(92, 114, 132))
        vp.rect(92, h * 0.56, 16, 10, fill=(108, 128, 146))
        # Road + MSF aid Land Cruiser + yellow inquiry cordon tape
        vp.rect(0, h * 0.82, w, h * 0.18, fill=(142, 132, 118))
        vx, vy = 96, h * 0.69
        vp.rrect(vx, vy, 42, 15, 2, fill=(252, 252, 254), outline=(88, 92, 98), width=1.0)
        vp.rect(vx + 6, vy + 3, 14, 5, fill=(78, 118, 148))
        vp.line(vx + 29, vy + 4, vx + 29, vy + 10, (204, 36, 40), 1.8)
        vp.line(vx + 26, vy + 7, vx + 32, vy + 7, (204, 36, 40), 1.8)
        vp.circle(vx + 9, vy + 15, 3.3, fill=(32, 34, 38))
        vp.circle(vx + 32, vy + 15, 3.3, fill=(32, 34, 38))
        vp.line(12, h * 0.78, 86, h * 0.80, (244, 198, 42), 1.6)

    elif kind == "falklands_oil":
        # South Atlantic swells + Falklands cliff + 4-leg truss offshore rig + flare + ITLOS scales
        vp.vgrad(0, 0, w, h * 0.58, (118, 158, 196), (210, 228, 242))
        # Falkland headland on left
        vp.poly([(0, h * 0.58), (18, h * 0.45), (42, h * 0.51), (58, h * 0.58)], fill=(92, 112, 86))
        vp.poly([(18, h * 0.45), (34, h * 0.52), (58, h * 0.58), (42, h * 0.51)], fill=(68, 86, 64))
        # Deep South Atlantic sea + dark rolling wave troughs
        vp.vgrad(0, h * 0.57, w, h * 0.43, (24, 74, 118), (12, 40, 72))
        vp.poly([(0, h * 0.69), (w * 0.28, h * 0.65), (w * 0.58, h * 0.71), (w * 0.85, h * 0.66), (w, h * 0.70), (w, h * 0.76), (0, h * 0.76)], fill=(18, 56, 94, 145))
        vp.poly([(0, h * 0.85), (w * 0.24, h * 0.80), (w * 0.54, h * 0.86), (w * 0.82, h * 0.81), (w, h * 0.85), (w, h), (0, h)], fill=(12, 36, 64, 165))
        # Offshore oil platform centered in clear sky gap with 4 steel legs & X-truss bracing
        rx = w * 0.57
        # Submerged twin pontoon beam
        vp.rrect(rx - 26, h * 0.69, 52, 5, 2, fill=(46, 58, 74), outline=(78, 92, 110), width=0.7)
        # Diagonal steel cross-bracing struts between legs
        vp.line(rx - 20, h * 0.49, rx - 7, h * 0.69, (112, 126, 142), 1.1)
        vp.line(rx - 7, h * 0.49, rx - 20, h * 0.69, (86, 98, 114), 1.0)
        vp.line(rx - 7, h * 0.49, rx + 7, h * 0.69, (112, 126, 142), 1.1)
        vp.line(rx + 7, h * 0.49, rx - 7, h * 0.69, (86, 98, 114), 1.0)
        vp.line(rx + 7, h * 0.49, rx + 20, h * 0.69, (112, 126, 142), 1.1)
        vp.line(rx + 20, h * 0.49, rx + 7, h * 0.69, (86, 98, 114), 1.0)
        # 4 heavy vertical support legs (sunlit left + shaded right faces)
        for lx_off, lw_leg in ((-23, 5.2), (-9, 4.4), (5, 4.4), (18, 5.2)):
            vp.rect(rx + lx_off, h * 0.47, lw_leg * 0.56, h * 0.26, fill=(138, 150, 164))
            vp.rect(rx + lx_off + lw_leg * 0.56, h * 0.47, lw_leg * 0.44, h * 0.26, fill=(62, 72, 86))
        # White foamy wave collars breaking around each rig leg at waterline
        for lx_c in (rx - 20.4, rx - 6.8, rx + 7.2, rx + 20.6):
            vp.ellipse(lx_c - 6.0, h * 0.70, 12.0, 3.8, fill=(232, 246, 255, 215))
        # Steel sub-deck girder + safety-yellow main deck + quarters + crane
        vp.rect(rx - 27, h * 0.465, 54, 3.2, fill=(68, 78, 92))
        vp.rect(rx - 29, h * 0.415, 58, 5.5, fill=(224, 172, 44), outline=(78, 86, 96), width=0.9)
        vp.rect(rx - 23, h * 0.34, 18, 7.5, fill=(234, 238, 244), outline=(112, 122, 134), width=0.7)
        vp.rect(rx - 20, h * 0.365, 12, 2.2, fill=(52, 84, 116))
        vp.line(rx - 24, h * 0.415, rx - 33, h * 0.34, (92, 104, 118), 1.2)  # port crane boom
        # Tall lattice drilling derrick
        vp.poly([(rx - 2, h * 0.415), (rx + 10, h * 0.415), (rx + 6.5, h * 0.13), (rx + 1.5, h * 0.13)], fill=None, outline=(52, 62, 76), width=1.4)
        for ty0, ty1 in ((0.41, 0.32), (0.32, 0.23), (0.23, 0.14)):
            vp.line(rx - 1, h * ty0, rx + 8, h * ty1, (64, 74, 88), 0.9)
            vp.line(rx + 9, h * ty0, rx, h * ty1, (64, 74, 88), 0.9)
        # Flare boom + warm glow halo + two-tone flame (clear below top-right badge) + golden glint on waves
        vp.line(rx + 25, h * 0.43, rx + 39, h * 0.36, (78, 88, 100), 1.3)
        vp.circle(rx + 43, h * 0.34, 6.8, fill=(252, 156, 54, 82))
        vp.poly([(rx + 39, h * 0.36), (rx + 43, h * 0.29), (rx + 48, h * 0.35), (rx + 43, h * 0.39)], fill=(248, 114, 28))
        vp.poly([(rx + 40.5, h * 0.36), (rx + 43, h * 0.31), (rx + 45.5, h * 0.355)], fill=(255, 226, 102))
        for gi in range(3):
            vp.line(rx + 36 + gi * 2, h * (0.63 + gi * 0.06), rx + 46 - gi * 2, h * (0.63 + gi * 0.06), (252, 188, 92, 145), 1.2)
        # Rolling South Atlantic whitecap swells across foreground & mid-sea
        for wx, wyf, ww in ((8, 0.65, 22), (56, 0.64, 18), (150, 0.66, 24), (14, 0.79, 28), (64, 0.78, 24), (114, 0.81, 28), (154, 0.79, 24), (28, 0.91, 32), (92, 0.92, 34), (146, 0.90, 28)):
            vp.line(wx, h * wyf, wx + ww * 0.55, h * wyf - 1.8, (214, 238, 252, 185), 1.4)
            vp.line(wx + ww * 0.55, h * wyf - 1.8, wx + ww, h * wyf + 0.6, (164, 206, 234, 150), 1.1)
        # ITLOS judicial scales emblem on warm parchment medallion (below top-left pill)
        sx, sy = 36, h * 0.51
        vp.circle(sx, sy, 12.8, fill=(252, 246, 228, 228), outline=(176, 134, 38), width=1.0)
        vp.line(sx, sy - 7, sx, sy + 8, (148, 104, 22), 1.5)
        vp.line(sx - 9, sy - 3, sx + 9, sy - 3, (148, 104, 22), 1.3)
        for bx in (sx - 9, sx + 9):
            vp.line(bx, sy - 3, bx - 3.5, sy + 3.5, (148, 104, 22), 0.9)
            vp.line(bx, sy - 3, bx + 3.5, sy + 3.5, (148, 104, 22), 0.9)
            vp.poly([(bx - 4, sy + 3.5), (bx + 4, sy + 3.5), (bx + 2.5, sy + 6), (bx - 2.5, sy + 6)], fill=(196, 152, 42))

    elif kind == "canary_boat":
        # Atlantic dawn + volcanic Canary peak + rolling swells + Salvamento rescue vessel + wooden migrant boat
        vp.vgrad(0, 0, w, h * 0.56, (44, 66, 102), (206, 168, 142))
        # Distant Canary volcanic island silhouette
        vp.poly([(8, h * 0.56), (28, h * 0.40), (48, h * 0.48), (68, h * 0.56)], fill=(76, 78, 96))
        vp.vgrad(0, h * 0.55, w, h * 0.45, (22, 68, 112), (12, 40, 72))
        # Searchlight beam from rescue ship to wooden boat
        vp.poly([(w - 62, h * 0.54), (48, h * 0.68), (82, h * 0.78)], fill=(255, 244, 186, 78))
        # Migrant open wooden boat on swells (left-center)
        bx, by = 48, h * 0.72
        vp.poly([(bx, by), (bx + 36, by - 2), (bx + 30, by + 6), (bx + 5, by + 6)], fill=(108, 66, 38))
        for px in range(int(bx) + 6, int(bx) + 30, 6):
            vp.circle(px, by - 3, 2.2, fill=(32, 36, 46))
        # Orange & white Spanish rescue vessel (right)
        rx, ry = w - 74, h * 0.62
        vp.poly([(rx, ry + 2), (rx + 56, ry + 2), (rx + 50, ry + 11), (rx + 8, ry + 11)], fill=(226, 78, 34))
        vp.rect(rx + 16, ry - 8, 22, 10, fill=(246, 248, 252))
        vp.rect(rx + 18, ry - 6, 10, 4, fill=(44, 76, 112))
        vp.line(rx + 28, ry - 8, rx + 28, ry - 16, (220, 226, 234), 1.4)
        vp.circle(rx + 28, ry - 16, 2.2, fill=(255, 232, 118))
        # Rolling whitecap swells
        for wx in range(6, w - 16, 26):
            vp.line(wx, h * 0.84, wx + 16, h * 0.81, (196, 226, 246, 155), 1.4)

    elif kind == "hera_asteroid":
        # Deep cosmos + stars + dashed shortened orbit + cratered Dimorphos + ESA Hera probe & lidar fan
        vp.vgrad(0, 0, w, h, (10, 14, 30), (24, 34, 62))
        for sx, sy, sr in ((16, 18, 1.0), (38, 52, 1.2), (66, 14, 0.9), (96, 56, 1.1), (124, 12, 1.3), (174, 20, 1.0), (180, 56, 1.2), (82, 30, 0.9)):
            vp.circle(sx, sy, sr, fill=(236, 242, 255))
        # Distant parent asteroid Didymos crescent in center-top open sky
        vp.circle(102, 14, 8.5, fill=(92, 88, 96))
        vp.circle(105, 15, 7.8, fill=(14, 20, 40))
        # Orbital arc
        vp.ellipse(64, 18, 126, 46, fill=None, outline=(88, 188, 236, 115), width=1.1)
        # Cyan lidar scan cone from Hera to Dimorphos crater
        vp.poly([(68, h * 0.48), (128, h * 0.28), (132, h * 0.68)], fill=(76, 218, 246, 58))
        # Asteroid Dimorphos (right) with prominent stadium DART crater
        ax, ay = 144, h * 0.48
        vp.poly(
            [(ax - 22, ay - 10), (ax - 8, ay - 21), (ax + 14, ay - 18), (ax + 24, ay - 4), (ax + 20, ay + 15), (ax + 2, ay + 21), (ax - 18, ay + 14)],
            fill=(146, 138, 128),
            outline=(88, 82, 76),
            width=1.0,
        )
        vp.poly([(ax + 2, ay - 19), (ax + 14, ay - 18), (ax + 24, ay - 4), (ax + 20, ay + 15), (ax + 2, ay + 21)], fill=(86, 80, 76))
        # Stadium crater on left face facing Hera
        vp.ellipse(ax - 18, ay - 9, 16, 18, fill=(68, 62, 58), outline=(216, 204, 186), width=1.4)
        # ESA Hera spacecraft + twin solar wings (left)
        hx, hy = 52, h * 0.48
        vp.poly([(hx - 34, hy - 14), (hx - 8, hy - 6), (hx - 8, hy - 1), (hx - 34, hy - 9)], fill=(38, 98, 188), outline=(168, 206, 246), width=0.9)
        vp.poly([(hx + 8, hy + 1), (hx + 34, hy + 9), (hx + 34, hy + 14), (hx + 8, hy + 6)], fill=(38, 98, 188), outline=(168, 206, 246), width=0.9)
        vp.rect(hx - 8, hy - 7, 16, 14, fill=(218, 172, 58), outline=(138, 102, 24), width=1.0)
        vp.ellipse(hx + 7, hy - 5, 6, 10, fill=(238, 242, 248))

    elif kind == "russia_sub":
        # Arctic twilight + snowy shipyard cranes + surfaced nuclear sub with sail highlights & churning wake
        vp.vgrad(0, 0, w, h * 0.54, (34, 52, 80), (162, 188, 212))
        # Distant snowy shore & shipyard gantry cranes
        vp.poly([(0, h * 0.54), (34, h * 0.45), (86, h * 0.50), (144, h * 0.44), (w, h * 0.52), (w, h * 0.55), (0, h * 0.55)], fill=(216, 226, 236))
        vp.line(146, h * 0.45, 154, h * 0.30, (74, 88, 106), 1.2)
        vp.line(154, h * 0.30, 172, h * 0.34, (74, 88, 106), 1.1)
        vp.vgrad(0, h * 0.54, w, h * 0.46, (24, 50, 76), (10, 26, 44))
        # Turbulent V-wake fan & cyan-white stern wash behind propeller (left/stern)
        vp.poly([(4, h * 0.69), (34, h * 0.71), (34, h * 0.76), (4, h * 0.84)], fill=(116, 184, 216, 118))
        vp.poly([(8, h * 0.72), (36, h * 0.72), (36, h * 0.75), (10, h * 0.80)], fill=(224, 244, 255, 175))
        for wx_f, wy_f, wr_w in ((14, 0.74, 12), (24, 0.735, 10), (34, 0.73, 8)):
            vp.ellipse(wx_f - wr_w, h * wy_f - 2.2, wr_w * 2, 4.4, fill=(238, 248, 255, 195))
        # Vertical tail rudder fin at stern with icy leading-edge highlight
        vp.poly([(27, h * 0.68), (36, h * 0.68), (33, h * 0.56), (29, h * 0.56)], fill=(30, 38, 48))
        vp.line(33, h * 0.56, 36, h * 0.67, (146, 168, 192), 1.0)
        # Surfaced nuclear submarine hull + dorsal specular deck + sonar bow sheen + red waterline
        vp.ellipse(26, h * 0.61, 146, 16, fill=(30, 38, 48))
        vp.ellipse(32, h * 0.62, 134, 5.8, fill=(68, 82, 98))  # dorsal casing sheen
        vp.line(38, h * 0.635, 160, h * 0.635, (148, 170, 194, 185), 1.1)  # crisp upper deck highlight
        vp.ellipse(154, h * 0.63, 16, 8, fill=(88, 106, 126, 165))  # rounded bow sonar dome highlight
        for rx_rib in range(52, 152, 16):
            vp.line(rx_rib, h * 0.63, rx_rib, h * 0.71, (20, 26, 36, 130), 0.8)
        vp.line(32, h * 0.72, 166, h * 0.72, (178, 46, 44), 1.6)  # crimson lower anti-fouling stripe
        # Conning tower (sail) with sunlit forward/top bevel highlights, bridge windows & hydroplanes
        vp.poly([(78, h * 0.64), (106, h * 0.64), (102, h * 0.44), (82, h * 0.44)], fill=(26, 34, 44))
        vp.poly([(95, h * 0.63), (106, h * 0.63), (102, h * 0.44), (96, h * 0.44)], fill=(78, 94, 114))  # lit forward face of sail
        vp.line(82, h * 0.44, 102, h * 0.44, (218, 234, 248), 1.3)  # icy top brow specular rim
        vp.line(102, h * 0.44, 106, h * 0.63, (196, 218, 238), 1.2)  # crisp leading-edge highlight
        vp.rect(93, h * 0.475, 7.5, 2.4, fill=(214, 238, 255))  # illuminated bridge cockpit slit
        # Sail dive planes with bright top edge
        vp.line(74, h * 0.535, 110, h * 0.535, (42, 52, 66), 2.4)
        vp.line(75, h * 0.525, 110, h * 0.525, (168, 190, 212), 1.1)
        # Periscope, radar mast & tiny naval ensign
        vp.line(88, h * 0.44, 88, h * 0.32, (124, 142, 162), 1.3)
        vp.circle(88, h * 0.32, 1.5, fill=(208, 226, 242))
        vp.line(95, h * 0.44, 95, h * 0.35, (112, 130, 150), 1.2)
        vp.rect(80, h * 0.35, 7.5, 4.5, fill=(244, 248, 252))
        vp.line(80, h * 0.35, 87.5, h * 0.395, (36, 92, 184), 0.9)
        vp.line(80, h * 0.395, 87.5, h * 0.35, (36, 92, 184), 0.9)
        # Continuous foamy hull waterline + curling white bow wave spray + trailing wake streaks
        vp.line(24, h * 0.74, 174, h * 0.74, (232, 246, 255, 220), 1.9)
        vp.poly([(164, h * 0.74), (176, h * 0.69), (182, h * 0.74), (170, h * 0.76)], fill=(240, 250, 255, 225))
        vp.line(10, h * 0.78, 96, h * 0.77, (176, 218, 242, 165), 1.2)
        vp.line(22, h * 0.81, 148, h * 0.78, (148, 196, 226, 130), 1.0)
        # Ice floes in foreground
        vp.poly([(10, h * 0.86), (34, h * 0.84), (42, h * 0.89), (14, h * 0.91)], fill=(218, 234, 246))
        vp.poly([(152, h * 0.86), (182, h * 0.83), (186, h * 0.88), (156, h * 0.90)], fill=(218, 234, 246))


# =============================================================================
# DETAILED WORLD MAP WITH 13 NUMBERED STORY PINS
# =============================================================================
CONTINENT_POLYS: list[list[tuple[float, float]]] = [
    # North America (detailed coastline)
    [
        (70, -162), (71, -152), (69, -136), (62, -110), (63, -92), (58, -94),
        (52, -80), (60, -78), (62, -66), (53, -56), (45, -61), (42, -70),
        (35, -75), (25, -80), (29, -84), (29, -95), (21, -97), (19, -91),
        (15, -84), (9, -79), (8, -82), (15, -93), (19, -104), (24, -108),
        (31, -114), (23, -110), (33, -118), (40, -124), (49, -125), (58, -137),
        (61, -150), (55, -162), (62, -165),
    ],
    # Greenland
    [(81, -46), (81, -18), (70, -22), (60, -44), (66, -54), (76, -66)],
    # Cuba / Hispaniola
    [(23, -84), (20, -74), (19, -76), (22, -84)],
    # South America
    [
        (12, -72), (10, -62), (5, -52), (0, -49), (-6, -35), (-13, -38),
        (-23, -42), (-33, -52), (-39, -58), (-47, -66), (-54, -68), (-53, -73),
        (-42, -74), (-30, -71), (-18, -71), (-12, -77), (-5, -81), (2, -79), (8, -77),
    ],
    # UK & Ireland
    [(58.5, -5.5), (57.5, -1.8), (51.2, 1.4), (50.1, -5.2), (54.5, -5.8)],
    [(55.2, -7.5), (53.4, -6.1), (51.5, -9.8), (54.2, -10.0)],
    # Continental Europe & Scandinavia
    [
        (71, 26), (69, 32), (60, 30), (55, 21), (54, 10), (57, 8), (62, 5), (68, 14),
    ],
    [
        (59, 31), (54, 36), (47, 39), (44, 29), (41, 28), (37, 23), (40, 20),
        (45, 14), (40, 18), (38, 15), (44, 9), (43, 3), (36, -5.5), (37, -9),
        (43, -9), (44, -1.5), (48, -4.5), (51, 2), (54, 9), (55, 20),
    ],
    # Africa
    [
        (36, -5.5), (37, 10), (32, 15), (31, 32), (22, 37), (12, 44), (12, 51),
        (2, 45), (-5, 40), (-15, 40), (-25, 33), (-34, 25), (-34.5, 18.5),
        (-22, 14), (-12, 13), (-5, 12), (4, 9), (5, 1), (4.5, -7.5), (11, -16),
        (15, -17), (22, -16), (29, -11),
    ],
    # Madagascar
    [(-12, 49), (-19, 49.5), (-25.5, 47), (-25, 44), (-16, 44.5)],
    # Asia (Anatolia, Arabia, India, SE Asia, China, Siberia, Kamchatka)
    [
        (41, 29), (42, 41), (47, 40), (55, 37), (70, 33), (73, 72), (75, 105),
        (71, 140), (66, 174), (60, 164), (51, 157), (59, 152), (54, 140),
        (43, 132), (35, 129), (39, 125), (40, 120), (35, 120), (31, 122),
        (23, 117), (21, 108), (12, 109), (9, 105), (13, 101), (2, 103),
        (8, 98), (16, 97), (22, 91), (21, 87), (15, 80), (8, 77.5), (18, 73),
        (24, 68), (25, 57), (22, 59.5), (13, 45), (20, 40), (28, 35), (32, 35),
        (36, 36), (37, 27),
    ],
    # Sri Lanka
    [(9.5, 80), (6.0, 81.8), (6.2, 79.9)],
    # Japan
    [(45, 142), (42, 145), (36, 141), (33, 131), (36, 136), (41, 140)],
    # Taiwan
    [(25.3, 121.0), (25.1, 122.0), (22.0, 120.9), (22.8, 120.1)],
    # Philippines
    [(18.5, 121), (14, 123), (7, 126), (8, 122), (14, 120)],
    # Sumatra, Java, Borneo
    [(5.5, 95.5), (-5.5, 105.5), (-5.8, 104), (4.0, 96)],
    [(-6.2, 106), (-7.8, 114.5), (-8.5, 114), (-7.0, 106)],
    [(7, 117), (1, 118), (-3.5, 116), (-3, 110), (2, 109.5)],
    # Australia & Tasmania
    [
        (-12, 131), (-11, 136), (-15, 141), (-11, 142.5), (-19, 147), (-27, 153.5),
        (-35, 151), (-38.5, 146), (-36, 139), (-32, 133), (-34, 122), (-34, 115),
        (-22, 114), (-16, 123),
    ],
    [(-41, 145), (-41, 148), (-43.5, 147), (-43, 145)],
    # New Zealand
    [(-35, 173), (-39, 178), (-41.5, 175), (-38, 174)],
    [(-41.8, 173.5), (-46.5, 168), (-45, 167), (-41.2, 172)],
]


def draw_world_map_panel(eng: PageEngine, x: int, y: int, w: int, h: int) -> None:
    """Render WHERE IT HAPPENED world map with 13 numbered pins matching Cards 1..13."""
    vp = eng.root_vp
    # Header line
    eng.queue_text("WHERE IT HAPPENED", x, y + 1, "bold", 11, INK, "lt")
    eng.queue_text("pins = picture stories", x + w, y + 2, "italic", 10, INK_MUTED, "rt")
    vp.line(x, y + 15, x + w, y + 15, RULE_DARK, 1.0)

    mx, my = x, y + 19
    mw, mh = w, 144

    mvp, commit = eng.mount_subviewport(mx, my, mw, mh, top_radius=0)
    # Ocean gradient + crisp graticule
    mvp.vgrad(0, 0, mw, mh, (206, 222, 236), (222, 235, 245))

    def proj(lat: float, lon: float) -> tuple[float, float]:
        px = (lon + 168.0) / 348.0 * mw
        py = (76.0 - lat) / 138.0 * mh
        return px, py

    for glat in (50.0, 23.5, 0.0, -23.5, -50.0):
        _, gy = proj(glat, 0.0)
        mvp.line(0, gy, mw, gy, (182, 202, 218) if glat != 0.0 else (162, 186, 206), 0.8)
    for glon in (-120.0, -60.0, 0.0, 60.0, 120.0):
        gx, _ = proj(0.0, glon)
        mvp.line(gx, 0, gx, mh, (188, 206, 220), 0.8)

    # Coastal shelf glow + sage-warm land fill + crisp coastline
    for poly_ll in CONTINENT_POLYS:
        pts_sh = [(proj(lat, lon)[0] + 0.9, proj(lat, lon)[1] + 0.9) for lat, lon in poly_ll]
        mvp.poly(pts_sh, fill=(182, 202, 218))
    for poly_ll in CONTINENT_POLYS:
        pts = [proj(lat, lon) for lat, lon in poly_ll]
        mvp.poly(pts, fill=(198, 206, 182), outline=(126, 138, 114), width=0.8)

    # Deep-space orbital inset box for Pin 12 (Dimorphos) in upper-left Pacific sky
    mvp.rrect(4, 4, 68, 21, 5, fill=(18, 28, 52, 232), outline=(112, 168, 224), width=0.9)
    mvp.ellipse(27, 8.5, 40, 12, fill=None, outline=(112, 204, 242, 155), width=0.8)
    mvp.circle(60, 14.5, 2.3, fill=(186, 178, 164))

    # Compute pin marker positions (spread European / Levant / Near East cluster cleanly)
    pin_offsets: dict[int, tuple[float, float]] = {
        13: (8.0, -1.5),   # N. Russia E-NE
        3: (-14.0, -3.0),  # Dnipro W-NW
        8: (8.5, -7.5),    # Jerusalem NE
        9: (-13.5, 9.5),   # Gaza SW
        11: (-5.5, 2.0),   # Canary Is. W-SW
        2: (5.5, 8.5),     # Gulf of Oman SE
        4: (8.5, -4.5),    # Kunar NE
    }
    pin_centers: list[tuple[int, float, float, tuple[int, int, int]]] = []
    for c in PICTURE_CARDS:
        num = int(c["num"])
        status = str(c["status"])
        pcol = BADGE_STYLES[status][0] if status in ("OFFICIAL", "CLAIM") else CRIMSON
        if num in (1, 5, 6, 8):
            pcol = (26, 78, 164)
        if c["lat"] is None:
            # Pin 12 inside deep space inset
            pin_centers.append((num, 14.5, 14.5, (58, 92, 158)))
            continue
        tx, ty = proj(float(c["lat"]), float(c["lon"]))
        ox, oy = pin_offsets.get(num, (0.0, 0.0))
        bx = max(8.5, min(mw - 8.5, tx + ox))
        by = max(8.5, min(mh - 8.5, ty + oy))
        if abs(ox) > 1.0 or abs(oy) > 1.0:
            mvp.line(tx, ty, bx, by, (28, 32, 42), 1.2)
            mvp.circle(tx, ty, 2.0, fill=(20, 24, 32))
        pin_centers.append((num, bx, by, pcol))

    # Assert wide pin-to-pin separation across all 13 map pins (>= 15.0px)
    for i in range(len(pin_centers)):
        for j in range(i + 1, len(pin_centers)):
            dx = pin_centers[i][1] - pin_centers[j][1]
            dy = pin_centers[i][2] - pin_centers[j][2]
            dist = math.hypot(dx, dy)
            assert dist >= 15.0, f"Map pins {pin_centers[i][0]} and {pin_centers[j][0]} too close ({dist:.1f}px)"

    # Bold enlarged pins (outer radius 7.4 with crisp white ring + inner 5.9 colored disc)
    for num, bx, by, pcol in pin_centers:
        mvp.circle(bx + 0.8, by + 1.0, 7.5, fill=(18, 22, 30, 90))
        mvp.circle(bx, by, 7.4, fill=(255, 255, 255), outline=(28, 36, 48, 115), width=0.6)
        mvp.circle(bx, by, 5.9, fill=pcol)

    commit()
    vp.rect(mx, my, mw, mh, fill=None, outline=RULE_DARK, width=1.0)

    # Queue crisp 9pt bold pin numbers on 1x text layer
    for num, bx, by, _pcol in pin_centers:
        eng.queue_text(str(num), mx + bx, my + by + 0.4, "bold", 9, (255, 255, 255), "mm")
    eng.queue_text("space", mx + 47, my + 14.5, "italic", 8, (214, 232, 252), "mm")

    # 3-line Pin Key below map (line spacing 13.5px)
    ky = my + mh + 4
    key_lines = [
        "1 Taipei · 2 Gulf of Oman · 3 Dnipro · 4 Kunar · 5 Melbourne",
        "6 New York · 7 Los Angeles · 8 Jerusalem · 9 Gaza · 10 Falklands",
        "11 Canary Is. · 12 Dimorphos (ESA space) · 13 N. Russia",
    ]
    for i, kl in enumerate(key_lines):
        eng.queue_text(kl, x, ky + i * 13.5, "regular", 9, INK_BODY, "lt")


# =============================================================================
# CARD RENDERER (TOP SCENE + BADGES + SERIF HEADLINE + DECK + WHY + SOURCE)
# =============================================================================
def draw_story_card(
    eng: PageEngine,
    card: dict[str, object],
    x: int,
    y: int,
    w: int,
    h: int,
    is_hero: bool,
) -> None:
    vp = eng.root_vp
    num = int(card["num"])
    scene_h = 78 if is_hero else 66  # Hero yields 4px extra vertical room to 16pt headline

    # Soft shadow + warm ivory card plate
    vp.rrect(x + 1.5, y + 2.0, w, h, 6, fill=CARD_SHADOW)
    vp.rrect(x, y, w, h, 6, fill=CARD_BG, outline=CARD_BORDER, width=1.0)

    # Clipped top illustration scene with rounded top corners
    svp, commit = eng.mount_subviewport(x + 1, y + 1, w - 2, scene_h, top_radius=5)
    draw_scene(str(card["scene"]), svp, w - 2, scene_h)

    # Top-left number circle + location pill inside scene
    loc_str = str(card["loc"])
    loc_tw = eng.measure_text(loc_str, "bold", 8)
    pill_w = loc_tw + 24
    svp.rrect(5, 5, pill_w, 15, 7.5, fill=(18, 24, 36, 205), outline=(255, 255, 255, 95), width=0.8)
    svp.circle(12.5, 12.5, 6.8, fill=CRIMSON, outline=(255, 255, 255), width=1.0)

    # Top-right key fact pill inside scene
    tag_str = str(card["tag"])
    tag_tw = eng.measure_text(tag_str, "bold", 8)
    tw_box = tag_tw + 10
    tx0 = (w - 2) - tw_box - 5
    tag_bg = (158, 34, 34, 218) if num in (1, 3, 4, 7, 11) else (20, 28, 44, 212)
    svp.rrect(tx0, 5, tw_box, 14, 4, fill=tag_bg, outline=(255, 255, 255, 80), width=0.7)

    commit()
    vp.line(x + 1, y + 1 + scene_h, x + w - 1, y + 1 + scene_h, CARD_BORDER, 1.0)

    # Queue overlay badge text
    eng.queue_text(str(num), x + 1 + 12.5, y + 1 + 12.8, "bold", 9, (255, 255, 255), "mm")
    eng.queue_text(loc_str, x + 1 + 22, y + 1 + 12.6, "bold", 8, (248, 248, 250), "lm")
    eng.queue_text(tag_str, x + 1 + tx0 + tw_box / 2.0, y + 1 + 12.2, "bold", 8, (255, 255, 255), "mm")

    # Card editorial text body
    pad = 7 if is_hero else 6
    tx = x + pad
    tw = w - 2 * pad
    ty = y + scene_h + 5

    # Kicker
    kicker_sz = 9 if is_hero else 8
    eng.queue_text(str(card["kicker"]), tx, ty, "bold", kicker_sz, card["kicker_col"], "lt")  # type: ignore[arg-type]
    ty += 12 if is_hero else 11

    # Headline (2 lines bold serif; Hero upgraded 15 -> 16pt)
    hl_sz = 16 if is_hero else 12
    hl_lh = 17.5 if is_hero else 13.0
    eng.draw_wrapped(
        str(card["headline"]),
        tx,
        ty,
        tw,
        "bold",
        hl_sz,
        hl_lh,
        2,
        INK,
        f"card[{num}].hl",
    )
    ty += 2 * hl_lh + (2.0 if is_hero else 2.0)

    # Deck (2 lines regular serif; Hero deck/WHY gaps tightened by 0.5px each)
    dk_sz = 10 if is_hero else 9
    dk_lh = 12.0 if is_hero else 10.6
    eng.draw_wrapped(
        str(card["deck"]),
        tx,
        ty,
        tw,
        "regular",
        dk_sz,
        dk_lh,
        2,
        INK_BODY,
        f"card[{num}].deck",
    )
    ty += 2 * dk_lh + (2.5 if is_hero else 2.2)

    # WHY IT MATTERS single line
    why_sz = 9 if is_hero else 8
    prefix = "WHY IT MATTERS "
    pw = eng.measure_text(prefix, "bold", why_sz)
    eng.queue_text("WHY IT MATTERS", tx, ty, "bold", why_sz, CRIMSON, "lt")
    why_lines = eng.wrap_lines(str(card["why"]), tw - pw, "regular", why_sz, 1, f"card[{num}].why")
    if why_lines:
        eng.queue_text(why_lines[0], tx + pw, ty, "regular", why_sz, INK, "lt")

    # Bottom bar: Source (left) + Status Badge (right)
    by = y + h - 15
    src_up = str(card["source"]).upper()
    eng.queue_text(src_up, tx, by + 5.5, "bold", 8, INK_MUTED, "lm")

    status = str(card["status"])
    b_bg, b_fg = BADGE_STYLES[status]
    stw = eng.measure_text(status, "bold", 8)
    bw = stw + 10
    bx = x + w - pad - bw
    vp.rrect(bx, by - 0.5, bw, 12, 3, fill=b_bg)
    eng.queue_text(status, bx + bw / 2.0, by + 5.6, "bold", 8, b_fg, "mm")


# =============================================================================
# FULL FRONT PAGE ASSEMBLY (10 BANDS MATCHING WINNING PARADIGM)
# =============================================================================
def build_front_page(repo_dir: Path) -> PageEngine:
    _verify_story_mapping()
    eng = PageEngine(repo_dir)
    vp = eng.root_vp

    margin = 16
    cw = WIDTH - 2 * margin  # 992 px

    # -------------------------------------------------------------------------
    # 1. TOP NAVY MASTHEAD BAR (y = 0 .. 22)
    # -------------------------------------------------------------------------
    vp.rect(0, 0, WIDTH, 22, fill=NAVY_DARK)
    vp.line(0, 22, WIDTH, 22, CRIMSON, 1.5)
    eng.queue_text("THE WORLD IN ONE DAY", margin, 11, "bold", 11, (255, 255, 255), "lm")
    eng.queue_text(
        "42 STORIES · 10 REGIONS · 13 DRAWN SCENES · 14 SOURCES · 11 FIELDS — ALL FROM SATURDAY 28 NOVEMBER 2026",
        WIDTH - margin,
        11,
        "bold",
        10,
        GOLD,
        "rm",
    )

    # -------------------------------------------------------------------------
    # 2. MONUMENTAL SERIF TITLE + CRIMSON ITALIC DECK (y = 26 .. 110)
    # -------------------------------------------------------------------------
    eng.queue_text("Saturday 28 November 2026", WIDTH / 2.0, 27, "bold", 56, INK, "mt")
    vp.line(margin, 87, WIDTH - margin, 87, RULE_DARK, 1.0)
    eng.queue_text(
        "KMT holds Taipei as warplanes circle · US disables ship off Oman & 162 drones hit Ukraine · 100th Macy's Parade, LAX M5.0 quake",
        WIDTH / 2.0,
        92,
        "italic",
        14,
        CRIMSON,
        "mt",
    )

    # -------------------------------------------------------------------------
    # 3. 10 COLORED REGION PILLS ROW (y = 113 .. 131)
    # -------------------------------------------------------------------------
    pill_pad = 12
    pill_gap = 6
    pill_widths = [eng.measure_text(lbl, "bold", 9) + pill_pad for lbl, _ in REGION_PILLS]
    total_pw = sum(pill_widths) + pill_gap * (len(REGION_PILLS) - 1)
    px = (WIDTH - total_pw) / 2.0
    py = 113
    for (lbl, pcol), pw in zip(REGION_PILLS, pill_widths):
        vp.rrect(px, py, pw, 17, 8.5, fill=pcol)
        eng.queue_text(lbl, px + pw / 2.0, py + 8.6, "bold", 9, (255, 255, 255), "mm")
        px += pw + pill_gap

    # -------------------------------------------------------------------------
    # 4. SATURDAY IN UTC BAR (y = 135 .. 155) — 7 BOLD GOLD TIMESTAMPS
    # -------------------------------------------------------------------------
    vp.rrect(margin, 135, cw, 20, 4, fill=UTC_BAR_BG)
    eng.queue_text("SATURDAY IN UTC", margin + 9, 145, "bold", 10, GOLD, "lm")
    vp.line(margin + 104, 139, margin + 104, 151, (76, 92, 118), 1.0)
    utc_segments = [
        ("UTC+11", " Victoria Coalition win"),
        ("UTC+8", " Taipei KMT holds"),
        ("UTC+4:30", " Kunar blast"),
        ("UTC+4", " Oman ship halted"),
        ("UTC+2", " Ukraine 162 drones"),
        ("UTC-5", " 100th Macy's"),
        ("UTC-8", " LAX M5.0"),
    ]
    ux = float(margin + 111)
    ux_right = float(WIDTH - margin - 9)
    seg_widths = [
        (eng.measure_text(ut, "bold", 10), eng.measure_text(ev, "regular", 10))
        for ut, ev in utc_segments
    ]
    total_seg_w = sum(tw_u + tw_e for tw_u, tw_e in seg_widths)
    utc_gap = max(8.0, (ux_right - ux - total_seg_w) / float(len(utc_segments) - 1))
    for idx_u, ((ut, ev), (tw_u, tw_e)) in enumerate(zip(utc_segments, seg_widths)):
        eng.queue_text(ut, ux, 145, "bold", 10, GOLD, "lm")
        eng.queue_text(ev, ux + tw_u, 145, "regular", 10, (236, 240, 248), "lm")
        ux += tw_u + tw_e
        if idx_u + 1 < len(utc_segments):
            eng.queue_text("·", ux + utc_gap / 2.0, 145, "bold", 10, (164, 178, 202), "mm")
            ux += utc_gap

    # -------------------------------------------------------------------------
    # 5 & 6. 13 STORY CARDS GRID (3 + 5 + 5) + THE DAY IN NUMBERS
    # -------------------------------------------------------------------------
    gap = 8
    # Row 1: 3 hero cards (244 x 202) + THE DAY IN NUMBERS (236 x 202) = 992 px
    r1_y, r1_h = 161, 202
    hero_w = 244
    for i in range(3):
        draw_story_card(eng, PICTURE_CARDS[i], margin + i * (hero_w + gap), r1_y, hero_w, r1_h, is_hero=True)

    # THE DAY IN NUMBERS dark navy panel (24pt numbers, 35.2 pitch, +2px desc baseline)
    num_x = margin + 3 * (hero_w + gap)
    num_w = cw - 3 * (hero_w + gap)  # 236 px
    vp.rrect(num_x + 1.5, r1_y + 2.0, num_w, r1_h, 6, fill=CARD_SHADOW)
    vp.rrect(num_x, r1_y, num_w, r1_h, 6, fill=NAVY_PANEL, outline=(46, 62, 88), width=1.0)
    eng.queue_text("THE DAY IN NUMBERS", num_x + 10, r1_y + 8, "bold", 11, GOLD, "lt")
    vp.line(num_x + 10, r1_y + 22, num_x + num_w - 10, r1_y + 22, (56, 74, 104), 1.0)

    ny = float(r1_y + 25)
    for idx_n, (big_val, v_col, desc) in enumerate(DAY_NUMBERS):
        shown_desc = "drones launched at Ukraine (AP)" if (not eng.use_pil and idx_n == 0) else desc
        eng.queue_text(big_val, num_x + 10, ny - 1, "bold", 24, v_col, "lt")
        eng.queue_text(shown_desc, num_x + 10, ny + 23, "regular", 9, (226, 232, 242), "lt")
        if idx_n + 1 < len(DAY_NUMBERS):
            vp.line(num_x + 10, ny + 34.0, num_x + num_w - 10, ny + 34.0, (44, 60, 88), 0.8)
        ny += 35.2

    # Row 2: Cards 4..8 (5 x 192 x 172)
    r2_y, r2_h = 371, 172
    std_w = 192
    for i in range(5):
        draw_story_card(eng, PICTURE_CARDS[3 + i], margin + i * (std_w + gap), r2_y, std_w, r2_h, is_hero=False)

    # Row 3: Cards 9..13 (5 x 192 x 172)
    r3_y, r3_h = 551, 172
    for i in range(5):
        draw_story_card(eng, PICTURE_CARDS[8 + i], margin + i * (std_w + gap), r3_y, std_w, r3_h, is_hero=False)

    # -------------------------------------------------------------------------
    # 7 & 8. ALSO ON SATURDAY (29 STORIES) + WORLD MAP (y = 731 .. 939)
    # -------------------------------------------------------------------------
    sec_y = 731
    also_w = 684
    map_x = margin + also_w + 12  # 712
    map_w = WIDTH - margin - map_x  # 296

    eng.queue_text(
        "ALSO ON SATURDAY 28 NOVEMBER — 29 MORE STORIES, EACH WITH ITS SOURCE",
        margin,
        sec_y + 1,
        "bold",
        11,
        INK,
        "lt",
    )
    vp.line(margin, sec_y + 15, margin + also_w, sec_y + 15, RULE_DARK, 1.0)

    col_gap_a = 9
    col_w_a = (also_w - 2 * col_gap_a) / 3.0  # 222 px per column
    row_pitch = 18.6
    base_ay = sec_y + 21

    # Crisp vertical column rules between the 3 ALSO columns
    for c_div in (1, 2):
        vx_div = margin + c_div * col_w_a + (c_div - 0.5) * col_gap_a
        vp.line(vx_div, base_ay - 1, vx_div, base_ay + 10 * row_pitch - 4, (194, 184, 168), 0.8)

    for idx_a, (snum, _vid, place, summary, src, bcol) in enumerate(ALSO_STORIES):
        c_idx = idx_a // 10
        r_idx = idx_a % 10
        ax = margin + c_idx * (col_w_a + col_gap_a)
        ay = base_ay + r_idx * row_pitch

        # Colored circular story badge (14..42)
        vp.circle(ax + 7.5, ay + 6.0, 6.8, fill=bcol)
        eng.queue_text(str(snum), ax + 7.5, ay + 6.2, "bold", 8, (255, 255, 255), "mm")

        # Place (bold) + concise summary (regular) + source (muted)
        tx_cur = ax + 17
        place_s = place + " "
        pw_p = eng.measure_text(place_s, "bold", 9)
        eng.queue_text(place_s, tx_cur, ay + 1, "bold", 9, INK, "lt")
        tx_cur += pw_p

        sum_s = summary + " "
        pw_s = eng.measure_text(sum_s, "regular", 9)
        src_disp = f"({src})"
        pw_src = eng.measure_text(src_disp, "regular", 8)

        # Verify single-line fit inside column
        avail = (ax + col_w_a) - tx_cur
        if pw_s + pw_src > avail:
            fit_lines = eng.wrap_lines(summary, max(20.0, avail - pw_src - 3), "regular", 9, 1, f"also[{snum}]")
            sum_s = (fit_lines[0] if fit_lines else summary) + " "
            pw_s = eng.measure_text(sum_s, "regular", 9)

        eng.queue_text(sum_s, tx_cur, ay + 1, "regular", 9, INK_BODY, "lt")
        eng.queue_text(src_disp, tx_cur + pw_s, ay + 2, "regular", 8, INK_MUTED, "lt")

        if r_idx < 9 and idx_a + 1 != len(ALSO_STORIES):
            vp.line(ax + 17, ay + 15.2, ax + col_w_a, ay + 15.2, (186, 176, 158), 0.9)

    draw_world_map_panel(eng, map_x, sec_y, map_w, 208)

    # -------------------------------------------------------------------------
    # 9. DATE CHECK CALLOUT BOX (y = 945 .. 985)
    # -------------------------------------------------------------------------
    dc_y, dc_h = 945, 40
    vp.rrect(margin, dc_y, cw, dc_h, 5, fill=(253, 242, 236), outline=(188, 76, 66), width=1.1)
    vp.rrect(margin + 7, dc_y + 5, 76, 14, 3, fill=CRIMSON)
    eng.queue_text("DATE CHECK", margin + 45, dc_y + 12.2, "bold", 9, (255, 255, 255), "mm")
    eng.queue_text(
        "Every story on this page happened or was reported on Saturday 28 November 2026 (Holodomor Memorial Day, 4th Saturday of Nov).",
        margin + 90,
        dc_y + 7,
        "bold",
        10,
        INK,
        "lt",
    )
    eng.queue_text(
        "Date boundaries:  Macy's Parade delayed 2 days from Thu 26 Nov storm  ·  Black Friday proper was Fri 27 Nov (Sat retail follow-up)  ·  Spain election opens Sun 29 Nov (Sat reflection eve).",
        margin + 8,
        dc_y + 23,
        "regular",
        9,
        INK_BODY,
        "lt",
    )

    # -------------------------------------------------------------------------
    # 10. HOW SURE LEGEND (10px GAP) + 8.5pt 14-SOURCE FOOTNOTE (y = 989 .. 1020)
    # -------------------------------------------------------------------------
    hs_y = 990
    eng.queue_text("HOW SURE:", margin, hs_y + 6, "bold", 9, INK, "lm")
    lx = float(margin + 62)
    legend_items = [
        ("OFFICIAL", "court, agency or aid body record"),
        ("CONFIRMED", "major wire or multi-outlet report"),
        ("REPORTED", "single named outlet dispatch"),
        ("CLAIM", "state or party statement, attributed" if eng.use_pil else "state or party claim"),
    ]
    for bname, bdesc in legend_items:
        b_bg, b_fg = BADGE_STYLES[bname]
        bw = eng.measure_text(bname, "bold", 8) + 10
        vp.rrect(lx, hs_y, bw, 12, 3, fill=b_bg)
        eng.queue_text(bname, lx + bw / 2.0, hs_y + 6.1, "bold", 8, b_fg, "mm")
        lx += bw + 5
        eng.queue_text(bdesc, lx, hs_y + 6, "regular", 9, INK_BODY, "lm")
        lx += eng.measure_text(bdesc, "regular", 9) + 10

    eng.queue_text(
        "Sources (all 14 in v1): AP, Reuters, USGS, ITLOS, ESA, MSF, UKMTO, ABC, Dawn, Japan Times, The Hindu, NDTV, The Hear, Open Chronicle. Original deterministic vector art & map.",
        WIDTH / 2.0,
        1009,
        "regular",
        8.5,
        INK_MUTED,
        "mt",
    )

    if eng.use_pil and eng.truncations:
        raise AssertionError(f"Unexpected PIL text truncations: {eng.truncations}")

    return eng


def main() -> int:
    repo_dir = Path(__file__).resolve().parent
    out_dir_str = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    out_dir = Path(out_dir_str)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"

    eng = build_front_page(repo_dir)
    png_bytes = eng.to_png_bytes()
    if len(png_bytes) > 1048576:
        raise AssertionError(f"PNG output {len(png_bytes)} bytes exceeds 1 MiB limit")

    out_path.write_bytes(png_bytes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
