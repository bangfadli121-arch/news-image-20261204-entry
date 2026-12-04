#!/usr/bin/env python3
"""Render the front page of THE WORLD, Friday 4 December 2026.

Draws a 1024x1024 newspaper front page with Pillow from eight verified
world-news stories. Fully procedural: no network, no external assets.
Rendering is deterministic: same input fonts and code always produce the
same PNG bytes.

Usage:
    python3 build.py            # writes entry.png next to this file
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
MARGIN = 36
CONTENT_W = W - 2 * MARGIN  # 952

PAPER = (247, 242, 231)      # warm cream paper
INK = (26, 26, 26)           # near-black ink
RED = (176, 30, 36)          # masthead / dateline red
NAVY = (20, 31, 56)          # night-sky panel
NAVY_DARK = (11, 18, 38)     # building silhouettes
GOLD = (232, 185, 60)        # stars, lit windows
CARD_BG = (255, 255, 255)    # story cards
CARD_LINE = (216, 210, 194)  # card borders
MUTED = (110, 104, 90)       # small grey text
ICON_BG = (240, 234, 217)    # icon tile background
ORANGE = (235, 120, 40)      # explosion
YELLOW = (250, 200, 80)      # explosion core

FONT_DIR = Path("/usr/share/fonts/truetype")
SERIF = FONT_DIR / "liberation" / "LiberationSerif-Regular.ttf"
SERIF_BOLD = FONT_DIR / "liberation" / "LiberationSerif-Bold.ttf"
SERIF_ITALIC = FONT_DIR / "liberation" / "LiberationSerif-Italic.ttf"
SANS = FONT_DIR / "liberation" / "LiberationSans-Regular.ttf"
SANS_BOLD = FONT_DIR / "liberation" / "LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(str(path), size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            trial = current + " " + word
            if draw.textlength(trial, font=fnt) <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, leading):
    """Draw stacked lines; returns the y just below the last line."""
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def text_center(draw, cx, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return w


# ---------------------------------------------------------------- icons

def icon_boat(draw, x, y, s=100):
    """Flat migrant-boat icon inside a s x s tile at (x, y)."""
    draw.rectangle([x, y, x + s, y + s], fill=ICON_BG)
    # mast + sail
    draw.line([x + 50, y + 18, x + 50, y + 62], fill=NAVY, width=4)
    draw.polygon(
        [(x + 54, y + 20), (x + 54, y + 58), (x + 80, y + 58)],
        fill=RED,
    )
    # hull
    draw.polygon(
        [(x + 16, y + 62), (x + 84, y + 62), (x + 74, y + 78), (x + 26, y + 78)],
        fill=NAVY,
    )
    # waves
    for wy in (y + 86, y + 93):
        draw.arc([x + 18, wy - 5, x + 44, wy + 5], 0, 180, fill=NAVY, width=3)
        draw.arc([x + 56, wy - 5, x + 82, wy + 5], 0, 180, fill=NAVY, width=3)


def icon_scales(draw, x, y, s=100):
    """Flat scales-of-justice icon inside a s x s tile at (x, y)."""
    draw.rectangle([x, y, x + s, y + s], fill=ICON_BG)
    cx = x + s // 2
    # post and base
    draw.line([cx, y + 16, cx, y + 78], fill=NAVY, width=4)
    draw.line([cx - 16, y + 82, cx + 16, y + 82], fill=NAVY, width=4)
    # beam
    draw.line([x + 16, y + 26, x + 84, y + 26], fill=NAVY, width=4)
    draw.ellipse([cx - 4, y + 12, cx + 4, y + 20], fill=RED)
    # left pan
    draw.line([x + 20, y + 26, x + 14, y + 56], fill=NAVY, width=3)
    draw.line([x + 20, y + 26, x + 26, y + 56], fill=NAVY, width=3)
    draw.polygon(
        [(x + 8, y + 56), (x + 32, y + 56), (x + 20, y + 68)], fill=RED
    )
    # right pan
    draw.line([x + 80, y + 26, x + 74, y + 56], fill=NAVY, width=3)
    draw.line([x + 80, y + 26, x + 86, y + 56], fill=NAVY, width=3)
    draw.polygon(
        [(x + 68, y + 56), (x + 92, y + 56), (x + 80, y + 68)], fill=RED
    )


def icon_tanker(draw, x, y, s=100):
    """Flat oil-tanker icon inside a s x s tile at (x, y)."""
    draw.rectangle([x, y, x + s, y + s], fill=ICON_BG)
    # hull
    draw.polygon(
        [(x + 12, y + 52), (x + 88, y + 52), (x + 80, y + 70), (x + 20, y + 70)],
        fill=NAVY,
    )
    # deck cargo blocks
    draw.rectangle([x + 22, y + 38, x + 44, y + 52], fill=RED)
    draw.rectangle([x + 48, y + 38, x + 66, y + 52], fill=GOLD)
    # bridge + funnel
    draw.rectangle([x + 70, y + 30, x + 84, y + 52], fill=NAVY)
    draw.rectangle([x + 74, y + 34, x + 80, y + 40], fill=GOLD)
    # waves
    for wy in (y + 80, y + 88):
        draw.arc([x + 16, wy - 5, x + 42, wy + 5], 0, 180, fill=NAVY, width=3)
        draw.arc([x + 58, wy - 5, x + 84, wy + 5], 0, 180, fill=NAVY, width=3)


def icon_satellite(draw, x, y, s=100):
    """Flat satellite icon inside a s x s tile at (x, y)."""
    draw.rectangle([x, y, x + s, y + s], fill=ICON_BG)
    cx, cy = x + 50, y + 50
    # solar panels
    draw.polygon(
        [(x + 12, y + 30), (x + 34, y + 44), (x + 26, y + 58), (x + 8, y + 46)],
        fill=NAVY,
    )
    draw.polygon(
        [(x + 66, y + 42), (x + 88, y + 54), (x + 74, y + 70), (x + 56, y + 56)],
        fill=NAVY,
    )
    draw.line([x + 14, y + 34, x + 30, y + 50], fill=GOLD, width=2)
    draw.line([x + 12, y + 44, x + 26, y + 56], fill=GOLD, width=2)
    draw.line([x + 70, y + 48, x + 82, y + 62], fill=GOLD, width=2)
    draw.line([x + 66, y + 58, x + 78, y + 70], fill=GOLD, width=2)
    # body: larger diamond with a gold rivet so it reads as a craft
    draw.polygon(
        [(cx, cy - 18), (cx + 18, cy), (cx, cy + 18), (cx - 18, cy)],
        fill=RED,
    )
    draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=GOLD)
    # dish + antenna
    draw.line([cx + 12, cy - 12, cx + 26, cy - 28], fill=NAVY, width=3)
    draw.ellipse([cx + 22, cy - 32, cx + 30, cy - 24], fill=GOLD)
    # orbit dots
    for ox, oy in ((x + 20, y + 76), (x + 80, y + 24), (x + 86, y + 80)):
        draw.ellipse([ox - 3, oy - 3, ox + 3, oy + 3], fill=GOLD)


# ------------------------------------------------------------- skyline

def draw_skyline(draw, x, y, w, h):
    """Night skyline of Kyiv inside the navy panel at (x, y, w, h).

    Gold stars, dark buildings with lit windows, a domed opera house in
    the centre and an explosion burst above it.
    """
    rng = random.Random(20261204)
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    # stars
    for _ in range(60):
        sx = x + rng.randint(6, w - 6)
        sy = y + rng.randint(6, int(h * 0.45))
        r = rng.choice([1, 1, 2])
        col = GOLD if rng.random() < 0.7 else (255, 255, 255)
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=col)
    # moon
    draw.ellipse([x + w - 52, y + 14, x + w - 24, y + 42], fill=(240, 230, 200))
    draw.ellipse([x + w - 46, y + 20, x + w - 34, y + 32], fill=NAVY)
    ground = y + h - 26
    # background buildings
    heights = [52, 78, 44, 66, 88, 58, 72, 48, 80, 60]
    bw = w // len(heights)
    for i, bh in enumerate(heights):
        bx = x + i * bw + 3
        by = ground - bh
        draw.rectangle([bx, by, bx + bw - 6, ground], fill=NAVY_DARK)
        for wy in range(by + 8, ground - 6, 12):
            for wx in range(bx + 5, bx + bw - 10, 10):
                if rng.random() < 0.35:
                    draw.rectangle([wx, wy, wx + 4, wy + 6], fill=GOLD)
    # opera house: wide block with a dome, centre of the panel
    ox = x + w // 2 - 78
    oy = ground - 62
    draw.rectangle([ox, oy, ox + 156, ground], fill=(30, 44, 78))
    draw.pieslice([ox + 48, oy - 34, ox + 108, oy + 26], 180, 360, fill=(30, 44, 78))
    draw.ellipse([ox + 72, oy - 40, ox + 84, oy - 28], fill=GOLD)
    for cx in range(ox + 12, ox + 150, 18):
        draw.rectangle([cx, oy + 14, cx + 8, ground - 6], fill=GOLD)
    # explosion burst above the dome
    ex, ey = x + w // 2, oy - 46
    for k in range(12):
        ang = k * 30
        rad = 26 if k % 2 == 0 else 14
        tx = ex + rad * math.cos(math.radians(ang))
        ty = ey + rad * math.sin(math.radians(ang))
        draw.line([ex, ey, tx, ty], fill=ORANGE, width=4)
    draw.ellipse([ex - 12, ey - 12, ex + 12, ey + 12], fill=YELLOW)
    draw.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=(255, 255, 255))
    # caption band
    draw.rectangle([x, ground, x + w, y + h], fill=NAVY_DARK)
    cap = font(SANS_BOLD, 13)
    draw.text((x + 12, ground + 4), "KYIV AT NIGHT", font=cap, fill=GOLD)


# ---------------------------------------------------------------- page

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- top red bar
    d.rectangle([0, 0, W, 10], fill=RED)

    # --- masthead
    mast = font(SERIF_BOLD, 88)
    text_center(d, W // 2, 22, "THE WORLD", mast, INK)
    d.line([MARGIN, 122, W - MARGIN, 122], fill=INK, width=2)
    d.line([MARGIN, 126, W - MARGIN, 126], fill=INK, width=1)

    # --- dateline
    date_f = font(SANS_BOLD, 15)
    text_center(
        d, W // 2, 138,
        "FRIDAY, 4 DECEMBER 2026  \u2022  EIGHT STORIES FROM AROUND THE WORLD",
        date_f, INK,
    )
    d.rectangle([MARGIN, 164, W - MARGIN, 167], fill=RED)

    # --- lead story
    kick = font(SANS_BOLD, 16)
    d.text((MARGIN, 182), "LEAD  \u2022  UKRAINE", font=kick, fill=RED)

    head_f = font(SERIF_BOLD, 42)
    head_lines = wrap(d, "RUSSIAN STRIKES KILL 25 IN UKRAINE", head_f, CONTENT_W)
    y = draw_lines(d, MARGIN, 206, head_lines, head_f, INK, 50)

    deck_f = font(SERIF_ITALIC, 20)
    deck = (
        "Kyiv's opera house was hit and the German embassy damaged "
        "in an overnight attack, officials said."
    )
    deck_lines = wrap(d, deck, deck_f, CONTENT_W)
    y = draw_lines(d, MARGIN, y + 6, deck_lines, deck_f, INK, 27) + 8

    # lead lower row: body text left, skyline panel right
    lead_top = y
    lead_h = 140
    panel_x = MARGIN + 500
    panel_w = W - MARGIN - panel_x
    draw_skyline(d, panel_x, lead_top, panel_w, lead_h)

    body_f = font(SERIF, 17)
    body = (
        "The overnight attack killed 25 people. Kyiv's opera house "
        "was hit and the German embassy was damaged, officials said. "
        "The attack led the day's world news."
    )
    body_lines = wrap(d, body, body_f, 478)
    draw_lines(d, MARGIN, lead_top + 2, body_lines, body_f, INK, 25)
    src_f = font(SANS_BOLD, 12)
    d.text(
        (MARGIN, lead_top + lead_h - 20),
        "SOURCES: BBC, THE NEW YORK TIMES",
        font=src_f, fill=MUTED,
    )

    # --- section divider
    div_y = lead_top + lead_h + 18
    d.line([MARGIN, div_y, W - MARGIN, div_y], fill=INK, width=1)
    sec_f = font(SANS_BOLD, 14)
    d.text((MARGIN, div_y + 8), "MORE WORLD NEWS", font=sec_f, fill=RED)

    # --- 2x2 story cards
    cards = [
        (
            "MAURITANIA",
            "224 DEAD AS MIGRANT BOAT CAPSIZES",
            "A boat carrying 395 people from Senegal to the Canary "
            "Islands sank near Nouadhibou on 1 December. Only 171 "
            "survived.",
            "BBC",
            icon_boat,
        ),
        (
            "SOUTH AFRICA",
            "122 BODIES FOUND IN CAPE TOWN FUNERAL FRAUD PROBE",
            "Families were given fake cremation certificates. Thirty "
            "bodies have been identified and four fraud cases opened.",
            "BBC, CAPE TIMES",
            icon_scales,
        ),
        (
            "ARABIAN SEA",
            "EU FORCES BOARD SUSPECTED \u2018SHADOW FLEET\u2019 TANKER",
            "BBC Verify found the vessel also has long-standing "
            "links to Iran.",
            "BBC",
            icon_tanker,
        ),
        (
            "SPACE",
            "CHINA TESTS NEW SPACE WEAPON IN ORBIT, PENTAGON SAYS",
            "The test took place in October. The disclosure led "
            "coverage on 4 December.",
            "BBC, NBC NEWS",
            icon_satellite,
        ),
    ]
    card_w = (CONTENT_W - 20) // 2
    card_h = 150
    grid_x = MARGIN
    grid_y = div_y + 34
    title_f = font(SANS_BOLD, 19)
    card_body_f = font(SERIF, 14)
    tag_f = font(SANS_BOLD, 12)
    for i, (kicker, title, body_text, source, icon_fn) in enumerate(cards):
        cx = grid_x + (i % 2) * (card_w + 20)
        cy = grid_y + (i // 2) * (card_h + 14)
        d.rectangle([cx, cy, cx + card_w, cy + card_h], fill=CARD_BG,
                    outline=CARD_LINE, width=1)
        icon_fn(d, cx + 12, cy + 16, 100)
        tx = cx + 124
        tw = card_w - 124 - 14
        d.text((tx, cy + 10), kicker, font=tag_f, fill=RED)
        title_lines = wrap(d, title, title_f, tw)
        ty = draw_lines(d, tx, cy + 27, title_lines[:2], title_f, INK, 22)
        body_lines = wrap(d, body_text, card_body_f, tw)
        by = draw_lines(d, tx, ty + 2, body_lines[:3], card_body_f, INK, 18)
        d.text((tx, cy + card_h - 19), source, font=tag_f, fill=MUTED)

    # --- ALSO strip
    also_y = grid_y + 2 * card_h + 14 + 16
    d.line([MARGIN, also_y, W - MARGIN, also_y], fill=INK, width=1)
    d.text((MARGIN, also_y + 8), "ALSO IN THE NEWS", font=sec_f, fill=RED)
    also = [
        (
            "THE HAGUE",
            "Duterte drug-war murder trial opens at the ICC; victims' "
            "families watch from Manila.",
            "BBC, THE NEW YORK TIMES",
        ),
        (
            "SPAIN",
            "Final overseas vote count opens 4\u20137 Dec after the "
            "PP\u2013Vox win ends eight years of Pedro S\u00e1nchez's rule.",
            "AL JAZEERA, THE TIMES",
        ),
        (
            "GAZA",
            "A storm floods 20,000 tents, spreading sewage as "
            "hospitals suspend services.",
            "NBC NEWS",
        ),
    ]
    col_w = (CONTENT_W - 40) // 3
    also_body_f = font(SERIF, 14)
    ay = also_y + 34
    for i, (head, text, source) in enumerate(also):
        ax = MARGIN + i * (col_w + 20)
        d.text((ax, ay), head, font=tag_f, fill=RED)
        lines = wrap(d, text, also_body_f, col_w)
        by = draw_lines(d, ax, ay + 20, lines, also_body_f, INK, 18)
        d.text((ax, by + 2), source, font=tag_f, fill=MUTED)

    # --- footer
    foot_y = H - 62
    d.line([MARGIN, foot_y, W - MARGIN, foot_y], fill=INK, width=1)
    foot_f = font(SANS, 13)
    text_center(
        d, W // 2, foot_y + 10,
        "Sources: BBC \u2022 The New York Times \u2022 Al Jazeera \u2022 "
        "The Times \u2022 NBC News \u2022 Cape Times",
        foot_f, INK,
    )
    small_f = font(SANS, 12)
    text_center(
        d, W // 2, foot_y + 32,
        "THE WORLD \u2022 Friday 4 December 2026 \u2022 All eight stories verified",
        small_f, MUTED,
    )

    return img


def main():
    out = Path(__file__).resolve().parent / "entry.png"
    img = build()
    img.save(out, format="PNG")
    print(f"wrote {out} ({img.size[0]}x{img.size[1]}, {img.mode})")


if __name__ == "__main__":
    main()
