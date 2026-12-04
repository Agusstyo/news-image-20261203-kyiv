#!/usr/bin/env python3
"""Compose the v7 front page for news-image-20261203.

Deterministic 1024x1024 newspaper front page for Thursday 3 December 2026.
v7 returns to the counted v5 structure (23 illustrated cards + 22 briefs,
45 stories) and attacks the remaining gap with execution quality rather
than more cards:

* a photoreal AI-illustrated Kyiv lead (dawn, rescuers, candle memorial)
  with a larger headline that owns the first read at thumbnail size;
* taller picture strips on every card (hero 130 px, sides 45 px, grid
  44 px, up from v5's 116/42/37) funded by a tighter masthead, stat
  band and briefs rail;
* five weak drawn panels replaced by focal-cropped AI illustrations
  (Mauritania boat, Nepal flood, Europa Clipper, Gaza tents, Sydney
  heatwave) and the remaining drawn scenes redrawn bolder and simpler
  so each panel reads at 300 px wide;
* verb-led headlines (facts, numbers and hedges unchanged from v5),
  a stacked headline-numbers band, gold rules under every picture,
  and measured-height asserts on every text block.

Story facts are the 3 December 2026 facts verified for the v5 edition;
nothing from 4 December is included. The six AI illustrations are
labelled as illustrations in the footer; they are not photographs.
Repeated runs produce byte-identical PNG output.
"""
import math
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

W = H = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
SCENES_DIR = os.path.join(HERE, "..", "news-image-20261203-scenes-v3")

# Palette: warm paper, deep navy masthead, signal red, gold accents.
PAPER = (246, 240, 227)
CARD = (255, 253, 247)
NAVY = (12, 30, 62)
NAVY2 = (20, 44, 88)
RED = (200, 28, 36)
RED_D = (148, 22, 30)
GOLD = (214, 162, 26)
GOLD_L = (248, 208, 100)
INK = (20, 20, 20)
BODY = (40, 40, 40)
MUTED = (90, 84, 74)
BORDER = (196, 184, 152)
CREAM = (246, 239, 221)
WHITE = (255, 255, 255)

PILL_FILL = {
    "CONFIRMED": (18, 116, 64),
    "REPORTED": (24, 94, 190),
    "FORECAST": (152, 110, 0),
    "OFFICIAL": (34, 48, 56),
}

FONT_DIR = "/usr/share/fonts/truetype"
SERIF_B = f"{FONT_DIR}/liberation/LiberationSerif-Bold.ttf"
SANS_B = f"{FONT_DIR}/noto/NotoSans-Bold.ttf"
COND_B = f"{FONT_DIR}/noto/NotoSans-CondensedBold.ttf"
COND_M = f"{FONT_DIR}/noto/NotoSans-CondensedMedium.ttf"
COND_R = f"{FONT_DIR}/noto/NotoSans-Condensed.ttf"
XCOND_B = f"{FONT_DIR}/noto/NotoSans-ExtraCondensedBold.ttf"
XCOND_M = f"{FONT_DIR}/noto/NotoSans-ExtraCondensedMedium.ttf"
XCOND_R = f"{FONT_DIR}/noto/NotoSans-ExtraCondensed.ttf"

_cache = {}
_photo_cache = {}


def F(path, size):
    size = int(round(size))
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def tw(d, text, font):
    return d.textlength(text, font=font)


def need(cond, msg):
    if not cond:
        raise AssertionError(msg)


def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if tw(d, trial, font) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    for ln in lines:
        need(tw(d, ln, font) <= maxw + 0.5, f"line too wide: {ln!r}")
    return lines


def text_block(d, x, y, text, font, maxw, lh, fill, max_lines, what):
    lines = wrap(d, text, font, maxw)
    need(len(lines) <= max_lines,
         f"{what} needs {len(lines)} lines > {max_lines}: {text!r}")
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=font, fill=fill)
    return y + len(lines) * lh


def pill(d, x_right, y, label, size=9):
    font = F(SANS_B, size)
    w = tw(d, label, font) + 16
    h = int(round(size)) + 7
    x0 = x_right - w
    d.rounded_rectangle([x0, y, x_right, y + h], radius=h // 2,
                        fill=PILL_FILL[label])
    d.text((x0 + (w - tw(d, label, font)) / 2, y + 3), label,
           font=font, fill=WHITE)
    return w


def num_disc(d, x, y, n, dia=26):
    d.ellipse([x + 1, y + 2, x + dia + 1, y + dia + 2], fill=(40, 36, 30))
    d.ellipse([x, y, x + dia, y + dia], fill=RED, outline=WHITE, width=2)
    font = F(SANS_B, 14 if dia >= 24 else 11)
    s = str(n)
    d.text((x + (dia - tw(d, s, font)) / 2, y + dia / 2 - 9), s,
           font=font, fill=WHITE)


def stat_tag(d, x_right, y_bottom, text, size=11):
    font = F(SANS_B, size)
    w = tw(d, text, font) + 14
    h = size + 7
    x0 = x_right - w
    y0 = y_bottom - h
    d.rectangle([x0, y0, x_right, y_bottom], fill=RED)
    d.text((x0 + 7, y0 + 3), text, font=font, fill=WHITE)


def src_line(d, x, y, inner_w, src, pill_label, src_size=9, pill_size=8.5):
    pf = F(SANS_B, pill_size)
    pw = tw(d, pill_label, pf) + 16
    sf = F(SANS_B, src_size)
    while tw(d, src, sf) + pw + 7 > inner_w and src_size > 6.5:
        src_size -= 0.5
        sf = F(SANS_B, src_size)
    need(tw(d, src, sf) + pw + 7 <= inner_w + 0.5,
         f"source+pill too wide: {src} / {pill_label}")
    d.text((x, y + 2), src, font=sf, fill=(94, 88, 78))
    pill(d, x + inner_w, y, pill_label, size=pill_size)


def load_photo(name):
    if name not in _photo_cache:
        path = os.path.join(SCENES_DIR, name)
        need(os.path.exists(path), f"scene photo missing: {path}")
        _photo_cache[name] = Image.open(path).convert("RGB")
    return _photo_cache[name]


def paste_photo(img, name, x, y, w, h, focal_y=0.5, focal_x=0.5):
    """Focal-crop a scene photo to the box and paste it, clipped."""
    src = load_photo(name)
    sw, sh = src.size
    target = w / h
    if sw / sh > target:
        cw = int(sh * target)
        cx = int((sw - cw) * focal_x)
        box = (cx, 0, cx + cw, sh)
    else:
        ch = int(sw / target)
        cy = int((sh - ch) * focal_y)
        box = (0, cy, sw, cy + ch)
    crop = src.crop(box).resize((int(w), int(h)), Image.LANCZOS)
    crop = ImageEnhance.Contrast(crop).enhance(1.06)
    crop = ImageEnhance.Color(crop).enhance(1.05)
    img.paste(crop, (int(x), int(y)))


# ------------------------------------------------------------------ stories
# Facts identical to v5; headlines reworded verb-first where the v5
# wording already supported it. Numbers and hedges are untouched.
HERO = dict(
    n=1, tag="UKRAINE · WAR",
    head="Kyiv counts 25 dead;\nembassy and opera hit",
    summ=("Wednesday's strikes hit the German embassy and the National "
          "Opera; 90+ hurt. Thursday: 4 more killed at an Obolon mall."),
    why="Strikes now hit embassies; NATO warns the war could spread.",
    src="BBC · REUTERS", pill="CONFIRMED", badge="25 KILLED",
)

