#!/usr/bin/env python3
"""Compose the v4 front page for news-image-20261203.

Deterministic 1024x1024 newspaper front page for Thursday 3 December 2026:
13 drawn story cards (3 leads + 10 small), a numbers strip, a pinned world
map, 32 one-line briefs, a date-check box and a footer. Every scene is drawn
with PIL shapes; there are no external images and no randomness, so repeated
runs produce byte-identical PNG output.
"""
from PIL import Image, ImageDraw, ImageFont
import os

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (247, 242, 231)
CARD = (255, 253, 246)
NAVY = (18, 38, 76)
NAVY2 = (27, 51, 94)
RED = (193, 39, 45)
RED_D = (150, 28, 34)
GOLD = (212, 160, 23)
GOLD_L = (240, 200, 90)
INK = (26, 26, 26)
MUTED = (85, 80, 70)
BORDER = (207, 196, 168)
CREAM_T = (245, 238, 220)
GREEN_P = (23, 114, 69)
BLUE_P = (29, 95, 191)
GOLD_P = (154, 114, 0)
DARK_P = (38, 50, 56)
PILL_COLORS = {"CONFIRMED": GREEN_P, "REPORTED": BLUE_P, "FORECAST": GOLD_P,
               "TODAY": GOLD_P, "OFFICIAL": DARK_P}

FONT_DIR = "/usr/share/fonts/truetype"
SERIF_B = f"{FONT_DIR}/liberation/LiberationSerif-Bold.ttf"
SERIF_R = f"{FONT_DIR}/liberation/LiberationSerif-Regular.ttf"
SANS_B = f"{FONT_DIR}/noto/NotoSans-Bold.ttf"
SANS_R = f"{FONT_DIR}/noto/NotoSans-Regular.ttf"
COND_B = f"{FONT_DIR}/noto/NotoSans-CondensedBold.ttf"
COND_R = f"{FONT_DIR}/noto/NotoSans-Condensed.ttf"
COND_M = f"{FONT_DIR}/noto/NotoSans-CondensedMedium.ttf"
XCOND_B = f"{FONT_DIR}/noto/NotoSans-ExtraCondensedBold.ttf"
XCOND_R = f"{FONT_DIR}/noto/NotoSans-ExtraCondensed.ttf"
XCOND_M = f"{FONT_DIR}/noto/NotoSans-ExtraCondensedMedium.ttf"
_cache = {}


def F(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def tw(d, text, font):
    return d.textlength(text, font=font)


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


def wrap(d, text, font, maxw):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if tw(d, trial, font) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    for ln in lines:
        check(tw(d, ln, font) <= maxw + 0.5,
              f"line too wide ({tw(d, ln, font):.0f}>{maxw}): {ln!r}")
    return lines


def draw_wrapped(d, x, y, text, font, maxw, lh, fill, max_lines, what="text"):
    lines = wrap(d, text, font, maxw)
    check(len(lines) <= max_lines,
          f"{what} needs {len(lines)} lines > {max_lines}: {text!r}")
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=font, fill=fill)
    return y + len(lines) * lh


def draw_centered(d, cx, y, text, font, fill):
    d.text((cx - tw(d, text, font) / 2, y), text, font=font, fill=fill)


def pill(d, x_right, y, label, size=8):
    font = F(SANS_B, size)
    w = tw(d, label, font) + 14
    h = size + 7
    x0 = x_right - w
    d.rounded_rectangle([x0, y, x_right, y + h], radius=h // 2,
                        fill=PILL_COLORS[label])
    d.text((x0 + (w - tw(d, label, font)) / 2, y + 3), label,
           font=font, fill=(255, 255, 255))
    return w, h


def num_badge(d, x, y, n, dia=24):
    d.ellipse([x, y, x + dia, y + dia], fill=RED, outline=(255, 255, 255), width=2)
    font = F(SANS_B, 13 if dia >= 24 else 11)
    s = str(n)
    d.text((x + (dia - tw(d, s, font)) / 2, y + (dia - 13) / 2 - 1), s,
           font=font, fill=(255, 255, 255))


def stat_badge(d, x_right, y_bottom, text, size=10):
    font = F(SANS_B, size)
    w = tw(d, text, font) + 12
    h = size + 7
    x0 = x_right - w
    y0 = y_bottom - h
    d.rectangle([x0, y0, x_right, y_bottom], fill=RED)
    d.text((x0 + 6, y0 + 3), text, font=font, fill=(255, 255, 255))


# ---------------------------------------------------------------- scenes
def _sky(d, x, y, w, h, color):
    d.rectangle([x, y, x + w, y + h], fill=color)


def scene1(d, x, y, w, h):
    _sky(d, x, y, w, h, (220, 232, 242))
    for fx, fy in ((0.74, 0.14), (0.84, 0.24), (0.66, 0.26)):
        cx, cy = x + w * fx, y + h * fy
        for ox, oy, r in ((0, 0, 10), (-9, 3, 8), (9, 3, 8)):
            d.ellipse([cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r],
                      fill=(140, 146, 152))
    for fx, fy in ((0.18, 0.14), (0.32, 0.09), (0.88, 0.10)):
        cx, cy = x + w * fx, y + h * fy
        d.line([cx - 7, cy - 5, cx + 7, cy + 5], fill=(50, 50, 50), width=2)
        d.line([cx - 7, cy + 5, cx + 7, cy - 5], fill=(50, 50, 50), width=2)
        d.rectangle([cx - 3, cy - 2, cx + 3, cy + 2], fill=(35, 35, 35))
    bx, by, bw, bh = x + w * 0.12, y + h * 0.28, w * 0.64, h * 0.66
    d.rectangle([bx, by + bh * 0.20, bx + bw, by + bh], fill=(246, 240, 222),
                outline=(110, 100, 80), width=1)
    d.polygon([(bx - 4, by + bh * 0.22), (bx + bw / 2, by), (bx + bw + 4, by + bh * 0.22)],
              fill=(175, 85, 65))
    for i in range(5):
        cx = bx + bw * (0.10 + i * 0.20)
        d.rectangle([cx - 4, by + bh * 0.28, cx + 4, by + bh * 0.94],
                    fill=(255, 255, 255), outline=(110, 100, 80), width=1)
    for i in range(4):
        wx = bx + bw * (0.20 + i * 0.20) - 5
        d.rectangle([wx, by + bh * 0.38, wx + 10, by + bh * 0.58], fill=(70, 85, 105))
    d.rectangle([bx + bw * 0.43, by + bh * 0.66, bx + bw * 0.57, by + bh],
                fill=(85, 65, 45))
    d.rectangle([x, y + h - 4, x + w, y + h], fill=(105, 100, 90))


