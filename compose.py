#!/usr/bin/env python3
"""Compose the 4 December 2026 news front page (1024x1024 PNG).

Layout (proven newspaper front-page format, cf. news-image-20261124):
masthead + date, lead story with wide illustration, two secondary
stories with illustrations, bottom strip of three short items.
All text is rendered here with PIL; illustrations are bundled assets.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
W, H = 1024, 1024
CREAM = (246, 240, 221)
INK = (26, 26, 26)
RED = (163, 18, 18)
GREY = (90, 84, 70)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
LIB_SERIF_IT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(SERIF, size)


def fit_image(path, tw, th):
    """Center-crop to target aspect, then resize (Lanczos)."""
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    target = tw / th
    if sw / sh > target:  # too wide -> crop sides
        nw = int(sh * target)
        x0 = (sw - nw) // 2
        im = im.crop((x0, 0, x0 + nw, sh))
    else:  # too tall -> crop top/bottom
        nh = int(sw / target)
        y0 = (sh - nh) // 2
        im = im.crop((0, y0, sw, y0 + nh))
    return im.resize((tw, th), Image.LANCZOS)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, max_w, leading, color=INK, align="left"):
    lines = wrap(draw, text, fnt, max_w)
    for ln in lines:
        if align == "center":
            draw.text((W // 2, y), ln, font=fnt, fill=color, anchor="ma")
        else:
            draw.text((x, y), ln, font=fnt, fill=color)
        y += leading
    return y


def rule(draw, y, x0=36, x1=988, width=3):
    draw.line([(x0, y), (x1, y)], fill=INK, width=width)


img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img)
MX = 36          # side margin
CW = W - 2 * MX  # content width = 952

# ---- Masthead -------------------------------------------------------
y = 20
d.text((W // 2, y), "THE WORLD TODAY", font=font(SERIF_B, 78),
       fill=INK, anchor="ma")
y = 118
rule(d, y, width=4)
y += 12
d.text((W // 2, y), "FRIDAY 4 DECEMBER 2026", font=font(SANS_B, 30),
       fill=INK, anchor="ma")
y += 42
rule(d, y, width=4)
y += 12

# ---- Lead story: Venezuela ------------------------------------------
d.text((MX, y), "VENEZUELA", font=font(SANS_B, 24), fill=RED)
y += 30
d.text((MX, y), "GONZÁLEZ COMES HOME", font=font(SERIF_B, 54), fill=INK)
y += 62
y = text_block(d, MX, y,
               "Opposition leader returns after two years in exile; crowds "
               "chanting “elections now” greet him at Caracas airport.",
               font(SERIF, 23), CW, 29)
y += 8
lead = fit_image(os.path.join(ASSETS, "media-generation-illus-venezuela-0-1a621d54-974c-44ec-bba1-9aaceeb0626a.webp"),
                 CW, 150)
img.paste(lead, (MX, y))
d.rectangle([MX, y, MX + CW - 1, y + 149], outline=INK, width=2)
y += 158
cap_font = font(LIB_SERIF_IT, 18) if os.path.exists(LIB_SERIF_IT) else font(SERIF, 18)
d.text((MX, y), "Illustration: crowds wave Venezuelan flags at Simón Bolívar airport, Caracas.",
       font=cap_font, fill=GREY)
y += 26
rule(d, y, width=2)
y += 12

# ---- Two secondary stories ------------------------------------------
col_w = (CW - 24) // 2
col2_x = MX + col_w + 24
img_h = 128

# Left: South Korea
cx, cy = MX, y
d.text((cx, cy), "SOUTH KOREA", font=font(SANS_B, 21), fill=RED)
cy += 27
cy = text_block(d, cx, cy, "YOON’S TERM CUT TO 23 YEARS",
                font(SERIF_B, 32), col_w, 38)
cy += 4
cy = text_block(d, cx, cy,
                "Appeals court reduces ex-president’s sentence over drone "
                "flights to North Korea.",
                font(SERIF, 20), col_w, 25)
cy += 8
court = fit_image(os.path.join(ASSETS, "media-generation-illus-seoul-court-0-01561dbc-157e-4aee-9d68-a6d8018c03cd.webp"),
                  col_w, img_h)
img.paste(court, (cx, cy))
d.rectangle([cx, cy, cx + col_w - 1, cy + img_h - 1], outline=INK, width=2)
left_bottom = cy + img_h

# Right: Markets
cx, cy = col2_x, y
d.text((cx, cy), "MARKETS", font=font(SANS_B, 21), fill=RED)
cy += 27
cy = text_block(d, cx, cy, "STOCKS SLIDE AS BITCOIN SINKS",
                font(SERIF_B, 32), col_w, 38)
cy += 4
cy = text_block(d, cx, cy,
                "Nasdaq futures fall 2% as AI doubts return; bitcoin hits a "
                "two-year low.",
                font(SERIF, 20), col_w, 25)
cy += 8
mkt = fit_image(os.path.join(ASSETS, "media-generation-illus-markets-0-84acfd9e-a634-4c66-a2c8-37006166cc4d.webp"),
                col_w, img_h)
img.paste(mkt, (cx, cy))
d.rectangle([cx, cy, cx + col_w - 1, cy + img_h - 1], outline=INK, width=2)
right_bottom = cy + img_h

y = max(left_bottom, right_bottom) + 14
rule(d, y, width=2)
y += 14

# ---- Bottom strip: three short items --------------------------------
strip_w = (CW - 48) // 3
items = [
    ("GERMANY SUMMONS RUSSIAN ENVOY",
     "Berlin pledges more missiles after a drone strike damages its Kyiv embassy."),
    ("SERBIA VOTE BOYCOTT",
     "Ruling party pulls out of the 27 December presidential race."),
    ("EU CUTS ASYLUM PLEDGES",
     "Relocation pool trimmed to 30,000 for 2027."),
]
for i, (head, body) in enumerate(items):
    cx = MX + i * (strip_w + 24)
    cy = y
    cy = text_block(d, cx, cy, head, font(SERIF_B, 23), strip_w, 28)
    cy += 4
    text_block(d, cx, cy, body, font(SERIF, 19), strip_w, 24)
    if i < 2:
        vx = cx + strip_w + 12
        d.line([(vx, y), (vx, y + 118)], fill=INK, width=1)

out = os.path.join(HERE, "entry.png")
img.save(out, "PNG", optimize=True)
print(f"wrote {out} {os.path.getsize(out)} bytes")