SIDE = [
    dict(n=2, tag="CHINA · NORTH KOREA",
         head="Kim Jong Un ends China visit, heads home",
         summ=("Seoul's spy agency expected him back Thursday after talks "
               "with Xi; his first trip billed a 'state visit'."),
         src="YONHAP · NIS", pill="REPORTED", badge="VISIT ENDS"),
    dict(n=3, tag="GLOBAL · CLIMATE",
         head="November is first month past 2°C of warming",
         summ=("AFP analysis of Copernicus data; daily record of 2.24°C "
               "above 1850–1900 on 23 November."),
         src="AFP · COPERNICUS", pill="REPORTED", badge="+2°C"),
]

GRID = [
    dict(n=4, tag="AFRICA · MIGRATION", head="Up to 224 feared dead off Mauritania",
         summ="~395 left Senegal; 171 survived.",
         src="BBC", pill="REPORTED", badge="224 FEARED"),
    dict(n=5, tag="SAUDI ARABIA", head="Missile debris hits Riyadh tower",
         summ="Office block hit; four injured.",
         src="ARAB NEWS · SPA", pill="CONFIRMED", badge="4 INJURED"),
    dict(n=6, tag="UNITED STATES · TECH", head="Huang faces Senate over Nvidia chips",
         summ="Concedes some chips reached China.",
         src="FRANCE 24 · BLOOMBERG", pill="REPORTED", badge="CHIPS IN CHINA"),
    dict(n=7, tag="IRAN · ENERGY", head="Iran vows to break the US blockade",
         summ="Brent $96; Hormuz mine toll hits five.",
         src="TOI · GUARDIAN", pill="REPORTED", badge="BRENT $96"),
    dict(n=8, tag="VATICAN · WEST BANK", head="Pope condemns West Bank church attacks",
         summ="'Racist and anti-Christian,' says Leo XIV.",
         src="AP", pill="CONFIRMED", badge="LEO XIV"),
    dict(n=9, tag="SOUTH ASIA · DISASTER", head="Nepal flood toll climbs to 3,915",
         summ="August missing declared dead.",
         src="NEWSDAY", pill="REPORTED", badge="3,915"),
    dict(n=10, tag="SOUTH ASIA · DISASTER", head="Sri Lanka toll passes 350",
         summ="355 dead; 366 still missing.",
         src="DMC · ADA DERANA", pill="CONFIRMED", badge="355"),
    dict(n=11, tag="SPACE · SCIENCE", head="Europa Clipper skims past Earth tonight",
         summ="~3,200 km over the Atlantic tonight.",
         src="NASA JPL", pill="FORECAST", badge="20:14 UTC"),
    dict(n=12, tag="MIDDLE EAST · HUMANITARIAN", head="Storm floods 20,000+ Gaza tents",
         summ="1.5 million displaced in the camps.",
         src="REUTERS · MSF", pill="REPORTED", badge="20,000+"),
    dict(n=13, tag="MIDDLE EAST · LAW", head="UN: war crimes on both sides in Lebanon",
         summ="Reasonable grounds, says the UN.",
         src="UN · OHCHR", pill="OFFICIAL", badge="BOTH SIDES"),
    dict(n=14, tag="UKRAINE · WAR", head="Strike kills six at Kharkiv bus station",
         summ="Kharkiv strike kills six.",
         src="BBC", pill="REPORTED", badge="6 KILLED"),
    dict(n=15, tag="UNITED STATES · LAW", head="Epstein files bill passes Senate",
         summ="Passes the Senate unanimously.",
         src="AP", pill="REPORTED", badge="UNANIMOUS"),
    dict(n=16, tag="JAPAN · MARKETS", head="Yen breaks 160 to the dollar",
         summ="Katayama–Bessent call today.",
         src="REUTERS", pill="REPORTED", badge="160"),
    dict(n=17, tag="UNITED STATES · WEATHER", head="California storm dumps 10.3 inches",
         summ="1 presumed dead in the storm.",
         src="AP · NWS", pill="REPORTED", badge="10.3 IN"),
    dict(n=18, tag="AUSTRALIA · WEATHER", head="Heatwave pushes east to 37°C",
         summ="Sydney heatwave; fire bans.",
         src="BOM", pill="OFFICIAL", badge="37°C"),
    dict(n=19, tag="FOOTBALL", head="Haaland scores 178th City goal",
         summ="Passes Brook's record.",
         src="AP", pill="REPORTED", badge="178"),
    dict(n=20, tag="CHESS", head="Sindarov leads Gukesh",
         summ="Leads their match 4.5–2.5.",
         src="CHESS.COM", pill="REPORTED", badge="4.5–2.5"),
    dict(n=21, tag="CONGO · CONFLICT", head="Rebels hold S. Kivu towns",
         summ="6,000 fled the fighting.",
         src="REUTERS", pill="REPORTED", badge="6,000 FLED"),
    dict(n=22, tag="INDIA · POLITICS", head="850-seat Lok Sabha advances",
         summ="850-seat plan advances.",
         src="PTI", pill="REPORTED", badge="850 SEATS"),
    dict(n=23, tag="SPACE · DEFENCE", head="Pentagon confirms China orbital test",
         summ="Pentagon confirms the test.",
         src="PENTAGON", pill="OFFICIAL", badge="TEST CONFIRMED"),
]

BRIEFS = [
    ("CHERNIHIV", "Energy strike blacks out 200,000", "REUTERS"),
    ("WALL ST", "Dow futures −208 as AI stocks sold", "INVESTOPEDIA"),
    ("AUSTRALIA", "M5.3 quake shakes Mackay", "ABC AUSTRALIA"),
    ("JAPAN", "Rejects China's East China Sea claims", "SCMP · BLOOMBERG"),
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
    ("MEXICO", "Baja California floods; evacuations", "WIRES"),
    ("US DATA", "Jobless claims 08:30, ISM 10:00 ET today", "TODAY"),
    ("CLIMATE", "WMO: El Niño to last through March", "UN"),
    ("CAMBODIA", "3 ships with N. Korean cargo seized", "US DOC"),
    ("FALKANDS", "Tribunal rejects Argentina oil bid 18–3", "REUTERS"),
    ("GEMINIDS", "Peak Dec 13–14 under dark skies", "FORECAST"),
]

DATE_CHECK = (
    "Buffett & Michael Caine died 1 Dec (tributes today) · Spain voted 29 Nov · "
    "Kim Keon Hee term upheld 19 Nov · UAE left Sudan Quad 2 Dec · "
    "Kim reached Beijing 1 Dec — today the visit ends · "
    "Kyiv was struck 2 Dec — today Kyiv counts the dead"
)

# Photo panels: story number -> (file, focal_y, focal_x).
PHOTOS = {
    1: ("kyiv-v7.jpg", 0.52, 0.50),
    4: ("boat-v7.jpg", 0.46, 0.50),
    9: ("nepal-v7.jpg", 0.38, 0.50),
    11: ("clipper-v7.jpg", 0.40, 0.50),
    12: ("gaza-v7.jpg", 0.45, 0.42),
    18: ("sydney-v7.jpg", 0.48, 0.42),
}


# ------------------------------------------------------------------- scenes
# Drawn scenes use large shapes and strong contrast so each strip reads
# at thumbnail size. Photo panels are focal-cropped in paste_photo().

def _sky(d, x, y, w, h, top, bottom):
    d.rectangle([x, y, x + w, y + h * 0.55], fill=top)
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=bottom)


def _cloud(d, cx, cy, r, fill):
    for ox, oy, rr in ((0, 0, r), (-r * 0.9, r * 0.25, r * 0.75),
                       (r * 0.9, r * 0.25, r * 0.75), (0, r * 0.35, r * 0.8)):
        d.ellipse([cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr],
                  fill=fill)


def _flame(d, cx, base_y, fh, fw):
    d.polygon([(cx - fw, base_y), (cx, base_y - fh), (cx + fw, base_y)],
              fill=(232, 104, 24))
    d.polygon([(cx - fw * 0.55, base_y), (cx, base_y - fh * 0.62),
               (cx + fw * 0.55, base_y)], fill=(252, 210, 80))