def scene2(d, x, y, w, h):
    _sky(d, x, y, w, h, (214, 236, 224))
    d.polygon([(x, y + h * 0.62), (x + w * 0.30, y + h * 0.18), (x + w * 0.55, y + h * 0.62)],
              fill=(120, 150, 130))
    d.polygon([(x + w * 0.42, y + h * 0.62), (x + w * 0.70, y + h * 0.26), (x + w, y + h * 0.62)],
              fill=(95, 130, 110))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(200, 210, 195))
    tx, ty, twd, th = x + w * 0.10, y + h * 0.52, w * 0.66, h * 0.30
    d.rectangle([tx, ty, tx + twd, ty + th], fill=(28, 110, 62),
                outline=(18, 70, 40), width=1)
    d.rectangle([tx, ty + th * 0.55, tx + twd, ty + th * 0.72], fill=(240, 200, 80))
    for i in range(6):
        wx = tx + twd * (0.06 + i * 0.15)
        d.rectangle([wx, ty + th * 0.16, wx + twd * 0.10, ty + th * 0.42],
                    fill=(210, 235, 245))
    for fx in (0.18, 0.42, 0.66, 0.88):
        cx = tx + twd * fx
        d.ellipse([cx - 5, ty + th - 2, cx + 5, ty + th + 8], fill=(40, 40, 40))
    d.line([x + w * 0.06, ty + th + 9, x + w * 0.82, ty + th + 9], fill=(90, 90, 90), width=2)
    px = x + w * 0.84
    d.line([px, y + h * 0.14, px, y + h * 0.86], fill=(70, 70, 70), width=2)
    fx0, fy0, fw, fh = px, y + h * 0.14, w * 0.13, h * 0.30
    d.rectangle([fx0, fy0, fx0 + fw, fy0 + fh], fill=(255, 255, 255), outline=(120, 120, 120), width=1)
    d.rectangle([fx0, fy0, fx0 + fw, fy0 + fh * 0.18], fill=(35, 80, 160))
    d.rectangle([fx0, fy0 + fh * 0.34, fx0 + fw, fy0 + fh * 0.68], fill=(200, 40, 45))
    d.rectangle([fx0, fy0 + fh * 0.82, fx0 + fw, fy0 + fh], fill=(35, 80, 160))
    d.ellipse([fx0 + fw * 0.12, fy0 + fh * 0.40, fx0 + fw * 0.42, fy0 + fh * 0.64],
              fill=(255, 255, 255))


def scene3(d, x, y, w, h):
    _sky(d, x, y, w, h, (252, 244, 220))
    base = y + h * 0.86
    d.line([x + w * 0.10, y + h * 0.14, x + w * 0.10, base], fill=(90, 90, 90), width=2)
    d.line([x + w * 0.10, base, x + w * 0.72, base], fill=(90, 90, 90), width=2)
    d.line([x + w * 0.10, y + h * 0.30, x + w * 0.72, y + h * 0.30],
           fill=(200, 60, 50), width=2)
    cols = [(70, 130, 190), (80, 160, 180), (230, 170, 60), (235, 120, 50), (210, 45, 40)]
    for i, c in enumerate(cols):
        bh = h * (0.20 + i * 0.14)
        bx = x + w * (0.16 + i * 0.115)
        d.rectangle([bx, base - bh, bx + w * 0.085, base], fill=c)
    tx = x + w * 0.84
    d.rounded_rectangle([tx - 7, y + h * 0.16, tx + 7, y + h * 0.70], radius=7,
                        fill=(255, 255, 255), outline=(90, 90, 90), width=2)
    d.rectangle([tx - 3, y + h * 0.30, tx + 3, y + h * 0.70], fill=(210, 45, 40))
    d.ellipse([tx - 11, y + h * 0.64, tx + 11, y + h * 0.88], fill=(210, 45, 40),
              outline=(90, 90, 90), width=2)


def scene4(d, x, y, w, h):
    _sky(d, x, y, w, h, (255, 233, 184))
    sx, sy = x + w * 0.82, y + h * 0.26
    d.ellipse([sx - 11, sy - 11, sx + 11, sy + 11], fill=(245, 170, 40))
    sea_y = y + h * 0.58
    d.rectangle([x, sea_y, x + w, y + h], fill=(45, 110, 170))
    for i in range(4):
        wy = sea_y + 4 + i * (h * 0.09)
        pts = []
        for k in range(9):
            pts.append((x + w * k / 8, wy + (3 if k % 2 else -3)))
        d.line(pts, fill=(150, 200, 235), width=2)
    bx, by = x + w * 0.22, sea_y - h * 0.10
    d.polygon([(bx, by), (bx + w * 0.44, by), (bx + w * 0.36, by + h * 0.20),
               (bx + w * 0.08, by + h * 0.20)], fill=(60, 50, 45))
    d.line([bx + w * 0.22, by, bx + w * 0.22, by - h * 0.34], fill=(60, 50, 45), width=2)
    d.polygon([(bx + w * 0.22, by - h * 0.34), (bx + w * 0.22, by - h * 0.04),
               (bx + w * 0.34, by - h * 0.04)], fill=(255, 255, 255))
    for fx in (0.12, 0.20, 0.28):
        cx = bx + w * fx
        d.ellipse([cx - 3, by - 8, cx + 3, by - 2], fill=(30, 30, 30))


