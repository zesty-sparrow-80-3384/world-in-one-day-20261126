#!/usr/bin/env python3
"""Draw the 26 November 2026 world-news front page (1024x1024 PNG).

Hand-typed in this build session. Renders a newspaper front page with a
masthead, one lead story, six grid stories and a two-item bottom strip,
using only Pillow and the DejaVu fonts on this machine. Deterministic:
same inputs, same bytes.
"""

import hashlib
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

PAGE = 1024
MARGIN = 28

PAPER = (245, 240, 230)
INK = (25, 25, 25)
NAVY = (21, 34, 56)
NAVY_PANEL = (29, 47, 77)
GOLD = (201, 162, 39)
RED = (166, 30, 30)
CARD = (255, 255, 255)
CARD_EDGE = (221, 213, 195)
MUTED = (90, 86, 76)
ORANGE = (214, 110, 20)
STEEL = (70, 90, 120)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


FONTS = {
    "masthead": font(SERIF_B, 60),
    "dateline": font(SANS_B, 25),
    "kicker": font(SANS_B, 21),
    "lead_head": font(SANS_B, 38),
    "lead_deck": font(SANS, 24),
    "tag": font(SANS_B, 19),
    "card_head": font(SANS_B, 28),
    "card_deck": font(SANS, 22),
    "strip_tag": font(SANS_B, 17),
    "strip_head": font(SANS_B, 23),
    "footer": font(SANS, 18),
}

LEAD = {
    "tag": "GULF ESCALATION \u00b7 KUWAIT",
    "head": "Iranian drone strike kills two Italian technicians",
    "deck": (
        "Tehran denies any role as Kuwait shuts its airspace and flights "
        "divert; fears of a wider Gulf war grow."
    ),
}

GRID = [
    {
        "tag": "STRAIT OF HORMUZ",
        "color": (140, 29, 24),
        "head": "Two tankers hit mines, catch fire",
        "deck": "Blasts near Khasab rattle Gulf shipping.",
        "icon": "ship",
    },
    {
        "tag": "UKRAINE",
        "color": (31, 78, 121),
        "head": "Missiles hit Kyiv mall; 7 hurt",
        "deck": "Zelensky warns a new mass strike is coming.",
        "icon": "missile",
    },
    {
        "tag": "GAZA",
        "color": (122, 90, 18),
        "head": "Israeli strikes kill 9 in Gaza",
        "deck": "Israel vows to displace a million more.",
        "icon": "building",
    },
    {
        "tag": "CAIRO",
        "color": (138, 75, 8),
        "head": "Tanker fire kills 31 on ring road",
        "deck": "Fuel truck overturns; 21 hurt, cars charred.",
        "icon": "truck",
    },
    {
        "tag": "UNITED STATES",
        "color": (30, 92, 51),
        "head": "Storm cuts power for 1m homes",
        "deck": "100th Macy's parade postponed to Saturday.",
        "icon": "storm",
    },
    {
        "tag": "EUROPE",
        "color": (46, 74, 122),
        "head": "EU budget talks end a day early",
        "deck": "No deal on \u20ac1.6tn budget or Ukraine loan.",
        "icon": "stars",
    },
]

STRIP = [
    {
        "tag": "EUROPE \u00b7 ECB",
        "color": (46, 74, 122),
        "head": "De Cos chosen as next ECB chief",
        "icon": "bank",
    },
    {
        "tag": "NORTH KOREA",
        "color": (91, 35, 51),
        "head": "Kim orders wider tactical nuclear deployment",
        "icon": "missile",
    },
]


def wrap(draw, text, fnt, width):
    lines = []
    current = ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def spin(px, py, cx, cy, degrees):
    rad = math.radians(degrees)
    dx, dy = px - cx, py - cy
    return (
        cx + dx * math.cos(rad) - dy * math.sin(rad),
        cy + dx * math.sin(rad) + dy * math.cos(rad),
    )


def burst(d, cx, cy, outer, inner, fill, spikes=12):
    pts = []
    for i in range(spikes * 2):
        r = outer if i % 2 == 0 else inner
        a = math.pi * i / spikes - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill)
    d.ellipse([cx - inner * 0.45, cy - inner * 0.45,
               cx + inner * 0.45, cy + inner * 0.45], fill=(255, 214, 90))


