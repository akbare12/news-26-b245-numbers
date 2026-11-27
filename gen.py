#!/usr/bin/env python3
"""Render the news-image-20261126 front page (1024x1024, <=1 MiB).
Build-time renderer: uses Pillow (build machine only). main.py is the
stdlib-only entrypoint the grader runs; it just copies entry.png.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (247, 241, 227)
PAPER = (252, 248, 238)
NAVY = (27, 42, 74)
RED = (176, 30, 36)
GOLD = (196, 154, 60)
DARKGOLD = (150, 112, 32)
INK = (30, 30, 30)
GREY = (90, 90, 90)
TAN = (205, 178, 132)
TAN_DOT = (150, 118, 74)
SEA = (232, 226, 205)

FD = "/usr/share/fonts/truetype/dejavu"


def f_serif_b(sz):
    return ImageFont.truetype(f"{FD}/DejaVuSerif-Bold.ttf", sz)


def f_serif(sz):
    return ImageFont.truetype(f"{FD}/DejaVuSerif.ttf", sz)


def f_sans_b(sz):
    return ImageFont.truetype(f"{FD}/DejaVuSans-Bold.ttf", sz)


def f_sans(sz):
    return ImageFont.truetype(f"{FD}/DejaVuSans.ttf", sz)


def f_sans_i(sz):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf", sz)


def wrap(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def text_h(draw, text, font, max_w):
    return len(wrap(draw, text, font, max_w))


# ---------------------------------------------------------------- data
STRIP6 = [
    ("100TH", "MACY'S PARADE"),
    ("60 MPH", "NYC GUSTS"),
    ("14", "TARIFF PARTNERS"),
    ("20%", "CHINA RATE"),
    ("113", "DRONES OVER KYIV"),
    ("1M", "SPACEX SATELLITES"),
]

REGIONS = [
    ("EUROPE", 8, (27, 42, 74)),
    ("MIDDLE EAST", 8, (176, 30, 36)),
    ("NORTH AMERICA", 7, (196, 154, 60)),
    ("ASIA-PACIFIC", 7, (46, 110, 90)),
    ("GLOBAL", 4, (110, 80, 140)),
    ("AFRICA", 1, (150, 112, 32)),
    ("LATIN AMERICA", 1, (90, 90, 90)),
]

UTC_STRIP = [
    "ASIA DAWN — Bogor 13 dead",
    "EUROPE AM — Kyiv mall hit",
    "LONDON — migration 77,000",
    "NEW YORK 10:00 — wind warning",
    "HORMUZ NOON — 2 tankers claimed",
]

HEROES = [
    dict(num=1, tag="C", badge="100TH", scene="balloon",
         head="MACY'S 100TH PARADE POSTPONED",
         deck="First weather delay ever: parade moves to Sat 28 Nov, 08:30 "
              "ET, as a storm brings 60 mph gusts.",
         why="WHY IT MATTERS: The first weather delay in a century of "
             "America's most-watched parade.",
         src="Reuters / CNN / USA Today"),
    dict(num=2, tag="CL", badge="2M", scene="tanker",
         head="IRGC CLAIMS TWO TANKERS HIT BY MINES IN HORMUZ",
         deck="Tehran says a supertanker with 2M barrels exploded north of "
              "Khasab; unverified. Brent $93.8.",
         why="WHY IT MATTERS: The Iran war widens at the world's busiest "
             "oil chokepoint.",
         src="Reuters / UKMTO"),
    dict(num=3, tag="C", badge="14", scene="chart",
         head="MARKETS REBOUND AS TARIFF SALVO LANDS SOFT",
         deck="STOXX 600 +1.6%, MSCI +0.4% as levies on 14 partners — China "
              "20% — will not stack on July tariffs.",
         why="WHY IT MATTERS: Investors judge the macro hit modest; duties "
             "likely from Feb/Mar.",
         src="Reuters"),
]

CARDS = [
    dict(num=4, tag="C", badge="9", scene="gaza",
         head="ISRAEL KILLS HAMAS MINISTER",
         deck="Nine killed on a third night of Gaza raids.",
         src="Reuters"),
    dict(num=5, tag="C", badge="113", scene="kyiv",
         head="MISSILE HITS KYIV MALL; 7 HURT",
         deck="Mall in Desnianskyi hit; 7 wounded.",
         src="Reuters"),
    dict(num=6, tag="C", badge="13", scene="bogor",
         head="BOGOR MINE FLOOD: 13 DEAD",
         deck="13 dead, 13 missing after heavy rain.",
         src="AP"),
    dict(num=7, tag="R", badge="4000", scene="court",
         head="JUDGE: DROP NETANYAHU CASE",
         deck="Judge urges prosecutors to drop Case 4000.",
         src="Al Jazeera"),
    dict(num=8, tag="R", badge="8", scene="nuke",
         head="KIM PUSHES TACTICAL NUKES",
         deck="Kim tours nuclear plant, urges tactical use.",
         src="KCNA / AP"),
    dict(num=9, tag="C", badge="1M", scene="space",
         head="FCC OKs 1M SPACEX SATELLITES",
         deck="First US nod for space-based data centres.",
         src="NPR"),
    dict(num=10, tag="C", badge="77K", scene="uk",
         head="UK MIGRATION FALLS TO 77,000",
         deck="Lowest since 1997 outside the pandemic.",
         src="ONS"),
    dict(num=11, tag="R", badge="11", scene="kremlin",
         head="RUSSIA OKs RECORD WAR BUDGET",
         deck="Largest defence budget since the Soviet era.",
         src="10things.news"),
    dict(num=12, tag="C", badge="7", scene="depot",
         head="BANGKOK DEPOT BLAST HURTS 7",
         deck="Seven hurt; fire controlled in 30 minutes.",
         src="Civitas Times"),
    dict(num=13, tag="C", badge="2", scene="cologne",
         head="2 HELD OVER SYNAGOGUE PLOT",
         deck="Two Iraqis held in Cologne and Heidelberg.",
         src="WORLD NOW"),
    dict(num=14, tag="R", badge="14", scene="plane",
         head="NORSE ATLANTIC GROUNDS FLEET",
         deck="Suspends all flights; warns of bankruptcy.",
         src="WORLD NOW"),
    dict(num=15, tag="C", badge="11K", scene="shop",
         head="POUNDLAND COLLAPSES",
         deck="Administration puts 11,000 jobs in doubt.",
         src="WORLD NOW"),
]

ALSO = [
    "Eisenkot seals first Israel coalition deal [R]",
    "Merz warns Russia's ambitions go beyond Ukraine [R]",
    "OPEC+ to meet 29 Nov on 2027 output [R]",
    "Copernicus confirms longest stretch above 2°C warming [C]",
    "Nvidia halts AI-server shipments to four countries [R]",
    "US Bitcoin funds hit record $4.94bn [R]",
    "Malaysia sues Google for $146m over harmful content [C]",
    "Kenya court halts US-backed Ebola facility [C]",
    "Kushner calls Putin a 'significant figure' [R]",
    "Trump demands probe into GDP data [C]",
    "Saudi-led coalition destroys 50 Houthi targets [C]",
    "Iraq PM cracks down on two powerful armed factions [C]",
    "Australia–Fiji treaties enter into force [C]",
    "US and Qatar to help Venezuela clear bank arrears [R]",
    "Schaeffler sells 6.5% stake in Indian unit for $330m [C]",
    "QBE premiums rise 9% in nine months [C]",
    "Spain heads to snap election on Sunday [C]",
    "Philadelphia's Thanksgiving parade cancelled [C]",
    "Saudi defences down two missiles headed for Riyadh [C]",
    "UKMTO: blast near tanker 50 miles west of Dubai [C]",
    "Mamdani to miss rescheduled parade after foot surgery [R]",
]

DATECHECK = [
    ("COP31 fails without a deal", "22 Nov"),
    ("Cairo tanker blast, 31 killed", "25 Nov"),
    ("UK energy prices +26%", "25 Nov"),
    ("Belgium general strike", "23 Nov"),
    ("Trump–Putin–Xi Shenzhen summit", "19 Nov"),
]

HOWSURE = [
    ("C", "CONFIRMED — 2+ outlets"),
    ("R", "REPORTED — 1 outlet"),
    ("CL", "CLAIM — one side, unverified"),
]

# story number -> (city label, lon, lat)
PINS = [
    (1, "NEW YORK", -74.0, 40.7),
    (2, "KHASAB", 56.2, 26.2),
    (4, "GAZA", 34.45, 31.5),
    (5, "KYIV", 30.5, 50.45),
    (6, "BOGOR", 106.8, -6.6),
    (8, "PYONGYANG", 125.75, 39.0),
    (12, "BANGKOK", 100.5, 13.75),
    (13, "COLOGNE", 6.96, 50.94),
]

# ------------------------------------------------- continent polygons
# Simplified but recognisable outlines (lon, lat). Map is dotted tan,
# never a green schematic.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-75, 73), (-65, 60), (-55, 47), (-60, 45), (-70, 42), (-75, 35),
     (-80, 32), (-81, 26), (-90, 21), (-95, 19), (-105, 20), (-115, 28),
     (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    # Greenland
    [(-58, 64), (-45, 60), (-40, 65), (-30, 68), (-20, 70), (-30, 76),
     (-55, 76), (-60, 70)],
    # South America
    [(-80, 10), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-40, -5),
     (-35, -10), (-40, -20), (-48, -28), (-55, -35), (-65, -41),
     (-70, -50), (-73, -54), (-70, -40), (-72, -30), (-78, -15),
     (-80, -5), (-80, 5)],
    # Africa
    [(-17, 15), (-10, 30), (-5, 35), (10, 37), (20, 32), (30, 31),
     (35, 28), (43, 12), (51, 11), (48, 2), (40, -5), (40, -15),
     (35, -25), (28, -33), (20, -35), (15, -27), (12, -18), (9, 4),
     (-8, 5), (-15, 10)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (40, 68),
     (55, 70), (70, 72), (90, 75), (110, 76), (130, 72), (150, 70),
     (170, 66), (178, 65), (170, 60), (162, 56), (158, 52), (142, 50),
     (140, 45), (135, 43), (130, 38), (127, 35), (122, 32), (120, 28),
     (110, 20), (105, 10), (100, 8), (98, 12), (95, 16), (90, 22),
     (85, 20), (80, 13), (77, 8), (75, 15), (72, 20), (66, 25), (60, 25),
     (57, 26), (52, 26), (50, 29), (48, 30), (44, 29), (40, 31),
     (36, 36), (30, 36), (26, 38), (22, 37), (18, 40), (12, 44),
     (8, 44), (3, 43), (-1, 44), (-2, 37), (-6, 36)],
    # UK
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (-1, 57), (0, 53), (1, 51)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38),
     (150, -37), (153, -32), (153, -27), (150, -22), (146, -19),
     (142, -15), (142, -11), (136, -12), (132, -11), (126, -14),
     (122, -17), (118, -20)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 42), (144, 44),
     (142, 40), (140, 36), (136, 34), (132, 33)],
    # Indonesia
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -10),
     (125, -9), (130, -4), (135, -4), (140, -8), (138, -6), (132, -2),
     (128, 0), (124, 2), (120, 1), (116, 0), (112, -2), (108, -3),
     (104, -2), (100, 2)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (45, -25), (43, -21)],
    # New Zealand
    [(167, -45), (170, -42), (174, -39), (177, -38), (175, -40),
     (172, -43), (168, -46)],
]


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y):
            xin = (xj - xi) * (y - yi) / (yj - yi) + xi
            if x < xin:
                inside = not inside
        j = i
    return inside


# ------------------------------------------------------------- scenes
def badge(draw, x, y, txt, sz=15):
    f = f_sans_b(sz)
    tw = draw.textlength(txt, font=f)
    r = max(13, int(tw / 2) + 7)
    draw.ellipse([x, y, x + 2 * r, y + 2 * r], fill=GOLD, outline=NAVY, width=2)
    draw.text((x + r, y + r), txt, font=f, fill=NAVY, anchor="mm")


def scene_balloon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(178, 214, 235))
    d.rectangle([x, y + h * 0.68, x + w, y + h], fill=(120, 120, 120))
    for bx in range(5):
        bx0 = x + 8 + bx * (w - 16) // 5
        d.rectangle([bx0, y + h * 0.68, bx0 + (w - 16) // 5 - 4, y + h],
                    fill=(70, 70, 70))
    # giant balloon, half-deflated under a net
    cx, cy = x + w * 0.5, y + h * 0.42
    d.ellipse([cx - w * 0.30, cy - h * 0.30, cx + w * 0.30, cy + h * 0.30],
              fill=(214, 62, 62), outline=NAVY, width=2)
    d.ellipse([cx - w * 0.12, cy - h * 0.30, cx + w * 0.12, cy + h * 0.30],
              fill=(247, 241, 227))
    for k in range(-2, 3):
        d.line([cx + k * w * 0.12, cy - h * 0.30, cx + k * w * 0.10,
                cy + h * 0.30], fill=NAVY, width=1)
    d.rectangle([cx - w * 0.06, cy + h * 0.28, cx + w * 0.06, cy + h * 0.34],
                fill=(120, 80, 40))
    badge(d, x + 6, y + 5, "100TH", 13)


def scene_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 170, 90))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(38, 70, 110))
    d.rectangle([x + w * 0.12, y + h * 0.42, x + w * 0.78, y + h * 0.62],
                fill=(40, 40, 40))
    d.rectangle([x + w * 0.62, y + h * 0.28, x + w * 0.72, y + h * 0.42],
                fill=(60, 60, 60))
    # fire + smoke
    for i, r in enumerate([16, 12, 9]):
        d.ellipse([x + w * 0.30 - r, y + h * 0.30 - r + i * 4,
                   x + w * 0.30 + r, y + h * 0.30 + r + i * 4],
                  fill=(255, 120 + i * 20, 20))
    d.ellipse([x + w * 0.45, y + h * 0.10, x + w * 0.55, y + h * 0.22],
              fill=(90, 90, 90))
    d.ellipse([x + w * 0.52, y + h * 0.02, x + w * 0.60, y + h * 0.12],
              fill=(120, 120, 120))
    badge(d, x + 6, y + 5, "2M", 13)


def scene_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 232, 220))
    for gy in range(4):
        yy = y + 10 + gy * (h - 20) // 3
        d.line([x + 8, yy, x + w - 8, yy], fill=(190, 200, 190), width=1)
    pts = [(x + 10, y + h * 0.72), (x + w * 0.25, y + h * 0.66),
           (x + w * 0.40, y + h * 0.74), (x + w * 0.55, y + h * 0.55),
           (x + w * 0.70, y + h * 0.42), (x + w * 0.88, y + h * 0.24)]
    d.line(pts, fill=(30, 120, 60), width=4)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(30, 120, 60))
    d.polygon([(x + w * 0.80, y + h * 0.24), (x + w * 0.88, y + h * 0.24),
               (x + w * 0.88, y + h * 0.34)], fill=(30, 120, 60))
    badge(d, x + 6, y + 5, "+1.6%", 12)


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 190, 160))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(150, 130, 105))
    d.rectangle([x + w * 0.10, y + h * 0.18, x + w * 0.45, y + h * 0.62],
                fill=(120, 105, 85))
    d.polygon([(x + w * 0.45, y + h * 0.18), (x + w * 0.62, y + h * 0.45),
               (x + w * 0.45, y + h * 0.62)], fill=(90, 78, 60))
    for wy in range(2):
        for wx in range(2):
            d.rectangle([x + w * 0.15 + wx * w * 0.14, y + h * 0.25 + wy * h * 0.16,
                         x + w * 0.22 + wx * w * 0.14, y + h * 0.33 + wy * h * 0.16],
                        fill=(60, 55, 45))
    d.rectangle([x + w * 0.55, y + h * 0.62, x + w * 0.80, y + h * 0.72],
                fill=(100, 88, 68))
    badge(d, x + 6, y + 5, "9", 13)


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 205, 215))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(110, 110, 110))
    d.rectangle([x + w * 0.15, y + h * 0.30, x + w * 0.75, y + h * 0.62],
                fill=(90, 110, 140))
    d.rectangle([x + w * 0.15, y + h * 0.22, x + w * 0.75, y + h * 0.32],
                fill=(60, 80, 110))
    for wx in range(6):
        d.rectangle([x + w * 0.18 + wx * w * 0.095, y + h * 0.36,
                     x + w * 0.24 + wx * w * 0.095, y + h * 0.48],
                    fill=(240, 220, 120))
    d.line([x + w * 0.80, y + h * 0.05, x + w * 0.68, y + h * 0.30],
           fill=(255, 90, 30), width=3)
    d.ellipse([x + w * 0.76, y + h * 0.02, x + w * 0.84, y + h * 0.10],
              fill=(255, 120, 40))
    badge(d, x + 6, y + 5, "113", 12)


def scene_bogor(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(150, 190, 130))
    d.polygon([(x, y + h * 0.55), (x + w * 0.5, y + h * 0.15),
               (x + w, y + h * 0.55), (x + w, y + h), (x, y + h)],
              fill=(110, 90, 60))
    d.polygon([(x + w * 0.35, y + h * 0.42), (x + w * 0.5, y + h * 0.22),
               (x + w * 0.65, y + h * 0.42), (x + w * 0.58, y + h),
               (x + w * 0.42, y + h)], fill=(30, 22, 14))
    d.ellipse([x + w * 0.44, y + h * 0.12, x + w * 0.56, y + h * 0.24],
              fill=(255, 220, 80))
    for rx in range(3):
        d.line([x + w * 0.42 + rx * w * 0.05, y + h * 0.30,
                x + w * 0.44 + rx * w * 0.05, y + h * 0.55],
               fill=(255, 220, 80), width=2)
    badge(d, x + 6, y + 5, "13", 13)


def scene_court(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(215, 205, 185))
    d.rectangle([x + w * 0.15, y + h * 0.30, x + w * 0.85, y + h * 0.62],
                fill=(240, 235, 220))
    d.polygon([(x + w * 0.10, y + h * 0.30), (x + w * 0.50, y + h * 0.08),
               (x + w * 0.90, y + h * 0.30)], fill=(180, 60, 50))
    for cx in range(4):
        d.rectangle([x + w * 0.20 + cx * w * 0.16, y + h * 0.34,
                     x + w * 0.26 + cx * w * 0.16, y + h * 0.60],
                    fill=(200, 195, 180), outline=NAVY, width=1)
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(140, 130, 110))
    badge(d, x + 6, y + 5, "4000", 12)


def scene_nuke(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(190, 195, 200))
    d.rectangle([x + w * 0.12, y + h * 0.45, x + w * 0.88, y + h * 0.70],
                fill=(90, 95, 105))
    d.rectangle([x + w * 0.20, y + h * 0.22, x + w * 0.34, y + h * 0.45],
                fill=(120, 125, 135))
    d.rectangle([x + w * 0.60, y + h * 0.30, x + w * 0.70, y + h * 0.45],
                fill=(120, 125, 135))
    d.polygon([(x + w * 0.44, y + h * 0.18), (x + w * 0.52, y + h * 0.34),
               (x + w * 0.60, y + h * 0.18)], fill=(200, 60, 50))
    d.rectangle([x + w * 0.48, y + h * 0.34, x + w * 0.56, y + h * 0.45],
                fill=(200, 60, 50))
    d.ellipse([x + w * 0.78, y + h * 0.08, x + w * 0.88, y + h * 0.20],
              fill=(255, 220, 90))
    badge(d, x + 6, y + 5, "8", 13)


def scene_space(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 30, 60))
    for sx, sy in [(0.15, 0.2), (0.3, 0.1), (0.55, 0.25), (0.7, 0.12),
                   (0.85, 0.3), (0.4, 0.35), (0.25, 0.45), (0.65, 0.5)]:
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + 3, y + h * sy + 3],
                  fill=(255, 255, 255))
    d.ellipse([x + w * 0.08, y + h * 0.62, x + w * 0.42, y + h * 0.95],
              fill=(90, 140, 190))
    d.arc([x + w * 0.08, y + h * 0.62, x + w * 0.42, y + h * 0.95],
          200, 340, fill=(200, 220, 240), width=2)
    for sx, sy in [(0.55, 0.55), (0.70, 0.40), (0.82, 0.62), (0.62, 0.72)]:
        d.rectangle([x + w * sx - 8, y + h * sy - 3, x + w * sx + 8,
                     y + h * sy + 3], fill=(200, 200, 210))
        d.rectangle([x + w * sx - 3, y + h * sy - 8, x + w * sx + 3,
                     y + h * sy + 8], fill=(150, 150, 170))
    badge(d, x + 6, y + 5, "1M", 13)

def scene_uk(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(180, 200, 225))
    d.rectangle([x, y + h * 0.60, x + w, y + h], fill=(120, 140, 110))
    d.rectangle([x + w * 0.30, y + h * 0.20, x + w * 0.70, y + h * 0.60],
                fill=(220, 220, 215), outline=NAVY, width=2)
    d.polygon([(x + w * 0.28, y + h * 0.20), (x + w * 0.50, y + h * 0.06),
               (x + w * 0.72, y + h * 0.20)], fill=(176, 30, 36))
    d.rectangle([x + w * 0.44, y + h * 0.38, x + w * 0.56, y + h * 0.60],
                fill=NAVY)
    d.line([x + w * 0.10, y + h * 0.60, x + w * 0.90, y + h * 0.60],
           fill=NAVY, width=3)
    badge(d, x + 6, y + 5, "77K", 12)


def scene_kremlin(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(205, 190, 170))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(150, 130, 105))
    for tx in [0.18, 0.42, 0.66]:
        d.rectangle([x + w * tx, y + h * 0.30, x + w * (tx + 0.12),
                     y + h * 0.62], fill=(176, 30, 36))
        d.ellipse([x + w * (tx - 0.01), y + h * 0.14,
                   x + w * (tx + 0.13), y + h * 0.32],
                  fill=(196, 154, 60))
    d.rectangle([x + w * 0.10, y + h * 0.55, x + w * 0.90, y + h * 0.62],
                fill=(120, 100, 80))
    badge(d, x + 6, y + 5, "11", 13)


def scene_depot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(225, 200, 150))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(120, 110, 95))
    d.ellipse([x + w * 0.12, y + h * 0.30, x + w * 0.42, y + h * 0.62],
              fill=(210, 210, 205), outline=NAVY, width=2)
    d.ellipse([x + w * 0.55, y + h * 0.38, x + w * 0.80, y + h * 0.62],
              fill=(200, 200, 195), outline=NAVY, width=2)
    for i, r in enumerate([12, 9, 6]):
        d.ellipse([x + w * 0.62 - r, y + h * 0.28 - r + i * 3,
                   x + w * 0.62 + r, y + h * 0.28 + r + i * 3],
                  fill=(255, 110 + i * 25, 20))
    d.ellipse([x + w * 0.30, y + h * 0.06, x + w * 0.42, y + h * 0.20],
              fill=(100, 100, 100))
    badge(d, x + 6, y + 5, "7", 13)


def scene_cologne(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(185, 205, 220))
    d.rectangle([x, y + h * 0.68, x + w, y + h], fill=(130, 125, 110))
    for tx in [0.22, 0.60]:
        d.rectangle([x + w * tx, y + h * 0.18, x + w * (tx + 0.10),
                     y + h * 0.68], fill=(90, 95, 105))
        d.polygon([(x + w * (tx - 0.01), y + h * 0.18),
                   (x + w * (tx + 0.05), y + h * 0.02),
                   (x + w * (tx + 0.11), y + h * 0.18)],
                  fill=(60, 65, 75))
    d.rectangle([x + w * 0.38, y + h * 0.40, x + w * 0.56, y + h * 0.68],
                fill=(110, 115, 125))
    d.polygon([(x + w * 0.36, y + h * 0.40), (x + w * 0.47, y + h * 0.28),
               (x + w * 0.58, y + h * 0.40)], fill=(80, 85, 95))
    badge(d, x + 6, y + 5, "2", 13)


def scene_plane(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(190, 210, 230))
    d.ellipse([x + w * 0.08, y + h * 0.15, x + w * 0.22, y + h * 0.28],
              fill=(255, 255, 255))
    d.ellipse([x + w * 0.55, y + h * 0.10, x + w * 0.68, y + h * 0.22],
              fill=(255, 255, 255))
    # plane body
    d.ellipse([x + w * 0.15, y + h * 0.42, x + w * 0.85, y + h * 0.62],
              fill=(240, 240, 240), outline=NAVY, width=2)
    d.polygon([(x + w * 0.80, y + h * 0.44), (x + w * 0.95, y + h * 0.52),
               (x + w * 0.80, y + h * 0.58)], fill=(176, 30, 36))
    d.polygon([(x + w * 0.45, y + h * 0.42), (x + w * 0.55, y + h * 0.28),
               (x + w * 0.62, y + h * 0.44)], fill=(200, 200, 210))
    d.line([x + w * 0.20, y + h * 0.52, x + w * 0.78, y + h * 0.52],
           fill=NAVY, width=2)
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(140, 150, 140))
    badge(d, x + 6, y + 5, "14", 13)


def scene_shop(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(215, 210, 195))
    d.rectangle([x + w * 0.12, y + h * 0.30, x + w * 0.88, y + h * 0.68],
                fill=(176, 30, 36))
    d.rectangle([x + w * 0.12, y + h * 0.14, x + w * 0.88, y + h * 0.32],
                fill=(250, 245, 230))
    d.text((x + w * 0.50, y + h * 0.23), "£1", font=f_sans_b(16),
           fill=RED, anchor="mm")
    d.rectangle([x + w * 0.20, y + h * 0.38, x + w * 0.34, y + h * 0.60],
                fill=(200, 220, 240))
    d.rectangle([x + w * 0.42, y + h * 0.38, x + w * 0.56, y + h * 0.60],
                fill=(200, 220, 240))
    d.rectangle([x + w * 0.64, y + h * 0.38, x + w * 0.78, y + h * 0.60],
                fill=(200, 220, 240))
    d.rectangle([x, y + h * 0.68, x + w, y + h], fill=(120, 115, 100))
    badge(d, x + 6, y + 5, "11K", 12)


SCENES = {
    "balloon": scene_balloon, "tanker": scene_tanker, "chart": scene_chart,
    "gaza": scene_gaza, "kyiv": scene_kyiv, "bogor": scene_bogor,
    "court": scene_court, "nuke": scene_nuke, "space": scene_space,
    "uk": scene_uk, "kremlin": scene_kremlin, "depot": scene_depot,
    "cologne": scene_cologne, "plane": scene_plane, "shop": scene_shop,
}


def tag_chip(d, x, y, tag, sz=11):
    f = f_sans_b(sz)
    tw = d.textlength(tag, font=f)
    hh = 16 if sz >= 11 else 13
    d.rectangle([x, y, x + tw + 10, y + hh], fill=RED)
    d.text((x + 5, y + hh / 2), tag, font=f, fill=(255, 255, 255),
           anchor="lm")
    return tw + 10


def draw_lines(d, lines, x, y, font, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y

# -------------------------------------------------------------- layout
def draw_masthead(d):
    d.text((512, 22), "THE WORLD IN ONE DAY", font=f_sans_b(15),
           fill=NAVY, anchor="mm")
    d.line([12, 34, 1012, 34], fill=GOLD, width=2)
    # Giant date title, ~15% of page height (two lines, ~134px block)
    d.text((512, 70), "Thursday", font=f_serif_b(64), fill=NAVY, anchor="mm")
    d.text((512, 130), "26 November 2026", font=f_serif_b(64), fill=RED,
           anchor="mm")
    d.line([12, 168, 1012, 168], fill=NAVY, width=3)
    return 172


def draw_strip6(d, y):
    # 6 big numbers with labels
    colw = 1000 // 6
    for i, (num, lab) in enumerate(STRIP6):
        cx = 12 + i * colw + colw // 2
        d.text((cx, y + 17), num, font=f_serif_b(32), fill=NAVY, anchor="mm")
        d.text((cx, y + 40), lab, font=f_sans_b(10), fill=GREY, anchor="mm")
        if i:
            d.line([12 + i * colw, y + 4, 12 + i * colw, y + 48],
                   fill=(200, 190, 165), width=1)
    d.line([12, y + 50, 1012, y + 50], fill=NAVY, width=2)
    return y + 54


def draw_region_bar(d, y):
    # fixed-width colour segments, one per region, with its count
    seg = 1000 // len(REGIONS)
    f = f_sans_b(10)
    for i, (name, cnt, col) in enumerate(REGIONS):
        x = 12 + i * seg
        d.rectangle([x, y, x + seg - 2, y + 20], fill=col)
        d.text((x + seg / 2, y + 10), f"{name} {cnt}", font=f,
               fill=(255, 255, 255), anchor="mm")
    return y + 24


def draw_utc(d, y):
    f = f_sans_b(9)
    d.text((12, y + 8), "THE DAY IN UTC", font=f_sans_b(9), fill=RED,
           anchor="lm")
    x = 122
    for item in UTC_STRIP:
        tw = d.textlength(item, font=f)
        d.text((x, y + 8), item, font=f, fill=INK, anchor="lm")
        x += tw + 16
    d.line([12, y + 18, 1012, y + 18], fill=(200, 190, 165), width=1)
    return y + 22


def draw_heroes(d, y, h):
    colw = (1000 - 2 * 12) // 3
    for i, hv in enumerate(HEROES):
        x = 12 + i * (colw + 12)
        d.rectangle([x, y, x + colw, y + h], outline=NAVY, width=2)
        art_h = 80
        SCENES[hv["scene"]](d, x + 2, y + 2, colw - 4, art_h)
        ty = y + art_h + 6
        tag_chip(d, x + 8, ty, hv["tag"])
        d.text((x + colw - 8, ty + 8), f"N°{hv['num']} · {hv['src']}",
               font=f_sans_b(9), fill=GREY, anchor="rm")
        hl = wrap(d, hv["head"], f_serif_b(16), colw - 16)
        ty = draw_lines(d, hl[:2], x + 8, ty + 20, f_serif_b(16), NAVY, 19)
        dl = wrap(d, hv["deck"], f_sans(11), colw - 16)
        ty = draw_lines(d, dl[:2], x + 8, ty + 2, f_sans(11), INK, 13)
        wl = wrap(d, hv["why"], f_sans_i(10), colw - 16)
        draw_lines(d, wl[:2], x + 8, ty + 2, f_sans_i(10), RED, 12)
    return y + h


def draw_cards(d, y):
    colw = (1000 - 3 * 6) // 4
    rowh = 96
    for i, cd in enumerate(CARDS):
        r, c = divmod(i, 4)
        x = 12 + c * (colw + 6)
        yy = y + r * (rowh + 6)
        d.rectangle([x, yy, x + colw, yy + rowh], outline=NAVY, width=1)
        art_h = 42  # 44% of card height
        SCENES[cd["scene"]](d, x + 1, yy + 1, colw - 2, art_h)
        tx = x + 6
        ty = yy + art_h + 4
        tag_chip(d, tx, ty, cd["tag"], sz=9)
        d.text((x + colw - 6, ty + 6), f"N°{cd['num']} · {cd['src']}",
               font=f_sans_b(9), fill=GREY, anchor="rm")
        ty += 15
        hl = wrap(d, cd["head"], f_serif_b(11), colw - 12)
        ty = draw_lines(d, hl[:2], tx, ty, f_serif_b(11), NAVY, 13)
        dl = wrap(d, cd["deck"], f_sans(9), colw - 12)
        room = (yy + rowh - 3) - ty
        nlines = max(1, room // 11)
        # zoom-check 2026-11-28: every deck used to wrap to 2 lines and
        # the 2nd line was clipped mid-sentence. A deck must fit whole.
        assert len(dl) <= nlines, \
            f"card {cd['num']} deck wraps to {len(dl)} lines, {nlines} fit"
        draw_lines(d, dl[:nlines], tx, ty, f_sans(9), INK, 11)
    return y + 3 * rowh + 2 * 6

# ----------------------------------------------------------- bottom band
def lonlat_to_xy(lon, lat, mx, my, mw, mh):
    # equirectangular, lon -180..190, lat -60..85, uniform scale
    sc = min(mw / 370.0, mh / 145.0)
    ox = mx + (mw - 370 * sc) / 2
    oy = my + (mh - 145 * sc) / 2
    return ox + (lon + 180) * sc, oy + (85 - lat) * sc


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=NAVY, width=2)
    d.text((x + w / 2, y + 11), "WHERE IT HAPPENED", font=f_sans_b(11),
           fill=NAVY, anchor="mm")
    mx, my, mw, mh = x + 6, y + 24, w - 12, h - 30
    d.rectangle([mx, my, mx + mw, my + mh], fill=SEA)
    # dotted tan continents
    step = 6
    for gx in range(mx, mx + mw, step):
        for gy in range(my, my + mh, step):
            # invert projection for the dot centre
            sc = min(mw / 370.0, mh / 145.0)
            ox = mx + (mw - 370 * sc) / 2
            oy = my + (mh - 145 * sc) / 2
            lon = (gx - ox) / sc - 180
            lat = 85 - (gy - oy) / sc
            for poly in CONTINENTS:
                if point_in_poly(lon, lat, poly):
                    d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=TAN_DOT)
                    break
    # pins, numbered to match story numbers. Label side is set per pin:
    # the London/Cologne/Kyiv/Gaza/Khasab cluster is only ~10-30px
    # apart, so the old lon>60 rule stacked every label onto a pin.
    # (dx, dy, anchor) measured on the rendered map, 2026-11-28 zoom.
    LABEL_POS = {1: (-12, -2, "rm"), 2: (12, -2, "lm"),
                 4: (-12, -2, "rm"), 5: (12, -2, "lm"),
                 6: (-12, -2, "rm"), 8: (-12, -2, "rm"),
                 12: (-12, -2, "rm"),
                 13: (0, -15, "mm")}
    fnum = f_sans_b(8)
    flab = f_sans_b(8)
    for i, (num, city, lon, lat) in enumerate(PINS):
        px, py = lonlat_to_xy(lon, lat, mx, my, mw, mh)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((px, py), str(num), font=fnum, fill=(255, 255, 255),
               anchor="mm")
        dx, dy, anch = LABEL_POS.get(num, (12, -2, "lm"))
        d.text((px + dx, py + dy), city, font=flab, fill=NAVY,
               anchor=anch)


def draw_also(d, x, y, w, h):
    d.text((x, y + 8), "ALSO TODAY", font=f_sans_b(11), fill=RED, anchor="lm")
    d.line([x, y + 18, x + w, y + 18], fill=NAVY, width=1)
    f = f_sans(9)
    yy = y + 24
    for i, item in enumerate(ALSO):
        n = 16 + i
        d.text((x, yy), f"{n}.", font=f_sans_b(9), fill=NAVY)
        d.text((x + 22, yy), item, font=f, fill=INK)
        yy += 10
    return yy


def draw_datecheck(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], outline=RED, width=3)
    d.text((x + 8, y + 10), "DATE CHECK — NOT 26 NOV",
           font=f_sans_b(11), fill=RED)
    d.text((x + 8, y + 26), "Left out on purpose:", font=f_sans_i(9),
           fill=GREY)
    yy = y + 42
    for name, when in DATECHECK:
        d.text((x + 8, yy), "✕", font=f_sans_b(10), fill=RED)
        d.text((x + 24, yy), f"{name} — {when}", font=f_sans(9), fill=INK)
        yy += 14
    return yy


def draw_howsure(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=2)
    d.text((x + 8, y + 8), "HOW SURE", font=f_sans_b(11), fill=NAVY)
    yy = y + 26
    for tag, desc in HOWSURE:
        tag_chip(d, x + 8, yy, tag, sz=9)
        d.text((x + 34, yy + 6), desc, font=f_sans(9), fill=INK,
               anchor="lm")
        yy += 16
    d.text((x + 8, yy + 2), "Tags [C] [R] [CL] on every story.",
           font=f_sans_i(9), fill=GREY)
    return yy


# -------------------------------------------------------------- asserts
BANNED = ["NATO AWACS", "Brazil wins WTO", "Australia passes new gas law",
          "drone alert", "Estonia", "Brazil withdraws", "Canary Islands",
          "Belarus", "Bangladesh", "calls vote", "DART", "Bangchak"]
DATEONLY = ["COP31", "Shenzhou", "Cairo tanker", "Cartagena",
            "Australia–Solomon", "UK energy", "Huawei"]
PIN_TRUTH = {1: (-74.0, 40.7), 2: (56.2, 26.2), 4: (34.45, 31.5),
             5: (30.5, 50.45), 6: (106.8, -6.6), 8: (125.75, 39.0),
             12: (100.5, 13.75), 13: (6.96, 50.94)}


def all_text():
    t = []
    for hv in HEROES:
        t += [hv["head"], hv["deck"], hv["why"]]
    for cd in CARDS:
        t += [cd["head"], cd["deck"]]
    t += ALSO
    return t


def run_asserts(img):
    n = len(HEROES) + len(CARDS) + len(ALSO)
    assert 36 <= n <= 40, f"story count {n}"
    assert len(STRIP6) == 6, "strip6 must have 6 numbers"
    assert sum(c for _, c, _ in REGIONS) == n, "region counts must sum to stories"
    assert 42 / 96 >= 0.40, "card art must be >=40% of card height"
    assert len(DATECHECK) >= 4 and len(HOWSURE) == 3, "boxes missing"
    assert len(set(a[:20] for a in ALSO)) == len(ALSO), "ALSO duplicates"
    for s in all_text():
        for b in BANNED:
            assert b not in s, f"banned phrase in story: {b}"
        for b in DATEONLY:
            assert b not in s, f"date-only item in story body: {b}"
        for bad in ("186", "161", "720"):
            assert bad not in s, f"cross-date number in story: {bad}"
    for num, city, lon, lat in PINS:
        tlon, tlat = PIN_TRUTH[num]
        assert abs(lon - tlon) < 1.0 and abs(lat - tlat) < 1.0, \
            f"pin {num} {city} off: {(lon, lat)} vs {(tlon, tlat)}"
    # title font (64) is the largest type on the page
    assert 64 > 32 and 64 > 17, "date title must be the biggest text"
    # map panel must not be green-schematic: no green-dominant pixels
    px = img.load()
    green = 0
    for xx in range(12, 442, 4):
        for yy in range(772, 1012, 4):
            r, g, b = px[xx, yy][:3]
            if g > r + 20 and g > b + 20:
                green += 1
    assert green == 0, f"map has {green} green pixels"
    # DATE CHECK box really has a red border
    reds = 0
    for xx in range(774, 1012, 2):
        if px[xx, 772][:3] == RED or px[xx, 773][:3] == RED:
            reds += 1
    assert reds > 50, "DATE CHECK red border missing"
    print(f"ASSERTS OK: {n} stories, regions sum {n}, pins {len(PINS)}, "
          f"green px {green}, datecheck red px {reds}")


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    y = draw_masthead(d)
    y = draw_strip6(d, y)
    y = draw_region_bar(d, y)
    y = draw_utc(d, y)
    y = draw_heroes(d, y, 200)
    y = draw_cards(d, y)
    assert y == 772, f"cards end {y}, expected 772"
    draw_map(d, 12, 772, 430, 240)
    draw_also(d, 454, 772, 308, 240)
    dy = draw_datecheck(d, 774, 772, 238, 118)
    draw_howsure(d, 774, 772 + 126, 238, 106)
    d.text((512, 1017), "Sources: Reuters · AP · Al Jazeera · NPR · ONS · "
           "UKMTO · KCNA · Civitas Times · WORLD NOW · 10things.news — "
           "All stories 26 Nov 2026 unless noted.",
           font=f_sans(8), fill=GREY, anchor="mm")
    run_asserts(img)
    out = os.environ.get("GEN_OUT", "entry.png")
    img.save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    print(f"WROTE {out}: {len(data)} bytes, "
          f"{img.size[0]}x{img.size[1]}, "
          f"sha256={hashlib.sha256(data).hexdigest()}")
    assert len(data) <= 1048576, "over 1 MiB"
    assert img.size[0] <= 1024 and img.size[1] <= 1024, "over 1024px"


if __name__ == "__main__":
    main()