def scene5(d, x, y, w, h):
    _sky(d, x, y, w, h, (16, 24, 54))
    for fx, fy in ((0.10, 0.18), (0.24, 0.36), (0.38, 0.14), (0.55, 0.30),
                   (0.70, 0.16), (0.88, 0.34), (0.62, 0.48)):
        cx, cy = x + w * fx, y + h * fy
        d.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=(255, 255, 255))
    tx, ty, twd, th = x + w * 0.54, y + h * 0.16, w * 0.27, h * 0.84
    d.rectangle([tx, ty, tx + twd, ty + th], fill=(120, 128, 140))
    d.polygon([(tx, ty), (tx + twd / 2, ty - h * 0.10), (tx + twd, ty)], fill=(90, 98, 110))
    for r in range(4):
        for c in range(3):
            wx = tx + twd * (0.14 + c * 0.28)
            wy = ty + th * (0.14 + r * 0.20)
            d.rectangle([wx, wy, wx + twd * 0.16, wy + th * 0.11], fill=(250, 210, 90))
    d.line([x + w * 0.08, y + h * 0.82, tx + twd * 0.4, ty + th * 0.30],
           fill=(255, 180, 80), width=3)
    d.line([x + w * 0.08, y + h * 0.82, tx + twd * 0.4, ty + th * 0.30],
           fill=(255, 240, 200), width=1)
    cx, cy = tx + twd * 0.4, ty + th * 0.30
    for dx, dy in ((-10, 0), (10, 0), (0, -10), (0, 10), (-7, -7), (7, 7), (-7, 7), (7, -7)):
        d.line([cx, cy, cx + dx, cy + dy], fill=(255, 170, 60), width=2)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 230, 150))


def scene6(d, x, y, w, h):
    _sky(d, x, y, w, h, (222, 236, 248))
    cx = x + w * 0.34
    base_y = y + h * 0.80
    d.rectangle([cx - w * 0.26, base_y - h * 0.28, cx + w * 0.26, base_y],
                fill=(246, 244, 236), outline=(140, 140, 140), width=1)
    for i in range(5):
        px = cx - w * 0.20 + i * w * 0.10
        d.line([px, base_y - h * 0.24, px, base_y - h * 0.04], fill=(170, 170, 170), width=2)
    d.pieslice([cx - w * 0.18, base_y - h * 0.62, cx + w * 0.18, base_y - h * 0.26],
               start=180, end=360, fill=(90, 140, 175), outline=(70, 110, 140), width=1)
    d.rectangle([cx - 2, base_y - h * 0.72, cx + 2, base_y - h * 0.60], fill=(70, 110, 140))
    d.ellipse([cx - 3, base_y - h * 0.76, cx + 3, base_y - h * 0.70], fill=(70, 110, 140))
    d.rectangle([x, base_y, x + w, y + h], fill=(170, 190, 160))
    chx, chy, chs = x + w * 0.68, y + h * 0.30, min(w, h) * 0.52
    d.rectangle([chx, chy, chx + chs, chy + chs], fill=(24, 140, 70),
                outline=(14, 90, 45), width=2)
    d.rectangle([chx + chs * 0.28, chy + chs * 0.28, chx + chs * 0.72, chy + chs * 0.72],
                fill=(20, 110, 55), outline=(180, 230, 190), width=1)
    for i in range(4):
        p = chx + chs * (0.14 + i * 0.24)
        d.line([p, chy - 6, p, chy], fill=(120, 120, 120), width=2)
        d.line([p, chy + chs, p, chy + chs + 6], fill=(120, 120, 120), width=2)
        q = chy + chs * (0.14 + i * 0.24)
        d.line([chx - 6, q, chx, q], fill=(120, 120, 120), width=2)
        d.line([chx + chs, q, chx + chs + 6, q], fill=(120, 120, 120), width=2)

def scene7(d, x, y, w, h):
    _sky(d, x, y, w, h, (210, 235, 240))
    d.polygon([(x, y + h * 0.26), (x + w * 0.22, y + h * 0.40), (x + w * 0.18, y + h),
               (x, y + h)], fill=(175, 145, 95), outline=(130, 105, 65), width=1)
    d.polygon([(x + w, y + h * 0.26), (x + w * 0.78, y + h * 0.40), (x + w * 0.82, y + h),
               (x + w, y + h)], fill=(175, 145, 95), outline=(130, 105, 65), width=1)
    d.rectangle([x + w * 0.18, y + h * 0.56, x + w * 0.82, y + h], fill=(28, 125, 148))
    for i in range(2):
        yy = y + h * (0.78 + i * 0.11)
        pts = [(x + w * (0.24 + k * 0.07), yy + (2 if k % 2 else -2)) for k in range(8)]
        d.line(pts, fill=(150, 205, 230), width=2)
    hx, hy, hw = x + w * 0.27, y + h * 0.50, w * 0.46
    d.polygon([(hx, hy), (hx + hw * 0.86, hy), (hx + hw, hy + h * 0.10),
               (hx + hw * 0.88, hy + h * 0.20), (hx + hw * 0.10, hy + h * 0.20),
               (hx, hy + h * 0.10)], fill=(32, 32, 38))
    d.rectangle([hx + hw * 0.06, hy - h * 0.11, hx + hw * 0.80, hy], fill=(175, 48, 42))
    d.rectangle([hx + hw * 0.66, hy - h * 0.30, hx + hw * 0.86, hy - h * 0.11],
                fill=(250, 250, 250), outline=(110, 110, 110), width=1)
    d.rectangle([hx + hw * 0.70, hy - h * 0.24, hx + hw * 0.82, hy - h * 0.17],
                fill=(70, 100, 130))
    for i in range(3):
        d.line([hx + hw * (0.22 + i * 0.15), hy - h * 0.11,
                hx + hw * (0.22 + i * 0.15), hy - h * 0.20], fill=(110, 110, 110), width=2)


def scene8(d, x, y, w, h):
    _sky(d, x, y, w, h, (240, 222, 200))
    for fx, fy in ((0.68, 0.16), (0.78, 0.26)):
        cx, cy = x + w * fx, y + h * fy
        for ox, oy, r in ((0, 0, 7), (-6, 2, 5), (6, 2, 5)):
            d.ellipse([cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r],
                      fill=(120, 115, 110))
    bx, by, bw, bh = x + w * 0.16, y + h * 0.34, w * 0.58, h * 0.58
    d.rectangle([bx, by + bh * 0.30, bx + bw, by + bh], fill=(252, 250, 244),
                outline=(150, 140, 120), width=1)
    d.polygon([(bx - 3, by + bh * 0.32), (bx + bw / 2, by), (bx + bw + 3, by + bh * 0.32)],
              fill=(160, 70, 60))
    tx = bx + bw * 0.38
    d.rectangle([tx, by - h * 0.16, tx + bw * 0.24, by + bh * 0.32], fill=(252, 250, 244),
                outline=(150, 140, 120), width=1)
    d.polygon([(tx - 2, by - h * 0.16), (tx + bw * 0.12, by - h * 0.30),
               (tx + bw * 0.24 + 2, by - h * 0.16)], fill=(160, 70, 60))
    cx = tx + bw * 0.12
    d.line([cx, by - h * 0.42, cx, by - h * 0.30], fill=(90, 70, 40), width=2)
    d.line([cx - 4, by - h * 0.38, cx + 4, by - h * 0.38], fill=(90, 70, 40), width=2)
    d.rectangle([bx + bw * 0.40, by + bh * 0.58, bx + bw * 0.60, by + bh], fill=(90, 70, 50))
    for fx in (0.08, 0.30, 0.52, 0.74, 0.92):
        fx0 = bx + bw * fx
        d.polygon([(fx0 - 8, by + bh), (fx0, by + bh - h * 0.30), (fx0 + 8, by + bh)],
                  fill=(240, 130, 40))
        d.polygon([(fx0 - 4, by + bh), (fx0, by + bh - h * 0.18), (fx0 + 4, by + bh)],
                  fill=(250, 205, 80))
    d.rectangle([x, y + h - 4, x + w, y + h], fill=(150, 135, 110))


