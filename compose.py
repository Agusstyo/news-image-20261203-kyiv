#!/usr/bin/env python3
"""Composite the 3 December 2026 news poster: scene + headline bands."""
from PIL import Image, ImageDraw, ImageFont

SCENE = "media-generation-kyiv-scene-0-88d293d1-ac7d-47bc-b379-144960e5d080.png"
OUT = "entry.png"
W = H = 1024
BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
COND = BOLD  # no condensed face installed; Liberation Bold stays crisp


def fit(text: str, start: int, max_w: int = 950) -> ImageFont.FreeTypeFont:
    size = start
    while size > 12:
        f = ImageFont.truetype(COND, size)
        if ImageDraw.Draw(Image.new("RGB", (8, 8))).textlength(text, font=f) <= max_w:
            return f
        size -= 4
    return ImageFont.truetype(COND, size)

img = Image.open(SCENE).convert("RGB")
img = img.resize((W, H), Image.LANCZOS)
d = ImageDraw.Draw(img, "RGBA")

# Top band: near-black navy, opaque for maximum contrast at thumbnail size.
d.rectangle([0, 0, W, 300], fill=(8, 12, 24, 255))
d.rectangle([0, 300, W, 308], fill=(230, 90, 20, 255))

kicker = fit("KYIV  ·  3 DECEMBER 2026", 46)
headline = fit("RUSSIAN STRIKES", 122)
subhead = fit("German Embassy Damaged in Kyiv", 60)

d.text((36, 18), "KYIV  ·  3 DECEMBER 2026", font=kicker, fill=(255, 190, 90))
d.text((34, 66), "RUSSIAN STRIKES", font=headline, fill=(255, 255, 255))
d.text((34, 182), "KILL 25", font=headline, fill=(255, 255, 255))

# Subhead strip sits just under the top band, over the smoke.
d.rectangle([0, 308, W, 384], fill=(8, 12, 24, 215))
d.text((36, 320), "German Embassy Damaged in Kyiv", font=subhead, fill=(255, 255, 255))

# Bottom caption band.
d.rectangle([0, 940, W, H], fill=(8, 12, 24, 235))
cap = ImageFont.truetype(COND, 40)
d.text((36, 962), "90+ injured as drones hit Kyiv's historic centre", font=cap, fill=(230, 235, 245))

# Deterministic 256-colour quantize keeps the poster under the 1 MiB gate cap.
img = img.quantize(colors=256, method=Image.MEDIANCUT, dither=Image.NONE)
img.save(OUT, optimize=True)
print("saved", OUT, img.size)