def _waves(d, x, y, w, rows, gap, fill, amp=2.2):
    for i in range(rows):
        yy = y + i * gap
        pts = [(x + w * k / 12, yy + amp * math.sin(k * 1.6 + i))
               for k in range(13)]
        d.line(pts, fill=fill, width=2)


def _burst(d, cx, cy, r):
    for k in range(8):
        ang = k * math.pi / 4
        d.line([cx, cy, cx + r * math.cos(ang), cy + r * math.sin(ang)],
               fill=(255, 170, 50), width=3)
    d.ellipse([cx - r * 0.3, cy - r * 0.3, cx + r * 0.3, cy + r * 0.3],
              fill=(255, 232, 150))


def scene_kim_train(d, x, y, w, h):
    """Kim's armoured train leaving Beijing; NK + China flags, bolder."""
    _sky(d, x, y, w, h, (168, 214, 196), (232, 240, 214))
    d.polygon([(x, y + h * 0.62), (x + w * 0.30, y + h * 0.14),
               (x + w * 0.55, y + h * 0.62)], fill=(96, 136, 108))
    d.polygon([(x + w * 0.42, y + h * 0.62), (x + w * 0.70, y + h * 0.20),
               (x + w, y + h * 0.62)], fill=(72, 114, 88))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(182, 198, 172))
    tx, ty, twd, th = x + w * 0.06, y + h * 0.40, w * 0.72, h * 0.42
    d.rectangle([tx, ty, tx + twd, ty + th], fill=(18, 96, 52),
                outline=(10, 58, 32), width=2)
    d.rectangle([tx, ty + th * 0.56, tx + twd, ty + th * 0.76],
                fill=(244, 198, 72))
    d.rectangle([tx + twd * 0.84, ty - th * 0.18, tx + twd, ty + th],
                fill=(14, 84, 44), outline=(10, 58, 32), width=2)
    for i in range(6):
        wx = tx + twd * (0.05 + i * 0.125)
        d.rectangle([wx, ty + th * 0.14, wx + twd * 0.095, ty + th * 0.46],
                    fill=(216, 240, 248))
    for fx in (0.14, 0.38, 0.62, 0.90):
        cx = tx + twd * fx
        d.ellipse([cx - 6, ty + th - 2, cx + 6, ty + th + 10], fill=(30, 30, 30))
    d.line([x + w * 0.02, ty + th + 12, x + w * 0.88, ty + th + 12],
           fill=(70, 70, 70), width=3)
    for px, kind in ((x + w * 0.88, "nk"), (x + w * 0.04, "cn")):
        d.line([px, y + h * 0.06, px, y + h * 0.86], fill=(52, 52, 52), width=3)
    fw, fh = w * 0.11, h * 0.34
    fx0, fy0 = x + w * 0.88, y + h * 0.06
    d.rectangle([fx0, fy0, fx0 + fw, fy0 + fh], fill=WHITE,
                outline=(110, 110, 110), width=1)
    d.rectangle([fx0, fy0, fx0 + fw, fy0 + fh * 0.16], fill=(30, 74, 156))
    d.rectangle([fx0, fy0 + fh * 0.32, fx0 + fw, fy0 + fh * 0.68],
                fill=(202, 34, 40))
    d.rectangle([fx0, fy0 + fh * 0.84, fx0 + fw, fy0 + fh], fill=(30, 74, 156))
    d.ellipse([fx0 + fw * 0.08, fy0 + fh * 0.38, fx0 + fw * 0.46,
               fy0 + fh * 0.64], fill=WHITE)
    cx0, cy0 = x + w * 0.04, y + h * 0.06
    d.rectangle([cx0, cy0, cx0 + fw, cy0 + fh], fill=(208, 30, 38),
                outline=(110, 110, 110), width=1)
    sx, sy = cx0 + fw * 0.30, cy0 + fh * 0.32
    d.polygon([(sx, sy - 6), (sx + 2, sy - 1.7), (sx + 6, sy - 1.7),
               (sx + 2.6, sy + 1.5), (sx + 3.8, sy + 6), (sx, sy + 3.1),
               (sx - 3.8, sy + 6), (sx - 2.6, sy + 1.5), (sx - 6, sy - 1.7),
               (sx - 2, sy - 1.7)], fill=(252, 216, 70))


def scene_climate(d, x, y, w, h):
    """Warming bars crossing the 2C line, big thermometer."""
    _sky(d, x, y, w, h, (252, 238, 200), (252, 246, 222))
    base = y + h * 0.88
    d.line([x + w * 0.08, y + h * 0.10, x + w * 0.08, base], fill=(70, 70, 70), width=3)
    d.line([x + w * 0.08, base, x + w * 0.64, base], fill=(70, 70, 70), width=3)
    d.line([x + w * 0.08, y + h * 0.28, x + w * 0.64, y + h * 0.28],
           fill=(204, 34, 38), width=3)
    d.text((x + w * 0.09, y + h * 0.28 - 15), "2°C", font=F(SANS_B, 12),
           fill=(204, 34, 38))
    cols = [(52, 118, 184), (66, 152, 172), (232, 162, 48), (238, 110, 40),
            (212, 36, 32)]
    for i, c in enumerate(cols):
        bh = h * (0.16 + i * 0.16)
        bx = x + w * (0.14 + i * 0.102)
        d.rectangle([bx, base - bh, bx + w * 0.080, base], fill=c)
    tx = x + w * 0.76
    d.rounded_rectangle([tx - 8, y + h * 0.10, tx + 8, y + h * 0.68], radius=8,
                        fill=WHITE, outline=(70, 70, 70), width=2)
    d.rectangle([tx - 3.5, y + h * 0.24, tx + 3.5, y + h * 0.68],
                fill=(212, 36, 32))
    d.ellipse([tx - 13, y + h * 0.60, tx + 13, y + h * 0.88],
              fill=(212, 36, 32), outline=(70, 70, 70), width=2)
    gx, gy, gr = x + w * 0.91, y + h * 0.32, min(w, h) * 0.15
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(58, 132, 196),
              outline=(36, 88, 134), width=2)
    d.ellipse([gx - gr * 0.6, gy - gr * 0.5, gx - gr * 0.02, gy - gr * 0.02],
              fill=(84, 172, 100))
    d.ellipse([gx + gr * 0.08, gy + gr * 0.04, gx + gr * 0.58, gy + gr * 0.48],
              fill=(84, 172, 100))


def scene_riyadh(d, x, y, w, h):
    """Missile intercept over a Riyadh office tower at night."""
    _sky(d, x, y, w, h, (10, 18, 48), (26, 36, 74))
    for fx, fy in ((0.10, 0.16), (0.26, 0.34), (0.42, 0.12), (0.88, 0.32)):
        cx, cy = x + w * fx, y + h * fy
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=WHITE)
    tx, ty, twd, th = x + w * 0.54, y + h * 0.14, w * 0.30, h * 0.86
    d.rectangle([tx, ty, tx + twd, ty + th], fill=(108, 118, 134))
    d.polygon([(tx, ty), (tx + twd / 2, ty - h * 0.10), (tx + twd, ty)],
              fill=(80, 90, 106))
    for r in range(5):
        for c in range(3):
            wx = tx + twd * (0.13 + c * 0.29)
            wy = ty + th * (0.09 + r * 0.18)
            lit = (r * 3 + c) % 3 != 0
            d.rectangle([wx, wy, wx + twd * 0.17, wy + th * 0.10],
                        fill=(252, 212, 92) if lit else (60, 72, 92))
    cx, cy = tx + twd * 0.36, ty + th * 0.26
    d.line([x + w * 0.04, y + h * 0.88, cx, cy], fill=(255, 170, 70), width=4)
    d.line([x + w * 0.04, y + h * 0.88, cx, cy], fill=(255, 244, 200), width=2)
    _burst(d, cx, cy, min(w, h) * 0.22)