def scene9(d, x, y, w, h):
    _sky(d, x, y, w, h, (205, 230, 248))
    peaks = [((0.02, 0.66), (0.24, 0.16), (0.44, 0.66)),
             ((0.34, 0.66), (0.58, 0.10), (0.80, 0.66)),
             ((0.66, 0.66), (0.84, 0.26), (1.00, 0.66))]
    for (a, b, c) in peaks:
        d.polygon([(x + w * a[0], y + h * a[1]), (x + w * b[0], y + h * b[1]),
                   (x + w * c[0], y + h * c[1])], fill=(120, 135, 155))
        tx, ty = x + w * b[0], y + h * b[1]
        d.polygon([(tx - w * 0.05, ty + h * 0.14), (tx, ty), (tx + w * 0.05, ty + h * 0.14)],
                  fill=(255, 255, 255))
    d.rectangle([x, y + h * 0.66, x + w, y + h], fill=(150, 180, 150))
    d.polygon([(x + w * 0.44, y + h * 0.66), (x + w * 0.54, y + h * 0.66),
               (x + w * 0.66, y + h), (x + w * 0.40, y + h)], fill=(60, 140, 200))


def scene10(d, x, y, w, h):
    _sky(d, x, y, w, h, (195, 212, 228))
    for i in range(7):
        rx = x + w * (0.08 + i * 0.13)
        d.line([rx, y + h * 0.08, rx - 5, y + h * 0.30], fill=(110, 150, 190), width=2)
    wy = y + h * 0.52
    d.rectangle([x, wy, x + w, y + h], fill=(55, 125, 180))
    for i in range(3):
        yy = wy + 5 + i * h * 0.12
        pts = [(x + w * k / 8, yy + (2 if k % 2 else -2)) for k in range(9)]
        d.line(pts, fill=(160, 205, 240), width=2)
    for fx, fw in ((0.10, 0.30), (0.48, 0.34)):
        hx = x + w * fx
        hw = w * fw
        hy = wy - h * 0.16
        d.rectangle([hx, hy, hx + hw, wy + h * 0.10], fill=(250, 246, 235),
                    outline=(140, 130, 110), width=1)
        d.polygon([(hx - 3, hy), (hx + hw / 2, hy - h * 0.18), (hx + hw + 3, hy)],
                  fill=(170, 75, 60))
        d.rectangle([hx + hw * 0.38, hy + h * 0.06, hx + hw * 0.62, wy],
                    fill=(90, 70, 50))


def scene11(d, x, y, w, h):
    _sky(d, x, y, w, h, (10, 16, 40))
    for fx, fy in ((0.08, 0.16), (0.20, 0.40), (0.34, 0.12), (0.48, 0.30),
                   (0.62, 0.14), (0.78, 0.38), (0.90, 0.16), (0.70, 0.52), (0.14, 0.60)):
        cx, cy = x + w * fx, y + h * fy
        d.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=(255, 255, 255))
    d.pieslice([x - w * 0.25, y + h * 0.55, x + w * 1.25, y + h * 2.05],
               start=180, end=360, fill=(45, 120, 200))
    d.ellipse([x + w * 0.18, y + h * 0.78, x + w * 0.42, y + h * 0.92], fill=(70, 165, 110))
    d.ellipse([x + w * 0.55, y + h * 0.82, x + w * 0.74, y + h * 0.94], fill=(70, 165, 110))
    cx, cy = x + w * 0.50, y + h * 0.36
    d.rectangle([cx - w * 0.30, cy - h * 0.10, cx - w * 0.10, cy + h * 0.10],
                fill=(60, 110, 190), outline=(180, 210, 250), width=1)
    d.rectangle([cx + w * 0.10, cy - h * 0.10, cx + w * 0.30, cy + h * 0.10],
                fill=(60, 110, 190), outline=(180, 210, 250), width=1)
    d.rectangle([cx - w * 0.09, cy - h * 0.16, cx + w * 0.09, cy + h * 0.16],
                fill=(230, 230, 235), outline=(150, 150, 160), width=1)
    d.pieslice([cx - w * 0.07, cy - h * 0.34, cx + w * 0.07, cy - h * 0.14],
               start=180, end=360, fill=(250, 250, 250), outline=(150, 150, 160), width=1)
    d.line([cx, cy - h * 0.24, cx, cy - h * 0.16], fill=(150, 150, 160), width=2)


def scene12(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 205, 212))
    for fx in (0.22, 0.52, 0.80):
        cx, cy = x + w * fx, y + h * 0.20
        for ox, oy, r in ((0, 0, 10), (-10, 2, 8), (10, 2, 8)):
            d.ellipse([cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r],
                      fill=(110, 118, 128))
    for i in range(8):
        rx = x + w * (0.06 + i * 0.12)
        d.line([rx, y + h * 0.34, rx - 4, y + h * 0.52], fill=(90, 130, 180), width=2)
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(150, 135, 110))
    d.rectangle([x, y + h * 0.86, x + w, y + h], fill=(80, 140, 185))
    for fx, fw, fh in ((0.06, 0.26, 0.24), (0.38, 0.30, 0.28), (0.72, 0.24, 0.22)):
        tx = x + w * fx
        twd = w * fw
        ty = y + h * 0.62
        th = h * fh
        d.polygon([(tx, ty), (tx + twd / 2, ty - th), (tx + twd, ty)],
                  fill=(245, 240, 228), outline=(150, 140, 120), width=1)
        d.polygon([(tx + twd * 0.38, ty), (tx + twd / 2, ty - th * 0.55),
                   (tx + twd * 0.62, ty)], fill=(120, 105, 85))