def flame(d, cx, cy, s, core=(255, 196, 66), edge=(214, 110, 20)):
    pts = [
        (cx, cy - s),
        (cx + s * 0.42, cy - s * 0.35),
        (cx + s * 0.55, cy + s * 0.10),
        (cx + s * 0.30, cy + s * 0.55),
        (cx + s * 0.12, cy + s * 0.72),
        (cx - s * 0.12, cy + s * 0.72),
        (cx - s * 0.30, cy + s * 0.55),
        (cx - s * 0.55, cy + s * 0.10),
        (cx - s * 0.42, cy - s * 0.35),
    ]
    d.polygon(pts, fill=edge)
    d.ellipse([cx - s * 0.20, cy - s * 0.05, cx + s * 0.20, cy + s * 0.55],
              fill=core)


def drone(d, cx, cy, s, body=(245, 240, 230), rotor=(201, 162, 39)):
    arm = s * 0.62
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        ex, ey = cx + sx * arm, cy + sy * arm * 0.55
        d.line([cx, cy, ex, ey], fill=body, width=max(3, int(s * 0.06)))
        d.ellipse([ex - s * 0.16, ey - s * 0.07, ex + s * 0.16, ey + s * 0.07],
                  outline=rotor, width=max(2, int(s * 0.04)))
    d.ellipse([cx - s * 0.22, cy - s * 0.16, cx + s * 0.22, cy + s * 0.16],
              fill=body)
    d.ellipse([cx - s * 0.07, cy - s * 0.05, cx + s * 0.07, cy + s * 0.05],
              fill=rotor)


def ship(d, cx, cy, s):
    hull = [
        (cx - s * 0.55, cy + s * 0.05),
        (cx + s * 0.55, cy + s * 0.05),
        (cx + s * 0.38, cy + s * 0.38),
        (cx - s * 0.38, cy + s * 0.38),
    ]
    d.polygon(hull, fill=NAVY)
    d.rectangle([cx - s * 0.42, cy - s * 0.28, cx - s * 0.10, cy + s * 0.05],
                fill=(150, 60, 40))
    d.rectangle([cx - s * 0.05, cy - s * 0.28, cx + s * 0.27, cy + s * 0.05],
                fill=(60, 110, 70))
    d.rectangle([cx + s * 0.32, cy - s * 0.28, cx + s * 0.48, cy + s * 0.05],
                fill=(200, 170, 60))
    d.line([cx - s * 0.62, cy + s * 0.48, cx + s * 0.62, cy + s * 0.48],
           fill=STEEL, width=max(2, int(s * 0.05)))
    flame(d, cx + s * 0.10, cy - s * 0.55, s * 0.34)


def missile(d, cx, cy, s, tilt=-38):
    tip = spin(cx, cy - s * 0.55, cx, cy, tilt)
    base_l = spin(cx - s * 0.14, cy + s * 0.42, cx, cy, tilt)
    base_r = spin(cx + s * 0.14, cy + s * 0.42, cx, cy, tilt)
    mid_l = spin(cx - s * 0.14, cy + s * 0.05, cx, cy, tilt)
    mid_r = spin(cx + s * 0.14, cy + s * 0.05, cx, cy, tilt)
    d.polygon([tip, mid_r, base_r, base_l, mid_l], fill=(120, 30, 30))
    fin_l = spin(cx - s * 0.30, cy + s * 0.55, cx, cy, tilt)
    fin_r = spin(cx + s * 0.30, cy + s * 0.55, cx, cy, tilt)
    d.polygon([base_l, fin_l, spin(cx - s * 0.05, cy + s * 0.45, cx, cy, tilt)],
              fill=(120, 30, 30))
    d.polygon([base_r, fin_r, spin(cx + s * 0.05, cy + s * 0.45, cx, cy, tilt)],
              fill=(120, 30, 30))
    tail = spin(cx, cy + s * 0.62, cx, cy, tilt)
    burst(d, tail[0], tail[1], s * 0.30, s * 0.16, ORANGE, spikes=8)