def scene_nvidia(d, x, y, w, h):
    """One huge AI chip before Senate columns (redrawn bold)."""
    _sky(d, x, y, w, h, (196, 224, 246), (228, 240, 250))
    cx = x + w * 0.28
    base_y = y + h * 0.86
    d.rectangle([cx - w * 0.26, base_y - h * 0.34, cx + w * 0.26, base_y],
                fill=(246, 244, 236), outline=(120, 120, 120), width=2)
    d.polygon([(cx - w * 0.28, base_y - h * 0.34), (cx, base_y - h * 0.54),
               (cx + w * 0.28, base_y - h * 0.34)], fill=(140, 110, 84))
    for i in range(5):
        px = cx - w * 0.20 + i * w * 0.10
        d.line([px, base_y - h * 0.30, px, base_y - h * 0.04],
               fill=(150, 150, 150), width=3)
    d.pieslice([cx - w * 0.16, base_y - h * 0.74, cx + w * 0.16, base_y - h * 0.42],
               start=180, end=360, fill=(70, 128, 168), outline=(50, 96, 130), width=2)
    d.rectangle([x, base_y, x + w, y + h], fill=(140, 176, 132))
    chs = min(w * 0.42, h * 0.80)
    chx, chy = x + w * 0.56, y + h * 0.10
    d.rectangle([chx, chy, chx + chs, chy + chs], fill=(14, 138, 62),
                outline=(8, 84, 38), width=3)
    d.rectangle([chx + chs * 0.26, chy + chs * 0.26, chx + chs * 0.74,
                 chy + chs * 0.74], fill=(10, 106, 48), outline=(190, 240, 200), width=2)
    for i in range(4):
        p = chx + chs * (0.14 + i * 0.24)
        d.line([p, chy - 7, p, chy], fill=(100, 100, 100), width=3)
        d.line([p, chy + chs, p, chy + chs + 7], fill=(100, 100, 100), width=3)
        q = chy + chs * (0.14 + i * 0.24)
        d.line([chx - 7, q, chx, q], fill=(100, 100, 100), width=3)
        d.line([chx + chs, q, chx + chs + 7, q], fill=(100, 100, 100), width=3)


def scene_hormuz(d, x, y, w, h):
    """Tanker in the Strait of Hormuz with sea mines."""
    _sky(d, x, y, w, h, (192, 226, 234), (218, 238, 240))
    d.polygon([(x, y + h * 0.20), (x + w * 0.22, y + h * 0.40),
               (x + w * 0.18, y + h), (x, y + h)], fill=(166, 134, 84),
              outline=(118, 94, 54), width=2)
    d.polygon([(x + w, y + h * 0.20), (x + w * 0.78, y + h * 0.40),
               (x + w * 0.82, y + h), (x + w, y + h)], fill=(166, 134, 84),
              outline=(118, 94, 54), width=2)
    d.rectangle([x + w * 0.18, y + h * 0.54, x + w * 0.82, y + h],
                fill=(20, 116, 142))
    _waves(d, x + w * 0.22, y + h * 0.80, w * 0.56, 2, h * 0.11, (150, 206, 232))
    hx, hy, hw = x + w * 0.26, y + h * 0.46, w * 0.48
    d.polygon([(hx, hy), (hx + hw * 0.86, hy), (hx + hw, hy + h * 0.11),
               (hx + hw * 0.88, hy + h * 0.22), (hx + hw * 0.10, hy + h * 0.22),
               (hx, hy + h * 0.11)], fill=(24, 24, 30))
    d.rectangle([hx + hw * 0.06, hy - h * 0.12, hx + hw * 0.80, hy],
                fill=(178, 40, 34))
    d.rectangle([hx + hw * 0.64, hy - h * 0.32, hx + hw * 0.86, hy - h * 0.12],
                fill=WHITE, outline=(96, 96, 96), width=2)
    d.rectangle([hx + hw * 0.69, hy - h * 0.26, hx + hw * 0.81, hy - h * 0.18],
                fill=(54, 90, 122))
    for fx in (0.36, 0.56):
        mx, my = x + w * fx, y + h * 0.86
        d.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=(30, 34, 38))
        for dx, dy in ((-9, 0), (9, 0), (0, -9), (0, 9)):
            d.line([mx, my, mx + dx, my + dy], fill=(30, 34, 38), width=3)


def scene_church(d, x, y, w, h):
    """Taybeh church with tall flames at its base; dove above."""
    _sky(d, x, y, w, h, (232, 212, 186), (244, 228, 200))
    _cloud(d, x + w * 0.78, y + h * 0.18, w * 0.05, (104, 98, 92))
    bx, by, bw, bh = x + w * 0.12, y + h * 0.32, w * 0.60, h * 0.60
    d.rectangle([bx, by + bh * 0.30, bx + bw, by + bh], fill=(252, 250, 244),
                outline=(136, 126, 106), width=2)
    d.polygon([(bx - 4, by + bh * 0.32), (bx + bw / 2, by),
               (bx + bw + 4, by + bh * 0.32)], fill=(152, 60, 50))
    tx = bx + bw * 0.37
    d.rectangle([tx, by - h * 0.16, tx + bw * 0.26, by + bh * 0.32],
                fill=(252, 250, 244), outline=(136, 126, 106), width=2)
    d.polygon([(tx - 3, by - h * 0.16), (tx + bw * 0.13, by - h * 0.30),
               (tx + bw * 0.26 + 3, by - h * 0.16)], fill=(152, 60, 50))
    cx = tx + bw * 0.13
    d.line([cx, by - h * 0.44, cx, by - h * 0.30], fill=(76, 56, 28), width=3)
    d.line([cx - 5, by - h * 0.40, cx + 5, by - h * 0.40], fill=(76, 56, 28), width=3)
    d.rectangle([bx + bw * 0.39, by + bh * 0.56, bx + bw * 0.61, by + bh],
                fill=(76, 56, 38))
    for fx in (0.06, 0.28, 0.50, 0.72, 0.94):
        _flame(d, bx + bw * fx, by + bh, h * 0.34, w * 0.034)
    dx, dy = x + w * 0.84, y + h * 0.50
    d.ellipse([dx - 11, dy - 5, dx + 11, dy + 6], fill=WHITE,
              outline=(138, 138, 138), width=2)
    d.polygon([(dx - 2, dy - 2), (dx - 17, dy - 15), (dx + 5, dy - 7)],
              fill=WHITE, outline=(138, 138, 138))
    d.ellipse([dx + 8, dy - 8, dx + 15, dy - 1], fill=WHITE,
              outline=(138, 138, 138), width=2)
    d.rectangle([x, y + h - 4, x + w, y + h], fill=(138, 122, 98))


def scene_srilanka(d, x, y, w, h):
    """Flooded houses under heavy rain."""
    _sky(d, x, y, w, h, (176, 198, 218), (196, 212, 226))
    for i in range(9):
        rx = x + w * (0.06 + i * 0.11)
        d.line([rx, y + h * 0.04, rx - 6, y + h * 0.32], fill=(84, 132, 180), width=3)
    wy = y + h * 0.50
    d.rectangle([x, wy, x + w, y + h], fill=(40, 112, 170))
    _waves(d, x, wy + 6, w, 3, h * 0.12, (162, 206, 240))
    for fx, fw in ((0.08, 0.32), (0.50, 0.36)):
        hx = x + w * fx
        hw = w * fw
        hy = wy - h * 0.20
        d.rectangle([hx, hy, hx + hw, wy + h * 0.12], fill=(250, 246, 234),
                    outline=(126, 116, 96), width=2)
        d.polygon([(hx - 4, hy), (hx + hw / 2, hy - h * 0.22), (hx + hw + 4, hy)],
                  fill=(162, 64, 50))
        d.rectangle([hx + hw * 0.37, hy + h * 0.06, hx + hw * 0.63, wy],
                    fill=(76, 56, 38))


