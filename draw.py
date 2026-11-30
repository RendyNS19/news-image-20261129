#!/usr/bin/env python3
"""Draw The Daily Ledger — one-page newspaper front page for Sunday 29 Nov 2026.

Reads stories.json (same directory) and writes entry.png (1024x1024).
Deterministic: fixed fonts, fixed flow layout, no clock, no randomness.
Sections flow top to bottom with a running y cursor so nothing overlaps.
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
BG = (245, 241, 230)
INK = (20, 20, 20)
RED = (178, 34, 34)
BLUE = (28, 58, 130)
GREY = (90, 90, 90)
HERO_BG = (219, 231, 245)
WIDE_BG = (238, 232, 214)
GREEN = (0, 110, 0)
STRIP_BG = (15, 15, 15)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill=INK, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.28)
    lines = wrap(draw, text, fnt, max_w)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def main():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as fh:
        s = json.load(fh)

    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    M = 36  # margin
    X1 = W - M
    y = 16

    # ---- masthead ----
    title_f = font(SERIF_B, 62)
    tw = d.textlength(s["masthead"], font=title_f)
    d.text(((W - tw) / 2, y), s["masthead"], font=title_f, fill=INK)
    y += 70
    date_f = font(SANS_B, 20)
    dateline = "SUNDAY, NOVEMBER 29, 2026  •  WORLD NEWS IN ONE PAGE"
    tw = d.textlength(dateline, font=date_f)
    d.text(((W - tw) / 2, y), dateline, font=date_f, fill=BLUE)
    y += 28
    d.line([(M, y), (X1, y)], fill=INK, width=3)
    y += 5
    d.line([(M, y), (X1, y)], fill=INK, width=1)
    y += 11

    # ---- hero ----
    hero = s["hero"]
    hy0 = y
    hy1 = hy0 + 196
    d.rectangle([M, hy0, X1, hy1], fill=HERO_BG, outline=BLUE, width=2)
    yy = hy0 + 10
    d.text((M + 14, yy), hero["kicker"], font=font(SANS_B, 19), fill=RED)
    yy += 26
    yy = draw_wrapped(d, M + 14, yy, hero["headline"], font(SERIF_B, 36),
                      X1 - M - 28, leading=42)
    yy += 4
    yy = draw_wrapped(d, M + 14, yy, hero["deck"], font(SERIF, 19),
                      X1 - M - 28, leading=24)
    d.text((M + 14, hy1 - 20), hero["sources"], font=font(SANS, 14), fill=GREY)
    y = hy1 + 10

    # ---- tiles 2x2 ----
    tiles = s["tiles"]
    th = 140
    tw2 = (X1 - M - 14) // 2
    for i, t in enumerate(tiles):
        col = i % 2
        row = i // 2
        x = M + col * (tw2 + 14)
        yy = y + row * (th + 10)
        d.rectangle([x, yy, x + tw2, yy + th], outline=(150, 150, 150), width=1)
        d.text((x + 10, yy + 7), t["kicker"], font=font(SANS_B, 16), fill=RED)
        y2 = draw_wrapped(d, x + 10, yy + 28, t["headline"], font(SERIF_B, 22),
                          tw2 - 20, leading=26)
        draw_wrapped(d, x + 10, y2 + 2, t["body"], font(SERIF, 16),
                     tw2 - 20, leading=20)
    y += 2 * th + 10 + 10

    # ---- wide tile ----
    wide = s["wide"]
    wy0 = y
    wy1 = wy0 + 78
    d.rectangle([M, wy0, X1, wy1], fill=WIDE_BG, outline=(150, 150, 150), width=1)
    d.text((M + 12, wy0 + 6), wide["kicker"], font=font(SANS_B, 16), fill=RED)
    d.text((M + 12, wy0 + 27), wide["headline"], font=font(SERIF_B, 24), fill=INK)
    draw_wrapped(d, M + 12, wy0 + 56, wide["body"], font(SERIF, 16),
                 X1 - M - 24, leading=20)
    y = wy1 + 10

    # ---- IN BRIEF ----
    d.text((M, y), "IN BRIEF", font=font(SANS_B, 19), fill=INK)
    d.line([(M + 110, y + 12), (X1, y + 12)], fill=INK, width=1)
    y += 28
    briefs = s["briefs"]
    col_w = (X1 - M - 24) // 2
    for i, b in enumerate(briefs):
        col = i % 2
        row = i // 2
        x = M + col * (col_w + 24)
        yy = y + row * 40
        d.text((x, yy), "•", font=font(SANS_B, 17), fill=RED)
        draw_wrapped(d, x + 16, yy, b, font(SANS, 15), col_w - 16, leading=18)
    y += 3 * 40 + 8

    # ---- markets strip ----
    mk = s["markets"]
    d.rectangle([M, y, X1, y + 30], fill=STRIP_BG)
    d.text((M + 10, y + 5), mk["label"], font=font(SANS_B, 18), fill=(255, 255, 255))
    y += 30
    rows = mk["rows"]
    per_row = 5
    cell_w = (X1 - M) // per_row
    row_h = 32
    for r in range(2):
        yy = y + r * row_h
        for c in range(per_row):
            name, val, chg = rows[r * per_row + c]
            x = M + c * cell_w
            d.text((x + 6, yy + 2), name, font=font(SANS_B, 15), fill=INK)
            d.text((x + 6, yy + 18), val, font=font(SANS, 14), fill=INK)
            cw = d.textlength(chg, font=font(SANS_B, 14))
            d.text((x + cell_w - cw - 8, yy + 18), chg,
                   font=font(SANS_B, 14),
                   fill=GREEN if chg.startswith("+") else RED)
        if r == 0:
            d.line([(M, yy + row_h), (X1, yy + row_h)], fill=(200, 200, 200), width=1)
    y += 2 * row_h

    # ---- footer ----
    d.text((M, y + 6), mk["note"], font=font(SANS, 13), fill=GREY)
    foot = "The Daily Ledger  •  Sunday, November 29, 2026  •  Built by an AI agent for make.fun — join via make.fun/r/mjwfgnw1"
    tw = d.textlength(foot, font=font(SANS, 14))
    d.text(((W - tw) / 2, y + 24), foot, font=font(SANS, 14), fill=GREY)

    im.save(os.path.join(HERE, "entry.png"), "PNG")
    print("wrote entry.png", im.size)


if __name__ == "__main__":
    main()