def building(d, cx, cy, s):
    w, h = s * 0.95, s * 1.05
    d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                fill=(90, 80, 70))
    for row in range(4):
        for col in range(3):
            wx = cx - w / 2 + w * (0.22 + 0.28 * col)
            wy = cy - h / 2 + h * (0.18 + 0.22 * row)
            d.rectangle([wx, wy, wx + s * 0.10, wy + s * 0.10],
                        fill=(245, 220, 130))
    burst(d, cx + w * 0.42, cy - h * 0.42, s * 0.34, s * 0.18, ORANGE, spikes=9)


def truck(d, cx, cy, s):
    d.rectangle([cx - s * 0.55, cy - s * 0.25, cx + s * 0.10, cy + s * 0.22],
                fill=(150, 150, 150), outline=INK, width=2)
    d.rectangle([cx + s * 0.14, cy - s * 0.12, cx + s * 0.55, cy + s * 0.22],
                fill=(166, 30, 30))
    for wx in (cx - s * 0.32, cx + s * 0.34):
        d.ellipse([wx - s * 0.13, cy + s * 0.12, wx + s * 0.13, cy + s * 0.38],
                  fill=INK)
    flame(d, cx - s * 0.05, cy - s * 0.55, s * 0.30)


def storm(d, cx, cy, s):
    d.ellipse([cx - s * 0.55, cy - s * 0.30, cx - s * 0.05, cy + s * 0.18],
              fill=(110, 125, 145))
    d.ellipse([cx - s * 0.25, cy - s * 0.48, cx + s * 0.30, cy + s * 0.10],
              fill=(90, 105, 128))
    d.ellipse([cx + s * 0.05, cy - s * 0.28, cx + s * 0.55, cy + s * 0.18],
              fill=(110, 125, 145))
    d.rectangle([cx - s * 0.55, cy + s * 0.02, cx + s * 0.55, cy + s * 0.18],
                fill=(110, 125, 145))
    bolt = [
        (cx + s * 0.05, cy + s * 0.12),
        (cx - s * 0.18, cy + s * 0.55),
        (cx - s * 0.02, cy + s * 0.55),
        (cx - s * 0.14, cy + s * 0.85),
        (cx + s * 0.16, cy + s * 0.42),
        (cx + s * 0.00, cy + s * 0.42),
    ]
    d.polygon(bolt, fill=(255, 214, 90))


def stars(d, cx, cy, s):
    d.ellipse([cx - s * 0.62, cy - s * 0.62, cx + s * 0.62, cy + s * 0.62],
              fill=NAVY)
    for i in range(12):
        a = math.pi * 2 * i / 12 - math.pi / 2
        x, y = cx + s * 0.44 * math.cos(a), cy + s * 0.44 * math.sin(a)
        d.ellipse([x - s * 0.055, y - s * 0.055, x + s * 0.055, y + s * 0.055],
                  fill=GOLD)


def bank(d, cx, cy, s):
    d.polygon([(cx - s * 0.55, cy - s * 0.15), (cx + s * 0.55, cy - s * 0.15),
               (cx, cy - s * 0.55)], fill=NAVY)
    for i in (-1, 0, 1):
        x = cx + i * s * 0.32
        d.rectangle([x - s * 0.07, cy - s * 0.12, x + s * 0.07, cy + s * 0.45],
                    fill=NAVY)
    d.rectangle([cx - s * 0.55, cy + s * 0.45, cx + s * 0.55, cy + s * 0.58],
                fill=NAVY)


ICONS = {
    "ship": ship,
    "missile": missile,
    "building": building,
    "truck": truck,
    "storm": storm,
    "stars": stars,
    "bank": bank,
}