def scene_scales(d, x, y, w, h):
    """Gold scales of justice on deep navy (redrawn for contrast)."""
    _sky(d, x, y, w, h, (16, 32, 68), (24, 44, 86))
    for fx, fy in ((0.08, 0.18), (0.90, 0.14), (0.82, 0.36), (0.14, 0.40)):
        cx0, cy0 = x + w * fx, y + h * fy
        d.ellipse([cx0 - 2, cy0 - 2, cx0 + 2, cy0 + 2], fill=(252, 216, 110))
    cx = x + w * 0.50
    top = y + h * 0.10
    gold = (232, 180, 56)
    d.line([cx, top, cx, y + h * 0.80], fill=gold, width=5)
    d.line([cx - w * 0.32, top + h * 0.10, cx + w * 0.32, top + h * 0.10],
           fill=gold, width=5)
    d.ellipse([cx - 6, top - 6, cx + 6, top + 6], fill=gold)
    for sgn in (-1, 1):
        px = cx + sgn * w * 0.32
        py = top + h * 0.10
        d.line([px, py, px - w * 0.10, py + h * 0.26], fill=gold, width=3)
        d.line([px, py, px + w * 0.10, py + h * 0.26], fill=gold, width=3)
        d.pieslice([px - w * 0.12, py + h * 0.16, px + w * 0.12, py + h * 0.36],
                   start=0, end=180, fill=gold)
    d.rectangle([cx - w * 0.12, y + h * 0.80, cx + w * 0.12, y + h * 0.88],
                fill=gold)
    d.rectangle([x + w * 0.06, y + h * 0.90, x + w * 0.94, y + h * 0.95],
                fill=(252, 216, 110))


def scene_bus_stop(d, x, y, w, h):
    """Kharkiv bus station strike: shelter, bus, blast."""
    _sky(d, x, y, w, h, (194, 214, 232), (220, 230, 238))
    _cloud(d, x + w * 0.74, y + h * 0.18, w * 0.045, (108, 112, 118))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(108, 102, 92))
    sx, sy, sw = x + w * 0.04, y + h * 0.30, w * 0.34
    d.rectangle([sx, sy, sx + sw, sy + h * 0.08], fill=(54, 84, 112))
    d.line([sx + 4, sy + h * 0.08, sx + 4, y + h * 0.78], fill=(54, 84, 112), width=3)
    d.line([sx + sw - 4, sy + h * 0.08, sx + sw - 4, y + h * 0.78],
           fill=(54, 84, 112), width=3)
    d.rectangle([sx + 5, sy + h * 0.36, sx + sw - 5, sy + h * 0.41],
                fill=(110, 84, 54))
    bx, by, bw, bh = x + w * 0.46, y + h * 0.34, w * 0.48, h * 0.38
    d.rectangle([bx, by, bx + bw, by + bh], fill=(232, 162, 36),
                outline=(140, 98, 16), width=2)
    d.rectangle([bx + bw * 0.77, by + bh * 0.10, bx + bw * 0.97, by + bh * 0.52],
                fill=(162, 202, 226))
    for i in range(3):
        wx = bx + bw * (0.05 + i * 0.22)
        d.rectangle([wx, by + bh * 0.14, wx + bw * 0.18, by + bh * 0.50],
                    fill=(162, 202, 226))
    for fx in (0.18, 0.78):
        cx = bx + bw * fx
        d.ellipse([cx - 7, by + bh - 3, cx + 7, by + bh + 11], fill=(28, 28, 28))
    _burst(d, x + w * 0.43, y + h * 0.54, min(w, h) * 0.24)


def scene_files(d, x, y, w, h):
    """Epstein files: big document stack before the Capitol dome."""
    _sky(d, x, y, w, h, (200, 224, 244), (228, 240, 250))
    cx = x + w * 0.74
    base_y = y + h * 0.86
    d.rectangle([cx - w * 0.23, base_y - h * 0.26, cx + w * 0.23, base_y],
                fill=(244, 242, 234), outline=(122, 122, 122), width=2)
    for i in range(5):
        px = cx - w * 0.18 + i * w * 0.09
        d.line([px, base_y - h * 0.22, px, base_y - h * 0.03],
               fill=(152, 152, 152), width=3)
    d.pieslice([cx - w * 0.14, base_y - h * 0.56, cx + w * 0.14, base_y - h * 0.26],
               start=180, end=360, fill=(136, 148, 162), outline=(104, 114, 126), width=2)
    d.rectangle([cx - 2, base_y - h * 0.64, cx + 2, base_y - h * 0.54],
                fill=(104, 114, 126))
    d.rectangle([x, base_y, x + w, y + h], fill=(134, 166, 128))
    fx, fy, fw, fh = x + w * 0.06, y + h * 0.24, w * 0.40, h * 0.62
    for i in range(3):
        ox, oy = i * 5, -i * 6
        d.rectangle([fx + ox, fy + oy, fx + fw + ox, fy + fh + oy],
                    fill=(252, 250, 242), outline=(128, 122, 106), width=2)
    top_x, top_y = fx + 10, fy - 12
    d.rectangle([top_x, top_y, top_x + fw * 0.56, top_y + fh * 0.18],
                fill=(204, 28, 36))
    d.text((top_x + 4, top_y + 3), "FILES", font=F(SANS_B, 10), fill=WHITE)
    for i in range(4):
        ly = top_y + fh * (0.32 + i * 0.16)
        d.line([top_x + 6, ly, top_x + fw - 6, ly], fill=(138, 138, 138), width=3)
    d.rectangle([top_x + fw * 0.16, top_y + fh * 0.36, top_x + fw * 0.54,
                 top_y + fh * 0.48], fill=(28, 28, 28))


def scene_yen(d, x, y, w, h):
    """Yen sliding past 160: thick falling line, big yen sign."""
    _sky(d, x, y, w, h, (234, 240, 250), (246, 248, 252))
    base = y + h * 0.88
    d.line([x + w * 0.09, y + h * 0.10, x + w * 0.09, base], fill=(70, 70, 70), width=3)
    d.line([x + w * 0.09, base, x + w * 0.94, base], fill=(70, 70, 70), width=3)
    d.line([x + w * 0.09, y + h * 0.52, x + w * 0.94, y + h * 0.52],
           fill=(204, 34, 38), width=3)
    d.text((x + w * 0.20, y + h * 0.52 - 16), "160", font=F(SANS_B, 13),
           fill=(204, 34, 38))
    pts = [(x + w * 0.13, y + h * 0.20), (x + w * 0.30, y + h * 0.30),
           (x + w * 0.44, y + h * 0.24), (x + w * 0.58, y + h * 0.40),
           (x + w * 0.72, y + h * 0.52), (x + w * 0.90, y + h * 0.70)]
    d.line(pts, fill=(20, 86, 186), width=5)
    for px, py in pts:
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(20, 86, 186))
    cx, cy, s = x + w * 0.82, y + h * 0.24, min(w, h) * 0.20
    d.line([cx - s * 0.5, cy - s * 0.5, cx, cy], fill=(204, 34, 38), width=4)
    d.line([cx + s * 0.5, cy - s * 0.5, cx, cy], fill=(204, 34, 38), width=4)
    d.line([cx, cy, cx, cy + s * 0.62], fill=(204, 34, 38), width=4)
    d.line([cx - s * 0.42, cy + s * 0.12, cx + s * 0.42, cy + s * 0.12],
           fill=(204, 34, 38), width=4)
    d.line([cx - s * 0.42, cy + s * 0.32, cx + s * 0.42, cy + s * 0.32],
           fill=(204, 34, 38), width=4)