def scene13(d, x, y, w, h):
    _sky(d, x, y, w, h, (238, 240, 248))
    bx, by, bw, bh = x + w * 0.08, y + h * 0.30, w * 0.84, h * 0.56
    d.rectangle([bx, by + bh * 0.25, bx + bw, by + bh], fill=(220, 226, 238),
                outline=(130, 140, 160), width=1)
    d.polygon([(bx - 3, by + bh * 0.27), (bx + bw / 2, by), (bx + bw + 3, by + bh * 0.27)],
              fill=(110, 130, 165))
    for i in range(5):
        px = bx + bw * (0.10 + i * 0.20)
        d.rectangle([px - 2, by + bh * 0.34, px + 2, by + bh * 0.94],
                    fill=(255, 255, 255), outline=(150, 160, 180), width=1)
    cx = x + w * 0.50
    top = y + h * 0.16
    d.line([cx, top, cx, y + h * 0.78], fill=(90, 70, 30), width=3)
    d.line([cx - w * 0.30, top + h * 0.08, cx + w * 0.30, top + h * 0.08],
           fill=(90, 70, 30), width=3)
    d.ellipse([cx - 4, top - 4, cx + 4, top + 4], fill=(190, 150, 50))
    for sgn in (-1, 1):
        px = cx + sgn * w * 0.30
        py = top + h * 0.08
        d.line([px, py, px - w * 0.09, py + h * 0.22], fill=(90, 70, 30), width=2)
        d.line([px, py, px + w * 0.09, py + h * 0.22], fill=(90, 70, 30), width=2)
        d.pieslice([px - w * 0.11, py + h * 0.14, px + w * 0.11, py + h * 0.30],
                   start=0, end=180, fill=(190, 150, 50))
    d.rectangle([cx - w * 0.10, y + h * 0.78, cx + w * 0.10, y + h * 0.84],
                fill=(90, 70, 30))


SCENES = {1: scene1, 2: scene2, 3: scene3, 4: scene4, 5: scene5, 6: scene6,
          7: scene7, 8: scene8, 9: scene9, 10: scene10, 11: scene11,
          12: scene12, 13: scene13}

LEADS = [
    dict(n=1, tag="UKRAINE · WAR",
         head="Ukraine counts 25 dead from Wednesday’s strikes",
         summ="German embassy and National Opera hit in Kyiv; 90+ hurt. Thursday: an Obolon mall strike kills 4 more.",
         why="Strikes now hit embassies; NATO warns the war could spread.",
         src="BBC · REUTERS", pill="CONFIRMED", badge="25 KILLED"),
    dict(n=2, tag="CHINA · NORTH KOREA",
         head="Kim Jong Un ends China state visit, heads home",
         summ="Seoul’s spy agency expected him back Thursday after talks with Xi; his first trip billed a ‘state visit’.",
         why="Closer Beijing–Pyongyang ties before the G20 in Miami.",
         src="YONHAP · NIS", pill="REPORTED", badge="VISIT ENDS"),
    dict(n=3, tag="GLOBAL · CLIMATE",
         head="November is first month past 2°C of warming",
         summ="AFP analysis of Copernicus data; daily record of 2.24°C above 1850–1900 on 23 November.",
         why="A month, not the long-term average Paris counts.",
         src="AFP · COPERNICUS", pill="REPORTED", badge="+2°C"),
]

SMALLS = [
    dict(n=4, tag="AFRICA · MIGRATION", head="Up to 224 feared dead off Mauritania",
         summ="~395 left Senegal for the Canaries; 171 survived. Toll disputed.",
         src="BBC", pill="REPORTED", badge="224 FEARED"),
    dict(n=5, tag="SAUDI ARABIA", head="Houthi missile debris hits Riyadh tower",
         summ="Intercepted over the capital; an office block is hit, four injured.",
         src="ARAB NEWS · SPA", pill="CONFIRMED", badge="4 INJURED"),
    dict(n=6, tag="UNITED STATES · TECH", head="Nvidia’s Huang faces Senate on chips",
         summ="Banking Committee asks if AI chips slipped past export curbs; Huang concedes some reached China.",
         src="FRANCE 24 · BLOOMBERG", pill="REPORTED", badge="CHIPS IN CHINA"),
    dict(n=7, tag="IRAN · ENERGY", head="Iran vows to break the US naval blockade",
         summ="Brent $96 as Hormuz mine toll hits five; Tehran threatens Gulf energy sites.",
         src="TOI · GUARDIAN", pill="REPORTED", badge="BRENT $96"),
    dict(n=8, tag="VATICAN · WEST BANK", head="Pope condemns West Bank church attacks",
         summ="Calls Taybeh church arson ‘racist and anti-Christian’.",
         src="AP", pill="CONFIRMED", badge="LEO XIV"),
    dict(n=9, tag="SOUTH ASIA · DISASTER", head="Nepal’s flood toll revised to 3,915",
         summ="Missing since the August floods are declared dead.",
         src="NEWSDAY", pill="REPORTED", badge="3,915"),
    dict(n=10, tag="SOUTH ASIA · DISASTER", head="Sri Lanka flood toll passes 350",
         summ="355 dead, 366 missing; 1.1 million in shelters.",
         src="DMC · ADA DERANA", pill="CONFIRMED", badge="355"),
    dict(n=11, tag="SPACE · SCIENCE", head="Europa Clipper skims past Earth tonight",
         summ="~3,200 km over the Atlantic, west of Africa; slingshot to Jupiter.",
         src="NASA JPL", pill="FORECAST", badge="20:14 UTC"),
    dict(n=12, tag="MIDDLE EAST · HUMANITARIAN", head="Storm floods 20,000+ Gaza tents",
         summ="Heavy rain floods the camps; 1.5 million displaced.",
         src="REUTERS · MSF", pill="REPORTED", badge="20,000+"),
    dict(n=13, tag="MIDDLE EAST · LAW", head="UN: war crimes in Lebanon, both sides",
         summ="UN: reasonable grounds both sides committed war crimes.",
         src="UN · OHCHR", pill="OFFICIAL", badge="BOTH SIDES"),
]

