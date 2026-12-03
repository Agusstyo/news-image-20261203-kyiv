#!/usr/bin/env python3
"""Compose the v2 entry image for news-image-20261203.

Builds entry.png (1024x1024): a newspaper front-page collage summing up
3 December 2026. Kyiv strikes lead; Kim-Xi, Buffett and the Mauritania
boat disaster in a bottom row; an ALSO TODAY ticker (Europa Clipper
flyby, UN Lebanon report) along the foot for breadth. All text is
composited with PIL over the generated scene photos (no text baked
into photos). Deterministic: same inputs -> identical bytes.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

W = H = 1024
MARGIN = 26
CONTENT_W = W - 2 * MARGIN
PAPER = (246, 241, 231)      # #f6f1e7
INK = (17, 17, 17)
SUBINK = (51, 51, 51)
RED = (193, 39, 45)          # #c1272d
BAND = (12, 12, 12)
BAND_SUB = (232, 226, 212)

FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FONT_COND = "/usr/share/fonts/truetype/noto/NotoSans-CondensedBold.ttf"

KYIV = HERE / "media-generation-kyiv-0-3239382b-f98c-4829-867d-9b87a2cbcd5c.webp"
KIMXI = HERE / "media-generation-kimxi-0-a1ef59d5-818d-4441-88b4-3d8544f755fa.webp"
BUFFETT = HERE / "media-generation-buffett-0-1f127654-a78c-4329-b75b-f85feece6d14.webp"
MAURITANIA = HERE / "media-generation-mauritania-0-e80d8aad-ffde-4b39-975e-4a7e0d1e131d.webp"

PANELS = [
    (KIMXI, "KIM MEETS XI", "Historic Beijing state visit\n\u2014 first since 1982", 0.50, 0.40),
    (BUFFETT, "BUFFETT DIES AT 96", "World mourns the \u2018Oracle of Omaha\u2019", 0.66, 0.40),
    (MAURITANIA, "224 DEAD AT SEA", "Migrant boat sinks off Mauritania", 0.50, 0.45),
]


def load_font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, text, font):
    return draw.textlength(text, font=font)


def fit_font(draw, text, path, target, max_w, minimum):
    """Largest size <= target (and >= minimum if possible) fitting max_w."""
    size = target
    while size > minimum:
        font = load_font(path, size)
        if text_w(draw, text, font) <= max_w:
            return font
        size -= 1
    return load_font(path, minimum)


def wrap(draw, text, font, max_w, max_lines=2):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if text_w(draw, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines[:max_lines]


def cover_crop(img, tw, th, fx=0.5, fy=0.5):
    """Resize+crop img to exactly tw x th, centred on focal point fx, fy."""
    sw, sh = img.size
    scale = max(tw / sw, th / sh)
    nw, nh = round(sw * scale), round(sh * scale)
    resized = img.resize((nw, nh), Image.LANCZOS)
    x0 = min(max(round(fx * nw - tw / 2), 0), nw - tw)
    y0 = min(max(round(fy * nh - th / 2), 0), nh - th)
    return resized.crop((x0, y0, x0 + tw, y0 + th))


def main():
    canvas = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(canvas)

    # --- Masthead -------------------------------------------------------
    mast = load_font(FONT_BOLD, 42)
    d.text((MARGIN, 18), "WORLD NEWS", font=mast, fill=INK)
    date = "3 DECEMBER 2026"
    dw = text_w(d, date, mast)
    d.text((W - MARGIN - dw, 18), date, font=mast, fill=INK)
    d.rectangle([MARGIN, 80, W - MARGIN, 86], fill=RED)

    # --- Lead story -----------------------------------------------------
    lead_y, lead_h = 100, 368
    kyiv = Image.open(KYIV).convert("RGB")
    canvas.paste(cover_crop(kyiv, CONTENT_W, lead_h, 0.50, 0.42), (MARGIN, lead_y))
    d.rectangle([MARGIN, lead_y, W - MARGIN, lead_y + lead_h], outline=INK, width=2)

    headline = "RUSSIAN STRIKES KILL 25"
    hf = fit_font(d, headline, FONT_BOLD, 72, CONTENT_W, 60)
    hw = text_w(d, headline, hf)
    d.text(((W - hw) / 2, lead_y + lead_h + 8), headline, font=hf, fill=INK)

    subhead = "German embassy damaged in Kyiv \u00b7 90+ injured across Ukraine"
    sf = fit_font(d, subhead, FONT_REG, 30, CONTENT_W, 24)
    sw = text_w(d, subhead, sf)
    d.text(((W - sw) / 2, lead_y + lead_h + 88), subhead, font=sf, fill=SUBINK)

    rule_y = lead_y + lead_h + 138
    d.rectangle([MARGIN, rule_y, W - MARGIN, rule_y + 2], fill=INK)

    # --- Bottom row: three panels ---------------------------------------
    panel_y = rule_y + 14
    gap = 12
    panel_w = (CONTENT_W - 2 * gap) // 3
    img_h, band_h = 200, 100

    for i, (path, head, sub, fx, fy) in enumerate(PANELS):
        x = MARGIN + i * (panel_w + gap)
        photo = Image.open(path).convert("RGB")
        canvas.paste(cover_crop(photo, panel_w, img_h, fx, fy), (x, panel_y))
        d.rectangle([x, panel_y, x + panel_w, panel_y + img_h], outline=INK, width=2)

        band_y = panel_y + img_h
        d.rectangle([x, band_y, x + panel_w, band_y + band_h], fill=BAND)

        hfont = fit_font(d, head, FONT_COND, 40, panel_w - 16, 36)
        hw = text_w(d, head, hfont)
        d.text((x + (panel_w - hw) / 2, band_y + 6), head, font=hfont, fill=(255, 255, 255))

        sfont = load_font(FONT_REG, 18)
        lines = sub.split("\n") if "\n" in sub else wrap(d, sub, sfont, panel_w - 20, max_lines=2)
        ly = band_y + 52
        for line in lines:
            lw = text_w(d, line, sfont)
            d.text((x + (panel_w - lw) / 2, ly), line, font=sfont, fill=BAND_SUB)
            ly += 22

    # --- Ticker: two more of today's stories, full-bleed at the foot -----
    tick_y = panel_y + img_h + band_h + 12
    d.rectangle([0, tick_y, W, H], fill=(143, 29, 34))  # deep red

    label_font = load_font(FONT_BOLD, 23)
    label = "ALSO TODAY"
    lw = text_w(d, label, label_font)
    label_x = MARGIN + (150 - lw) / 2
    d.text((label_x, tick_y + 30), label, font=label_font, fill=(255, 255, 255))
    d.rectangle([MARGIN + 158, tick_y + 12, MARGIN + 160, H - 12], fill=(255, 255, 255))

    tick_items = [
        "NASA\u2019S EUROPA CLIPPER SLINGSHOTS PAST EARTH TONIGHT",
        "UN: WAR CRIMES BY BOTH SIDES IN LEBANON",
    ]
    items_x = MARGIN + 176
    items_w = W - MARGIN - items_x
    ty = tick_y + 10
    for item in tick_items:
        tfont = fit_font(d, item, FONT_COND, 29, items_w, 26)
        d.text((items_x, ty), item, font=tfont, fill=(255, 255, 255))
        ty += 38

    # --- Save under the 1 MiB gate ---------------------------------------
    canvas.save(OUT, format="PNG", optimize=True, compress_level=9)
    size = OUT.stat().st_size
    if size > 1048576:
        for colors in (256, 192, 160, 128):
            q = canvas.quantize(colors=colors, method=Image.MEDIANCUT,
                                dither=Image.FLOYDSTEINBERG)
            q.save(OUT, format="PNG", optimize=True, compress_level=9)
            size = OUT.stat().st_size
            if size <= 1048576:
                break
    print(f"wrote {OUT.name}: {size} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