def scene_california(d, x, y, w, h):
    """California storm: rain over a coastal house, rising water."""
    _sky(d, x, y, w, h, (162, 188, 212), (188, 208, 224))
    for fx in (0.24, 0.54, 0.82):
        _cloud(d, x + w * fx, y + h * 0.16, w * 0.055, (88, 98, 110))
    for i in range(10):
        rx = x + w * (0.04 + i * 0.105)
        d.line([rx, y + h * 0.28, rx - 7, y + h * 0.56], fill=(80, 128, 180), width=3)
    wy = y + h * 0.64
    d.rectangle([x, wy, x + w, y + h], fill=(38, 110, 166))
    _waves(d, x, wy + 5, w, 2, h * 0.11, (160, 204, 238))
    hx, hw, hy = x + w * 0.26, w * 0.46, wy - h * 0.26
    d.rectangle([hx, hy, hx + hw, wy + h * 0.07], fill=(250, 246, 234),
                outline=(124, 114, 94), width=2)
    d.polygon([(hx - 5, hy), (hx + hw / 2, hy - h * 0.22), (hx + hw + 5, hy)],
              fill=(132, 70, 50))
    d.rectangle([hx + hw * 0.40, hy + h * 0.08, hx + hw * 0.60, wy],
                fill=(74, 56, 38))
    d.rectangle([hx + hw * 0.09, hy + h * 0.08, hx + hw * 0.27, hy + h * 0.22],
                fill=(252, 216, 110))
    px = x + w * 0.87
    d.line([px, wy + h * 0.07, px - w * 0.06, y + h * 0.32], fill=(98, 74, 44), width=4)
    tx, ty = px - w * 0.06, y + h * 0.32
    for dx, dy in ((-16, -7), (-9, -14), (2, -15), (12, -9), (15, 0)):
        d.line([tx, ty, tx + dx, ty + dy], fill=(40, 132, 66), width=3)


def scene_football(d, x, y, w, h):
    """Haaland's record goal: big ball in the net."""
    _sky(d, x, y, w, h, (102, 178, 102), (82, 158, 82))
    for i in range(5):
        if i % 2 == 0:
            d.rectangle([x + w * i / 5, y, x + w * (i + 1) / 5, y + h],
                        fill=(92, 168, 92))
    gx, gy, gw, gh = x + w * 0.40, y + h * 0.10, w * 0.54, h * 0.72
    d.rectangle([gx, gy, gx + gw, gy + gh], outline=WHITE, width=4)
    for i in range(1, 5):
        lx = gx + gw * i / 5
        d.line([lx, gy, lx, gy + gh], fill=(220, 240, 220), width=2)
    for i in range(1, 4):
        ly = gy + gh * i / 4
        d.line([gx, ly, gx + gw, ly], fill=(220, 240, 220), width=2)
    bx, by, br = gx + gw * 0.78, gy + gh * 0.24, min(w, h) * 0.15
    d.ellipse([bx - br, by - br, bx + br, by + br], fill=WHITE,
              outline=(28, 28, 28), width=2)
    d.polygon([(bx, by - br * 0.4), (bx + br * 0.38, by - br * 0.12),
               (bx + br * 0.24, by + br * 0.32), (bx - br * 0.24, by + br * 0.32),
               (bx - br * 0.38, by - br * 0.12)], fill=(24, 24, 24))
    d.line([x + w * 0.08, y + h * 0.76, bx - br, by + br * 0.4],
           fill=(252, 242, 170), width=3)
    d.polygon([(x + w * 0.02, y + h * 0.80), (x + w * 0.16, y + h * 0.72),
               (x + w * 0.18, y + h * 0.84), (x + w * 0.03, y + h * 0.88)],
              fill=(24, 24, 28))


def scene_chess(d, x, y, w, h):
    """Sindarov-Gukesh: board fills the strip, king vs knight."""
    _sky(d, x, y, w, h, (232, 218, 188), (244, 232, 204))
    bs = min(w * 0.66, h * 0.92)
    bx, by = x + w * 0.06, y + (h - bs) / 2
    cell = bs / 4
    for r in range(4):
        for c in range(4):
            fill = (244, 234, 208) if (r + c) % 2 == 0 else (128, 92, 56)
            d.rectangle([bx + c * cell, by + r * cell, bx + (c + 1) * cell,
                         by + (r + 1) * cell], fill=fill)
    d.rectangle([bx, by, bx + bs, by + bs], outline=(76, 54, 28), width=3)
    kx, ky = bx + cell * 1.5, by + cell * 1.5
    d.rectangle([kx - cell * 0.24, ky - cell * 0.04, kx + cell * 0.24,
                 ky + cell * 0.40], fill=(252, 250, 244), outline=(76, 54, 28), width=2)
    d.line([kx, ky - cell * 0.36, kx, ky - cell * 0.04], fill=(76, 54, 28), width=3)
    d.line([kx - cell * 0.15, ky - cell * 0.25, kx + cell * 0.15, ky - cell * 0.25],
           fill=(76, 54, 28), width=3)
    nx, ny = x + w * 0.86, y + h * 0.50
    s = min(w, h) * 0.34
    d.polygon([(nx - s * 0.5, ny + s * 0.8), (nx - s * 0.5, ny - s * 0.1),
               (nx - s * 0.1, ny - s * 0.7), (nx + s * 0.4, ny - s * 0.5),
               (nx + s * 0.5, ny - s * 0.1), (nx + s * 0.2, ny + s * 0.1),
               (nx + s * 0.4, ny + s * 0.8)], fill=(28, 24, 22))
    d.ellipse([nx - 2, ny - s * 0.45, nx + 3, ny - s * 0.25], fill=WHITE)
    d.rectangle([nx - s * 0.6, ny + s * 0.8, nx + s * 0.6, ny + s * 0.98],
                fill=(28, 24, 22))


def scene_congo(d, x, y, w, h):
    """South Kivu: forest hills, fleeing figures with bundles."""
    _sky(d, x, y, w, h, (194, 224, 194), (220, 236, 208))
    d.polygon([(x, y + h * 0.62), (x + w * 0.30, y + h * 0.20),
               (x + w * 0.58, y + h * 0.62)], fill=(70, 128, 80))
    d.polygon([(x + w * 0.44, y + h * 0.62), (x + w * 0.74, y + h * 0.26),
               (x + w, y + h * 0.62)], fill=(52, 108, 66))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(140, 118, 80))
    d.polygon([(x + w * 0.28, y + h), (x + w * 0.52, y + h * 0.62),
               (x + w * 0.68, y + h * 0.62), (x + w * 0.60, y + h)],
              fill=(180, 152, 106))
    for fx, s in ((0.12, 1.1), (0.24, 0.9), (0.84, 1.0), (0.93, 0.8)):
        tx, ty = x + w * fx, y + h * 0.62
        d.line([tx, ty, tx, ty - h * 0.18 * s], fill=(84, 60, 34), width=3)
        d.ellipse([tx - w * 0.05 * s, ty - h * 0.34 * s, tx + w * 0.05 * s,
                   ty - h * 0.12 * s], fill=(34, 100, 48))
    for fx, fy in ((0.42, 0.72), (0.52, 0.79), (0.47, 0.89)):
        cx, cy = x + w * fx, y + h * fy
        d.ellipse([cx - 4, cy - 12, cx + 4, cy - 4], fill=(28, 22, 18))
        d.line([cx, cy - 4, cx, cy + 7], fill=(28, 22, 18), width=3)
        d.line([cx, cy + 7, cx - 5, cy + 15], fill=(28, 22, 18), width=3)
        d.line([cx, cy + 7, cx + 5, cy + 15], fill=(28, 22, 18), width=3)
        d.rectangle([cx - 6, cy - 18, cx + 6, cy - 12], fill=(204, 112, 36))