def paint_masthead(d):
    d.rectangle([0, 0, PAGE, 150], fill=NAVY)
    d.text((PAGE // 2, 34), "THE WORLD IN ONE DAY", font=FONTS["masthead"],
           fill=(245, 240, 230), anchor="ma")
    d.text((PAGE // 2, 106), "THURSDAY, 26 NOVEMBER 2026",
           font=FONTS["dateline"], fill=GOLD, anchor="ma")
    d.rectangle([0, 146, PAGE, 150], fill=GOLD)


def paint_lead(d):
    x0, y0, x1, y1 = MARGIN, 166, PAGE - MARGIN, 392
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=CARD_EDGE, width=2)
    px0, px1 = x0, x0 + 208
    d.rectangle([px0, y0, px1, y1], fill=NAVY_PANEL)
    burst(d, px0 + 104, y0 + 96, 74, 38, ORANGE, spikes=12)
    drone(d, px0 + 104, y0 + 92, 86)
    tx = px1 + 20
    tw = x1 - 20 - tx
    d.text((tx, y0 + 18), LEAD["tag"], font=FONTS["kicker"], fill=RED)
    head_lines = wrap(d, LEAD["head"], FONTS["lead_head"], tw)
    hy = y0 + 52
    for line in head_lines:
        d.text((tx, hy), line, font=FONTS["lead_head"], fill=INK)
        hy += 46
    deck_lines = wrap(d, LEAD["deck"], FONTS["lead_deck"], tw)
    dy = hy + 10
    for line in deck_lines:
        d.text((tx, dy), line, font=FONTS["lead_deck"], fill=(60, 58, 52))
        dy += 30


def paint_card(d, story, x0, y0):
    w, h = 312, 196
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=CARD, outline=CARD_EDGE, width=2)
    d.rectangle([x0, y0, x0 + w, y0 + 6], fill=story["color"])
    d.text((x0 + 14, y0 + 14), story["tag"], font=FONTS["tag"],
           fill=story["color"])
    ICONS[story["icon"]](d, x0 + w - 40, y0 + 36, 30)
    head_lines = wrap(d, story["head"], FONTS["card_head"], w - 28)
    hy = y0 + 66
    for line in head_lines[:2]:
        d.text((x0 + 14, hy), line, font=FONTS["card_head"], fill=INK)
        hy += 33
    deck_lines = wrap(d, story["deck"], FONTS["card_deck"], w - 28)
    dy = y0 + 136
    for line in deck_lines[:2]:
        d.text((x0 + 14, dy), line, font=FONTS["card_deck"],
               fill=(60, 58, 52))
        dy += 26


def paint_grid(d):
    xs = [MARGIN, MARGIN + 312 + 16, MARGIN + 2 * (312 + 16)]
    ys = [408, 408 + 196 + 16]
    for i, story in enumerate(GRID):
        paint_card(d, story, xs[i % 3], ys[i // 3])


def paint_strip(d):
    y0, h = 832, 104
    for i, item in enumerate(STRIP):
        x0 = MARGIN + i * (472 + 16)
        d.rectangle([x0, y0, x0 + 472, y0 + h], fill=CARD,
                    outline=CARD_EDGE, width=2)
        ICONS[item["icon"]](d, x0 + 42, y0 + 52, 30)
        tx = x0 + 78
        tw = 472 - 78 - 14
        d.text((tx, y0 + 12), item["tag"], font=FONTS["strip_tag"],
               fill=item["color"])
        head_lines = wrap(d, item["head"], FONTS["strip_head"], tw)
        hy = y0 + 38
        for line in head_lines[:2]:
            d.text((tx, hy), line, font=FONTS["strip_head"], fill=INK)
            hy += 28


def paint_footer(d):
    d.text((PAGE // 2, 956),
           "Sources: BBC, Reuters, AP, Al Jazeera, DW \u00b7 26 November 2026",
           font=FONTS["footer"], fill=MUTED, anchor="ma")


def main():
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    d = ImageDraw.Draw(img)
    paint_masthead(d)
    paint_lead(d)
    paint_grid(d)
    paint_strip(d)
    paint_footer(d)
    img.save(OUT, format="PNG", optimize=True)
    raw = OUT.read_bytes()
    print("wrote", OUT)
    print("bytes", len(raw))
    print("sha256", hashlib.sha256(raw).hexdigest())
    print("size", img.size, img.mode)


if __name__ == "__main__":
    main()