ALSO = [
    ("KHARKIV", "6 killed at a bus station", "BBC"),
    ("CHERNIHIV", "Energy strike blacks out 200,000", "REUTERS"),
    ("US SENATE", "Epstein files bill passes unanimously", "AP"),
    ("TOKYO", "Yen breaks 160; Katayama–Bessent call today", "REUTERS"),
    ("PENTAGON", "China orbital-weapon test confirmed", "PENTAGON"),
    ("INDIA", "850-seat Lok Sabha plan advances", "PTI"),
    ("CHESS", "Sindarov leads Gukesh 4.5–2.5", "CHESS.COM"),
    ("WALL ST", "Dow futures −208 as AI stocks sold", "INVESTOPEDIA"),
    ("CALIFORNIA", "Storm dumps 10.3in; 1 presumed dead", "AP · NWS"),
    ("AUSTRALIA", "M5.3 quake shakes Mackay", "ABC AUSTRALIA"),
    ("JAPAN", "Rejects China’s East China Sea claims", "SCMP · BLOOMBERG"),
    ("HAITI", "Salvadoran troops move on gangs", "FRANCE 24"),
    ("UN", "Africa famine risk rising; Sudan 19m hungry", "UN · AL JAZEERA"),
    ("POLAND", "Urges NATO shootdowns; Rubio warns spillover", "REUTERS"),
    ("GERMANY", "€6.7bn space shield heads to parliament", "DPA"),
    ("NETHERLANDS", "Dutch PM: ASML curbs “extremely unwise”", "ANP"),
    ("TAIWAN", "Protests China patrols after election", "CNA"),
    ("BEIRUT", "Hezbollah backers protest second night", "AL JAZEERA"),
    ("WEST BANK", "Israel razes six settler outposts", "AP"),
    ("SYRIA", "Trump clears path for US arms aid", "REUTERS"),
    ("YEMEN", "Houthi claim 124 Saudi strikes", "CLAIM"),
    ("BANGLADESH", "ADB lends $350m for schools", "ADB"),
    ("PAKISTAN", "Shehbaz–Putin pacts: energy, space, steel", "REPORTS"),
    ("SYDNEY", "Heatwave grips east: 37°C, fire bans", "BOM"),
    ("MEXICO", "Baja California floods; evacuations", "WIRES"),
    ("CONGO", "Rebels hold S. Kivu towns; 6,000 fled", "REUTERS"),
    ("FOOTBALL", "Haaland’s 178th City goal passes Brook", "AP"),
    ("US DATA", "Jobless claims 08:30, ISM 10:00 ET today", "TODAY"),
    ("CLIMATE", "WMO: El Niño to last through March", "UN"),
    ("CAMBODIA", "3 ships with N. Korean cargo seized", "US DOC"),
    ("FALKANDS", "Tribunal rejects Argentina oil bid 18–3", "REUTERS"),
    ("GEMINIDS", "Peak Dec 13–14 under dark skies", "FORECAST"),
]

NUMBERS = [
    ("25", "killed across Ukraine, Wed"),
    ("224", "feared dead off Mauritania"),
    ("2°C+", "November above pre-industrial"),
    ("20:14 UTC", "Europa Clipper passes Earth"),
    ("355", "Sri Lanka flood dead"),
    ("3,915", "Nepal missing declared dead"),
]

# lon, lat for map pins (11 flies by Earth: not pinned)
PINS = {1: (31, 49), 2: (127, 40), 3: (-20, 0), 4: (-16, 20), 5: (45, 24),
        6: (-77, 39), 7: (56, 26), 8: (35.4, 32), 9: (84, 28), 10: (80.7, 7.9),
        12: (34.3, 31.4), 13: (35.8, 33.9)}
PIN_OFF = {1: (0, -16), 2: (13, -9), 3: (0, 0), 4: (-15, 5), 5: (12, 14),
           6: (0, -13), 7: (20, -8), 8: (-24, 2), 9: (11, -11),
           10: (13, 9), 12: (-14, 16), 13: (-18, -12)}

LAND = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-65, 50), (-60, 46), (-70, 42), (-74, 40),
     (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-90, 29), (-97, 26),
     (-97, 22), (-94, 18), (-87, 13), (-83, 9), (-79, 9), (-83, 15),
     (-90, 14), (-95, 16), (-97, 16), (-102, 18), (-105, 20), (-110, 23),
     (-114, 29), (-117, 33), (-122, 37), (-124, 46), (-130, 54), (-150, 60), (-165, 60)],
    [(-45, 60), (-30, 68), (-22, 70), (-25, 76), (-35, 80), (-55, 76), (-58, 68), (-52, 60)],
    [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-44, -3), (-35, -8), (-39, -13),
     (-40, -22), (-48, -28), (-53, -33), (-58, -39), (-65, -41), (-65, -45),
     (-67, -50), (-69, -54), (-71, -54), (-73, -46), (-73, -37), (-70, -30),
     (-70, -20), (-75, -15), (-79, -8), (-81, -4), (-80, 1), (-77, 4)],
    [(-10, 36), (-9, 44), (-1, 46), (0, 49), (5, 50), (7, 54), (10, 57),
     (18, 56), (20, 54), (24, 58), (28, 60), (30, 65), (35, 67), (45, 68),
     (60, 69), (75, 72), (90, 75), (105, 77), (120, 73), (135, 72), (150, 70),
     (165, 69), (178, 66), (170, 60), (160, 55), (150, 50), (142, 45), (140, 40),
     (135, 35), (129, 33), (122, 30), (120, 25), (110, 20), (108, 12), (105, 8),
     (100, 6), (98, 10), (95, 16), (92, 20), (88, 22), (86, 20), (80, 13),
     (77, 8), (72, 20), (66, 25), (57, 26), (50, 29), (48, 30), (44, 29),
     (43, 12), (38, 20), (35, 28), (34, 31), (36, 36), (30, 36), (27, 37),
     (23, 36), (19, 40), (12, 44), (7, 44), (3, 42), (0, 39), (-2, 37)],
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31),
     (35, 28), (38, 22), (40, 15), (43, 12), (48, 11), (51, 12), (51, 10),
     (48, 5), (42, -2), (40, -10), (38, -18), (35, -24), (32, -29), (28, -33),
     (20, -35), (17, -32), (14, -22), (13, -12), (9, -1), (9, 4), (4, 6),
     (-2, 5), (-8, 5), (-13, 8), (-17, 15), (-16, 21), (-13, 27), (-10, 31)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (130, -32),
     (135, -35), (138, -36), (140, -38), (145, -38), (150, -37), (153, -32),
     (153, -27), (151, -24), (149, -20), (146, -19), (143, -15), (142, -11),
     (141, -13), (140, -18), (136, -15), (135, -12), (132, -11), (129, -14),
     (126, -14), (122, -17), (118, -20), (114, -22)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (140, 42), (139, 38), (136, 35), (132, 33)],
    [(95, 5), (100, 0), (105, -3), (110, -2), (115, -3), (120, -2), (125, -1),
     (130, -2), (120, 2), (110, 2), (100, 3)],
    [(167, -45), (172, -41), (176, -38), (174, -37), (169, -44), (166, -46)],
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 238, 247), outline=BORDER, width=1)

    def proj(lon, lat):
        return (x + (lon + 180) / 360 * w, y + (85 - lat) / 145 * h)

    for poly in LAND:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(232, 220, 195), outline=(154, 139, 111), width=1)
    for n in sorted(PINS):
        px, py = proj(*PINS[n])
        dx, dy = PIN_OFF[n]
        bx, by = px + dx, py + dy
        bx = max(x + 9, min(x + w - 9, bx))
        by = max(y + 9, min(y + h - 9, by))
        if dx or dy:
            d.line([px, py, bx, by], fill=RED, width=1)
        d.ellipse([px - 2.5, py - 2.5, px + 2.5, py + 2.5], fill=RED)
        r = 8
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        font = F(SANS_B, 9 if n < 10 else 7)
        s = str(n)
        d.text((bx - tw(d, s, font) / 2, by - 5), s, font=font, fill=(255, 255, 255))