def scene_parliament(d, x, y, w, h):
    """India's parliament: saturated colonnade and dome (redrawn bold)."""
    _sky(d, x, y, w, h, (252, 222, 172), (252, 236, 200))
    sx, sy = x + w * 0.88, y + h * 0.20
    d.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], fill=(246, 158, 28))
    cx = x + w * 0.46
    base_y = y + h * 0.86
    d.rectangle([cx - w * 0.38, base_y - h * 0.34, cx + w * 0.38, base_y],
                fill=(240, 220, 182), outline=(138, 116, 80), width=2)
    for i in range(9):
        px = cx - w * 0.33 + i * w * 0.0825
        d.line([px, base_y - h * 0.29, px, base_y - h * 0.04],
               fill=(182, 152, 106), width=3)
    d.pieslice([cx - w * 0.19, base_y - h * 0.62, cx + w * 0.19, base_y - h * 0.30],
               start=180, end=360, fill=(206, 108, 56), outline=(150, 78, 36), width=2)
    d.rectangle([cx - 2.5, base_y - h * 0.71, cx + 2.5, base_y - h * 0.60],
                fill=(150, 78, 36))
    d.rectangle([x, base_y, x + w, y + h], fill=(132, 166, 116))
    d.rectangle([cx - w * 0.19, base_y - h * 0.34, cx + w * 0.19,
                 base_y - h * 0.29], fill=(242, 132, 40))
    d.rectangle([cx - w * 0.19, base_y - h * 0.09, cx + w * 0.19,
                 base_y - h * 0.04], fill=(40, 140, 70))


def scene_orbital(d, x, y, w, h):
    """Orbital weapon: satellite firing a beam at Earth."""
    _sky(d, x, y, w, h, (6, 12, 34), (12, 20, 50))
    for fx, fy in ((0.08, 0.14), (0.22, 0.36), (0.36, 0.10), (0.88, 0.12),
                   (0.94, 0.40), (0.66, 0.08)):
        cx0, cy0 = x + w * fx, y + h * fy
        d.ellipse([cx0 - 2, cy0 - 2, cx0 + 2, cy0 + 2], fill=WHITE)
    d.pieslice([x - w * 0.30, y + h * 0.56, x + w * 1.30, y + h * 2.10],
               start=180, end=360, fill=(34, 108, 190))
    d.ellipse([x + w * 0.24, y + h * 0.78, x + w * 0.48, y + h * 0.94],
              fill=(54, 152, 96))
    cx, cy = x + w * 0.52, y + h * 0.28
    d.rectangle([cx - w * 0.28, cy - h * 0.10, cx - w * 0.08, cy + h * 0.10],
                fill=(48, 100, 182), outline=(170, 202, 244), width=2)
    d.rectangle([cx + w * 0.08, cy - h * 0.10, cx + w * 0.28, cy + h * 0.10],
                fill=(48, 100, 182), outline=(170, 202, 244), width=2)
    d.rectangle([cx - w * 0.08, cy - h * 0.15, cx + w * 0.08, cy + h * 0.15],
                fill=(206, 210, 218), outline=(132, 138, 148), width=2)
    tx, ty = x + w * 0.36, y + h * 0.82
    d.polygon([(cx - 4, cy + h * 0.15), (cx + 4, cy + h * 0.15),
               (tx + 7, ty), (tx - 7, ty)], fill=(255, 84, 66))
    d.ellipse([tx - 10, ty - 5, tx + 10, ty + 6], fill=(255, 164, 100))


SCENES = {
    2: scene_kim_train, 3: scene_climate, 5: scene_riyadh, 6: scene_nvidia,
    7: scene_hormuz, 8: scene_church, 10: scene_srilanka, 13: scene_scales,
    14: scene_bus_stop, 15: scene_files, 16: scene_yen, 17: scene_california,
    19: scene_football, 20: scene_chess, 21: scene_congo,
    22: scene_parliament, 23: scene_orbital,
}


# ------------------------------------------------------------------- layout

def draw_picture(img, d, n, x, y, w, h):
    """Paste photo or drawn scene, then a gold rule under the picture."""
    if n in PHOTOS:
        name, fy, fx = PHOTOS[n]
        paste_photo(img, name, x, y, w, h, focal_y=fy, focal_x=fx)
    else:
        layer = Image.new("RGB", (int(w), int(h)), PAPER)
        SCENES[n](ImageDraw.Draw(layer), 0, 0, w, h)
        img.paste(layer, (int(x), int(y)))
    d.rectangle([x, y + h - 2, x + w, y + h], fill=GOLD)


def draw_hero(d, img, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=BORDER, width=1)
    d.rectangle([x, y, x + w, y + 3], fill=RED)
    sh = 130
    draw_picture(img, d, card["n"], x + 1, y + 4, w - 2, sh)
    num_disc(d, x + 8, y + 12, card["n"], dia=30)
    stat_tag(d, x + w - 8, y + 4 + sh - 8, card["badge"], size=13)
    px = x + 11
    iw = w - 22
    cy = y + 4 + sh + 4
    d.rectangle([px, cy + 1, px + 4, cy + 13], fill=RED)
    d.text((px + 9, cy), card["tag"], font=F(SANS_B, 11.5), fill=RED)
    cy += 13
    hf = F(SERIF_B, 42)
    for ln in card["head"].split("\n"):
        need(tw(d, ln, hf) <= iw + 0.5, f"hero headline line too wide: {ln!r}")
        d.text((px, cy), ln, font=hf, fill=INK)
        cy += 38
    cy += 1
    cy = text_block(d, px, cy, card["summ"], F(COND_M, 13.5), iw, 15, BODY, 2,
                    "hero summary")
    cy += 1
    label = "WHY IT MATTERS: "
    lf = F(SANS_B, 11)
    bf = F(COND_M, 12.5)
    lw = tw(d, label, lf)
    need(lw + tw(d, card["why"], bf) <= iw + 0.5, "hero why line too wide")
    d.text((px, cy), label, font=lf, fill=RED)
    d.text((px + lw, cy), card["why"], font=bf, fill=BODY)
    cy += 15
    need(cy + 18 <= y + h - 2, "hero content overflows card")
    src_line(d, px, y + h - 20, iw, card["src"], card["pill"],
             src_size=10, pill_size=9)


def draw_side(d, img, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=BORDER, width=1)
    sh = 45
    draw_picture(img, d, card["n"], x + 1, y + 1, w - 2, sh)
    num_disc(d, x + 6, y + 6, card["n"], dia=23)
    stat_tag(d, x + w - 6, y + 1 + sh - 6, card["badge"], size=9.5)
    px = x + 8
    iw = w - 16
    cy = y + 1 + sh + 3
    d.text((px, cy), card["tag"], font=F(SANS_B, 10), fill=RED)
    cy += 12
    cy = text_block(d, px, cy, card["head"], F(SERIF_B, 18), iw, 18.5, INK, 2,
                    f"side{card['n']} headline")
    cy += 1
    cy = text_block(d, px, cy, card["summ"], F(COND_M, 12), iw, 13.5, BODY, 2,
                    f"side{card['n']} summary")
    need(cy + 16 <= y + h - 2, f"side{card['n']} content overflows card")
    src_line(d, px, y + h - 19, iw, card["src"], card["pill"],
             src_size=9.5, pill_size=8.5)


def draw_grid_card(d, img, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=BORDER, width=1)
    sh = 44
    draw_picture(img, d, card["n"], x + 1, y + 1, w - 2, sh)
    num_disc(d, x + 5, y + 5, card["n"], dia=20)
    stat_tag(d, x + w - 5, y + 1 + sh - 5, card["badge"], size=8.5)
    px = x + 7
    iw = w - 14
    cy = y + 1 + sh + 2
    need(tw(d, card["tag"], F(SANS_B, 8.5)) <= iw, f"grid{card['n']} tag too wide")
    d.text((px, cy), card["tag"], font=F(SANS_B, 8.5), fill=RED)
    cy += 9
    cy = text_block(d, px, cy, card["head"], F(SERIF_B, 14.5), iw, 13.5, INK, 2,
                    f"grid{card['n']} headline")
    cy = text_block(d, px, cy, card["summ"], F(COND_R, 11), iw, 11, BODY, 1,
                    f"grid{card['n']} subline")
    need(cy + 15 <= y + h - 2, f"grid{card['n']} content overflows card")
    src_line(d, px, y + h - 18, iw, card["src"], card["pill"],
             src_size=8.5, pill_size=8)


def main():
    need(len(GRID) == 20, "need 20 grid cards")
    need(len(BRIEFS) == 22, "need 22 briefs")
    total = 1 + len(SIDE) + len(GRID) + len(BRIEFS)
    need(total == 45, f"need 45 stories, have {total}")
    need(len(PHOTOS) == 6, "need 6 photo panels")
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 12
    IW = W - 2 * M

    # Masthead (82 px: tighter than v5, funds taller pictures)
    d.rectangle([0, 0, W, 82], fill=NAVY)
    d.rectangle([0, 79, W, 82], fill=GOLD)
    d.text((M, 5), "THE WORLD IN ONE DAY", font=F(SANS_B, 11), fill=GOLD_L)
    title = "Thursday 3 December 2026"
    tf = F(SERIF_B, 43)
    need(tw(d, title, tf) <= 700, "masthead title too wide")
    d.text((M, 17), title, font=tf, fill=WHITE)
    r1 = "45 STORIES · 23 ILLUSTRATED"
    r2 = "EVERY STORY SOURCED · TIMES UTC"
    rf = F(SANS_B, 11)
    d.text((W - M - tw(d, r1, rf), 8), r1, font=rf, fill=WHITE)
    d.text((W - M - tw(d, r2, rf), 24), r2, font=rf, fill=GOLD_L)
    tab = "3 DECEMBER"
    tabf = F(SANS_B, 11)
    tabw = tw(d, tab, tabf) + 18
    d.rectangle([W - M - tabw, 42, W - M, 60], fill=RED)
    d.text((W - M - tabw + 9, 45.5), tab, font=tabf, fill=WHITE)
    ticker = ("Kyiv counts 25 dead · Kim leaves China · 224 feared dead off "
              "Mauritania · November past 2°C · Clipper passes Earth tonight")
    tkf = F(COND_M, 12)
    need(tw(d, ticker, tkf) <= 730, "ticker too wide")
    d.text((M, 62), ticker, font=tkf, fill=CREAM)

    # Hero row: photo-led hero left, two side leads stacked right
    hy, hh = 86, 296
    draw_hero(d, img, HERO, M, hy, 640, hh)
    sx = M + 640 + 6
    draw_side(d, img, SIDE[0], sx, hy, 354, 145)
    draw_side(d, img, SIDE[1], sx, hy + 151, 354, 145)

    # Headline-numbers band: stacked number over caption for clarity
    ny, nh = 386, 38
    d.rectangle([0, ny, W, ny + nh], fill=NAVY2)
    d.rectangle([0, ny + nh - 2, W, ny + nh], fill=GOLD)
    stats = [("25", "killed in Ukraine"), ("224", "feared dead at sea"),
             ("+2°C", "November warming"), ("20:14 UTC", "Clipper flyby"),
             ("355", "Sri Lanka dead"), ("3,915", "Nepal toll")]
    colw = IW / 6
    for i, (num, cap) in enumerate(stats):
        cx = M + colw * (i + 0.5)
        if i:
            d.line([M + colw * i, ny + 6, M + colw * i, ny + nh - 6],
                   fill=(90, 115, 160), width=1)
        nf = F(SANS_B, 17 if len(num) <= 5 else 14)
        cf = F(XCOND_M, 11)
        need(tw(d, num, nf) <= colw - 6, f"stat number too wide: {num}")
        need(tw(d, cap, cf) <= colw - 6, f"stat caption too wide: {cap}")
        d.text((cx - tw(d, num, nf) / 2, ny + 3), num, font=nf, fill=GOLD_L)
        d.text((cx - tw(d, cap, cf) / 2, ny + 22), cap, font=cf, fill=CREAM)

    # Illustrated grid 5 x 4 (44 px pictures, up from v5's 37)
    gy = 428
    col_xs = [12, 213, 414, 615, 816]
    col_ws = [195, 195, 195, 195, 196]
    for row in range(4):
        for col in range(5):
            draw_grid_card(d, img, GRID[row * 5 + col], col_xs[col],
                           gy + row * 115, col_ws[col], 112)

    # Briefs rail: 22 one-line briefs in four columns
    by, bh = 895, 76
    d.rectangle([M, by, W - M, by + bh], fill=CARD, outline=BORDER, width=1)
    d.rectangle([M, by, W - M, by + 18], fill=NAVY2)
    d.text((M + 8, by + 3), "ALSO ON THURSDAY 3 DECEMBER",
           font=F(SANS_B, 11), fill=WHITE)
    more = "22 MORE STORIES"
    mf = F(SANS_B, 9)
    d.text((W - M - 8 - tw(d, more, mf), by + 4.5), more, font=mf, fill=GOLD_L)
    col_w = (IW - 40) / 4
    for idx, (place, head, src) in enumerate(BRIEFS):
        col, row = divmod(idx, 6)
        lx = M + 8 + col * (col_w + 8)
        ly = by + 21 + row * 9.2
        line = head + " — " + src
        size = 10.5
        while size >= 9:
            pf = F(XCOND_B, size)
            bf = F(XCOND_R, size)
            if tw(d, place + " ", pf) + tw(d, line, bf) <= col_w:
                break
            size -= 0.5
        need(tw(d, place + " ", pf) + tw(d, line, bf) <= col_w + 0.5,
             f"brief too wide: {place} {head}")
        d.text((lx, ly), place + " ", font=pf, fill=RED)
        d.text((lx + tw(d, place + " ", pf), ly), line, font=bf, fill=INK)

    # Date-check strip
    dy, dh = 975, 26
    d.rectangle([M, dy, W - M, dy + dh], fill=(253, 236, 234), outline=RED, width=1)
    prefix = "NOT 3 DECEMBER — LEFT OUT: "
    pf2 = F(SANS_B, 10)
    bf2 = F(COND_M, 11.5)
    pw2 = tw(d, prefix, pf2)
    words = DATE_CHECK.split()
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
    need(len(lines) <= 2, f"date-check needs {len(lines)} lines")
    d.text((M + 8, dy + 2), prefix, font=pf2, fill=RED_D)
    for i, ln in enumerate(lines):
        d.text((M + 8 + (pw2 if i == 0 else 0), dy + 2 + i * 12), ln,
               font=bf2, fill=INK)

    # Footer
    fy = 1006
    left = ("All stories happened or were first reported Thu 3 Dec 2026 · "
            "Lead + 5 panels AI-illustrated, not photos")
    right = ("CONFIRMED 2+ outlets · REPORTED one outlet · OFFICIAL authority "
             "· FORECAST scheduled")
    ff = F(COND_M, 11)
    need(tw(d, left, ff) <= 510, "footer left too wide")
    need(tw(d, right, ff) <= 490, "footer right too wide")
    d.text((M, fy), left, font=ff, fill=MUTED)
    d.text((W - M - tw(d, right, ff), fy), right, font=ff, fill=MUTED)

    img.save(OUT, format="PNG", optimize=False, compress_level=6)
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