def source_pill_line(d, x, y, inner_w, src, pill_label, src_size, pill_size):
    pf = F(SANS_B, pill_size)
    pw = tw(d, pill_label, pf) + 14
    sf = F(SANS_B, src_size)
    while tw(d, src, sf) + pw + 6 > inner_w and src_size > 7:
        src_size -= 0.5
        sf = F(SANS_B, int(src_size) if src_size == int(src_size) else src_size)
    check(tw(d, src, sf) + pw + 6 <= inner_w + 0.5,
          f"source+pill too wide: {src} / {pill_label}")
    d.text((x, y + 2), src, font=sf, fill=(90, 85, 75))
    pill(d, x + inner_w, y, pill_label, size=pill_size)


def draw_lead(d, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=BORDER, width=1)
    sh = 92
    SCENES[card["n"]](d, x + 1, y + 1, w - 2, sh)
    num_badge(d, x + 7, y + 7, card["n"], dia=24)
    stat_badge(d, x + w - 7, y + 1 + sh - 6, card["badge"], size=10)
    px = x + 8
    iw = w - 16
    cy = y + 1 + sh + 5
    d.text((px, cy), card["tag"], font=F(SANS_B, 9), fill=RED)
    cy += 13
    cy = draw_wrapped(d, px, cy, card["head"], F(SERIF_B, 21), iw, 23, INK, 2,
                      what=f"lead{card['n']} headline")
    cy += 2
    cy = draw_wrapped(d, px, cy, card["summ"], F(COND_M, 12), iw, 14, (45, 45, 45), 3,
                      what=f"lead{card['n']} summary")
    cy += 3
    label = "WHY IT MATTERS: "
    lf = F(SANS_B, 10)
    bf = F(COND_M, 11)
    lw = tw(d, label, lf)
    words = card["why"].split()
    lines, cur, first = [], "", True
    for word in words:
        maxw = iw - lw if first else iw
        trial = word if not cur else cur + " " + word
        if tw(d, trial, bf) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur, first = word, False
    if cur:
        lines.append(cur)
    check(len(lines) <= 2, f"lead{card['n']} why needs {len(lines)} lines")
    d.text((px, cy), label, font=lf, fill=RED)
    for i, ln in enumerate(lines):
        d.text((px + (lw if i == 0 else 0), cy + i * 13), ln, font=bf, fill=(45, 45, 45))
    cy += len(lines) * 13 + 4
    check(cy + 16 <= y + h - 4, f"lead{card['n']} content overflows card")
    source_pill_line(d, px, y + h - 20, iw, card["src"], card["pill"], 9, 8)


def draw_small(d, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=BORDER, width=1)
    sh = 46
    SCENES[card["n"]](d, x + 1, y + 1, w - 2, sh)
    num_badge(d, x + 6, y + 6, card["n"], dia=20)
    stat_badge(d, x + w - 6, y + 1 + sh - 5, card["badge"], size=8)
    px = x + 7
    iw = w - 14
    cy = y + 1 + sh + 3
    check(tw(d, card["tag"], F(SANS_B, 8)) <= iw, f"small{card['n']} tag too wide")
    d.text((px, cy), card["tag"], font=F(SANS_B, 8), fill=RED)
    cy += 10
    cy = draw_wrapped(d, px, cy, card["head"], F(SERIF_B, 15), iw, 16, INK, 2,
                      what=f"small{card['n']} headline")
    cy += 1
    cy = draw_wrapped(d, px, cy, card["summ"], F(COND_R, 11), iw, 11.5, (45, 45, 45), 3,
                      what=f"small{card['n']} summary")
    check(cy + 15 <= y + h - 3, f"small{card['n']} content overflows card")
    source_pill_line(d, px, y + h - 18, iw, card["src"], card["pill"], 8, 7)


def main():
    check(len(LEADS) + len(SMALLS) == 13, "need 13 cards")
    check(len(ALSO) == 32, "need 32 also items")
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 12
    IW = W - 2 * M

    # Masthead
    d.rectangle([0, 0, W, 100], fill=NAVY)
    d.rectangle([0, 97, W, 100], fill=GOLD)
    d.text((M, 7), "THE WORLD IN ONE DAY", font=F(SANS_B, 12), fill=GOLD_L)
    title = "Thursday 3 December 2026"
    tf = F(SERIF_B, 50)
    check(tw(d, title, tf) <= 745, "masthead title too wide")
    d.text((M, 22), title, font=tf, fill=(255, 255, 255))
    r1, r2 = "45 STORIES · 12 REGIONS", "EVERY STORY SOURCED · TIMES UTC"
    rf = F(SANS_B, 11)
    d.text((W - M - tw(d, r1, rf), 26), r1, font=rf, fill=(255, 255, 255))
    d.text((W - M - tw(d, r2, rf), 42), r2, font=rf, fill=GOLD_L)
    ticker = ("Ukraine counts 25 dead · Kim leaves China · 224 feared dead off "
              "Mauritania · November past 2°C · Clipper passes Earth tonight")
    tkf = F(COND_M, 12)
    check(tw(d, ticker, tkf) <= IW, "ticker too wide")
    d.text((M, 80), ticker, font=tkf, fill=CREAM_T)

    # Numbers strip
    ny, nh = 100, 54
    d.rectangle([0, ny, W, ny + nh], fill=NAVY2)
    d.text((M, ny + 4), "THURSDAY IN NUMBERS", font=F(SANS_B, 9), fill=GOLD_L)
    colw = IW / 6
    for i, (num, cap) in enumerate(NUMBERS):
        cx = M + colw * (i + 0.5)
        if i:
            d.line([M + colw * i, ny + 18, M + colw * i, ny + nh - 5],
                   fill=(90, 115, 160), width=1)
        nsize = 24 if len(num) <= 5 else 17
        draw_centered(d, cx, ny + 15, num, F(SANS_B, nsize), (255, 255, 255))
        lines = wrap(d, cap, F(XCOND_M, 9), colw - 10)
        check(len(lines) <= 2, f"numbers caption too long: {cap}")
        for j, ln in enumerate(lines):
            draw_centered(d, cx, ny + 40 + j * 9, ln, F(XCOND_M, 9), CREAM_T)

    # Lead row
    y1, h1 = 158, 240
    lead_ws = [329, 329, 330]
    x = M
    for card, cw in zip(LEADS, lead_ws):
        draw_lead(d, card, x, y1, cw, h1)
        x += cw + 6

    # Small rows (5 + 5)
    small_xs = [12, 213, 414, 615, 816]
    small_ws = [195, 195, 195, 195, 196]
    for row, ry in enumerate((402, 558)):
        for col in range(5):
            draw_small(d, SMALLS[row * 5 + col], small_xs[col], ry, small_ws[col], 152)

    # Bottom band: map + also list
    by, bh = 714, 204
    mapw = 340
    d.rectangle([M, by, M + mapw, by + bh], fill=CARD, outline=BORDER, width=1)
    d.text((M + 8, by + 6), "WHERE IT HAPPENED", font=F(SANS_B, 12), fill=NAVY)
    draw_map(d, M + 8, by + 26, mapw - 16, bh - 52)
    note = "11 is not pinned: tonight it flies by Earth."
    d.text((M + 8, by + bh - 20), note, font=F(COND_M, 10), fill=MUTED)

    ax = M + mapw + 6
    aw = W - M - ax
    d.rectangle([ax, by, ax + aw, by + bh], fill=CARD, outline=BORDER, width=1)
    d.text((ax + 8, by + 6), "ALSO ON THURSDAY 3 DECEMBER", font=F(SANS_B, 12), fill=NAVY)
    more = "32 MORE"
    mf = F(SANS_B, 10)
    mw = tw(d, more, mf) + 14
    d.rounded_rectangle([ax + aw - 8 - mw, by + 5, ax + aw - 8, by + 21], radius=8, fill=RED)
    d.text((ax + aw - 8 - mw + 7, by + 8), more, font=mf, fill=(255, 255, 255))
    d.line([ax + 8, by + 25, ax + aw - 8, by + 25], fill=BORDER, width=1)
    col_w = (aw - 24) / 2
    for idx, (place, head, src) in enumerate(ALSO):
        col, row = divmod(idx, 16)
        lx = ax + 8 + col * (col_w + 8)
        ly = by + 29 + row * 10.9
        size = 10
        while size >= 8.5:
            pf = F(XCOND_B, size)
            bf = F(XCOND_R, size)
            total = tw(d, place + " ", pf) + tw(d, head + " — " + src, bf)
            if total <= col_w:
                break
            size -= 0.5
        check(total <= col_w + 0.5, f"also line too wide: {place} {head}")
        d.text((lx, ly), place + " ", font=pf, fill=RED)
        d.text((lx + tw(d, place + " ", pf), ly), head + " — " + src, font=bf, fill=INK)

    # Date-check strip
    dy, dh = 922, 48
    d.rectangle([M, dy, W - M, dy + dh], fill=(253, 236, 234), outline=RED, width=1)
    prefix = "NOT 3 DECEMBER — LEFT OUT: "
    body = ("Buffett & Michael Caine died 1 Dec (tributes today) · Spain voted 29 Nov · "
            "Kim Keon Hee term upheld 19 Nov · UAE left Sudan Quad 2 Dec · "
            "Kim reached Beijing 1 Dec — today the visit ends · "
            "Kyiv was struck 2 Dec — today Kyiv counts the dead")
    pf2 = F(SANS_B, 10)
    bf2 = F(COND_M, 11)
    pw2 = tw(d, prefix, pf2)
    words = body.split()
    lines, cur, first = [], "", True
    for word in words:
        maxw = IW - 16 - pw2 if first else IW - 16
        trial = word if not cur else cur + " " + word
        if tw(d, trial, bf2) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur, first = word, False
    if cur:
        lines.append(cur)
    check(len(lines) <= 3, f"date-check needs {len(lines)} lines")
    d.text((M + 8, dy + 6), prefix, font=pf2, fill=RED_D)
    for i, ln in enumerate(lines):
        d.text((M + 8 + (pw2 if i == 0 else 0), dy + 6 + i * 13), ln, font=bf2, fill=INK)

    # Footer
    fy = 976
    left = ("Every story above happened or was first reported on Thursday "
            "3 December 2026 (any time zone). Scenes are drawn, not photographs.")
    right = ("CONFIRMED 2+ outlets · REPORTED one outlet · OFFICIAL authority’s word · "
             "TODAY happens today · FORECAST scheduled")
    draw_wrapped(d, M, fy, left, F(COND_M, 10), 495, 12, MUTED, 3, what="footer left")
    rlines = wrap(d, right, F(COND_M, 10), 495)
    check(len(rlines) <= 3, "footer right too long")
    for i, ln in enumerate(rlines):
        d.text((W - M - tw(d, ln, F(COND_M, 10)), fy + i * 12), ln,
               font=F(COND_M, 10), fill=MUTED)

    img.save(OUT, format="PNG", optimize=False, compress_level=6)
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
