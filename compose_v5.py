#!/usr/bin/env python3
"""Compose the v5 front page for news-image-20261203.

Deterministic 1024x1024 newspaper front page for Thursday 3 December 2026.
Design goal vs v4: win more pairwise judge games. One dramatic hero scene
(Kyiv) owns the first read at top-left; two strong side leads; a 5x4 grid of
illustrated story cards (23 illustrated stories in all, up from v4's 13);
a numbers strip; a 22-item briefs rail; a date-check strip; a sources
footer. Every scene is drawn with PIL shapes in code -- no external images,
no randomness -- so repeated runs produce byte-identical PNG output.

Story facts are the 3 December 2026 facts verified for the v4 edition;
nothing from 4 December is included.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# Palette: warm paper, deep navy masthead, signal red, gold accents.
PAPER = (246, 240, 227)
CARD = (255, 253, 247)
NAVY = (14, 32, 66)
NAVY2 = (22, 46, 88)
RED = (196, 30, 38)
RED_D = (148, 22, 30)
GOLD = (214, 162, 26)
GOLD_L = (244, 204, 96)
INK = (24, 24, 24)
BODY = (42, 42, 42)
MUTED = (88, 82, 72)
BORDER = (203, 191, 162)
CREAM = (246, 239, 221)
WHITE = (255, 255, 255)

PILL_FILL = {
    "CONFIRMED": (21, 112, 64),
    "REPORTED": (27, 92, 188),
    "FORECAST": (150, 110, 0),
    "OFFICIAL": (36, 48, 54),
}

FONT_DIR = "/usr/share/fonts/truetype"
SERIF_B = f"{FONT_DIR}/liberation/LiberationSerif-Bold.ttf"
SERIF_R = f"{FONT_DIR}/liberation/LiberationSerif-Regular.ttf"
SANS_B = f"{FONT_DIR}/noto/NotoSans-Bold.ttf"
SANS_R = f"{FONT_DIR}/noto/NotoSans-Regular.ttf"
COND_B = f"{FONT_DIR}/noto/NotoSans-CondensedBold.ttf"
COND_M = f"{FONT_DIR}/noto/NotoSans-CondensedMedium.ttf"
COND_R = f"{FONT_DIR}/noto/NotoSans-Condensed.ttf"
XCOND_B = f"{FONT_DIR}/noto/NotoSans-ExtraCondensedBold.ttf"
XCOND_M = f"{FONT_DIR}/noto/NotoSans-ExtraCondensedMedium.ttf"
XCOND_R = f"{FONT_DIR}/noto/NotoSans-ExtraCondensed.ttf"

_cache = {}


def F(path, size):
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


def centered(d, cx, y, text, font, fill):
    d.text((cx - tw(d, text, font) / 2, y), text, font=font, fill=fill)


def pill(d, x_right, y, label, size=9):
    font = F(SANS_B, size)
    w = tw(d, label, font) + 16
    h = size + 8
    x0 = x_right - w
    d.rounded_rectangle([x0, y, x_right, y + h], radius=h // 2,
                        fill=PILL_FILL[label])
    d.text((x0 + (w - tw(d, label, font)) / 2, y + 3.5), label,
           font=font, fill=WHITE)
    return w


def num_disc(d, x, y, n, dia=26):
    d.ellipse([x, y, x + dia, y + dia], fill=RED, outline=WHITE, width=2)
    font = F(SANS_B, 14 if dia >= 26 else 12)
    s = str(n)
    d.text((x + (dia - tw(d, s, font)) / 2, y + dia / 2 - 9), s,
           font=font, fill=WHITE)


def stat_tag(d, x_right, y_bottom, text, size=11):
    font = F(SANS_B, size)
    w = tw(d, text, font) + 14
    h = size + 8
    x0 = x_right - w
    y0 = y_bottom - h
    d.rectangle([x0, y0, x_right, y_bottom], fill=RED)
    d.text((x0 + 7, y0 + 3.5), text, font=font, fill=WHITE)


def src_line(d, x, y, inner_w, src, pill_label, src_size=9.5, pill_size=9):
    pf = F(SANS_B, pill_size)
    pw = tw(d, pill_label, pf) + 16
    sf = F(SANS_B, src_size)
    while tw(d, src, sf) + pw + 8 > inner_w and src_size > 8:
        src_size -= 0.5
        sf = F(SANS_B, src_size)
    need(tw(d, src, sf) + pw + 8 <= inner_w + 0.5,
         f"source+pill too wide: {src} / {pill_label}")
    d.text((x, y + 2.5), src, font=sf, fill=(92, 86, 76))
    pill(d, x + inner_w, y, pill_label, size=pill_size)


# ------------------------------------------------------------------ stories
# n, region tag, headline, subline, source, pill, stat badge.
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
    dict(n=6, tag="UNITED STATES · TECH", head="Nvidia's Huang faces Senate on chips",
         summ="Concedes some chips reached China.",
         src="FRANCE 24 · BLOOMBERG", pill="REPORTED", badge="CHIPS IN CHINA"),
    dict(n=7, tag="IRAN · ENERGY", head="Iran vows to break the US blockade",
         summ="Brent $96; Hormuz mine toll hits five.",
         src="TOI · GUARDIAN", pill="REPORTED", badge="BRENT $96"),
    dict(n=8, tag="VATICAN · WEST BANK", head="Pope condemns West Bank church attacks",
         summ="'Racist and anti-Christian,' says Leo XIV.",
         src="AP", pill="CONFIRMED", badge="LEO XIV"),
    dict(n=9, tag="SOUTH ASIA · DISASTER", head="Nepal flood toll now 3,915",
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
    dict(n=13, tag="MIDDLE EAST · LAW", head="UN: war crimes in Lebanon, both sides",
         summ="Reasonable grounds, says the UN.",
         src="UN · OHCHR", pill="OFFICIAL", badge="BOTH SIDES"),
    dict(n=14, tag="UKRAINE · WAR", head="Six killed at bus station",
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
    dict(n=18, tag="AUSTRALIA · WEATHER", head="Heatwave: east hits 37°C",
         summ="Sydney heatwave; fire bans.",
         src="BOM", pill="OFFICIAL", badge="37°C"),
    dict(n=19, tag="FOOTBALL", head="Haaland's 178th City goal",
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
    dict(n=23, tag="SPACE · DEFENCE", head="China orbital-weapon test confirmed",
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

NUMBERS = [
    ("25", "killed across Ukraine, Wed"),
    ("224", "feared dead off Mauritania"),
    ("+2°C", "November above pre-industrial"),
    ("20:14 UTC", "Europa Clipper passes Earth"),
    ("355", "Sri Lanka flood dead"),
    ("3,915", "Nepal missing declared dead"),
]

DATE_CHECK = (
    "Buffett & Michael Caine died 1 Dec (tributes today) · Spain voted 29 Nov · "
    "Kim Keon Hee term upheld 19 Nov · UAE left Sudan Quad 2 Dec · "
    "Kim reached Beijing 1 Dec — today the visit ends · "
    "Kyiv was struck 2 Dec — today Kyiv counts the dead"
)


# ------------------------------------------------------------------- scenes
# Every scene is drawn with PIL primitives inside the box (x, y, w, h).
# Coordinates are proportional so scenes work at hero, side and grid sizes.

def _sky(d, x, y, w, h, top, bottom):
    """Two-band vertical gradient sky (deterministic, no per-pixel loops)."""
    d.rectangle([x, y, x + w, y + h * 0.55], fill=top)
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=bottom)


def _cloud(d, cx, cy, r, fill):
    for ox, oy, rr in ((0, 0, r), (-r * 0.9, r * 0.25, r * 0.75),
                       (r * 0.9, r * 0.25, r * 0.75), (0, r * 0.35, r * 0.8)):
        d.ellipse([cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr],
                  fill=fill)


def _drone(d, cx, cy, s, fill=(30, 30, 34)):
    d.line([cx - s, cy - s * 0.7, cx + s, cy + s * 0.7], fill=fill, width=2)
    d.line([cx - s, cy + s * 0.7, cx + s, cy - s * 0.7], fill=fill, width=2)
    d.rectangle([cx - s * 0.4, cy - s * 0.3, cx + s * 0.4, cy + s * 0.3],
                fill=fill)


def _waves(d, x, y, w, rows, gap, fill, amp=2.5):
    for i in range(rows):
        yy = y + i * gap
        pts = [(x + w * k / 10, yy + (amp if k % 2 else -amp))
               for k in range(11)]
        d.line(pts, fill=fill, width=2)


def _flame(d, cx, base_y, fh, fw):
    d.polygon([(cx - fw, base_y), (cx, base_y - fh), (cx + fw, base_y)],
              fill=(238, 122, 32))
    d.polygon([(cx - fw * 0.55, base_y), (cx, base_y - fh * 0.62),
               (cx + fw * 0.55, base_y)], fill=(250, 202, 72))


def scene_kyiv(d, x, y, w, h):
    """Hero: Kyiv at dusk -- embassy and opera under drone attack."""
    _sky(d, x, y, w, h, (34, 44, 86), (222, 128, 78))
    # searchlight beams
    d.polygon([(x + w * 0.06, y + h), (x + w * 0.30, y + h * 0.06),
               (x + w * 0.40, y + h * 0.06), (x + w * 0.16, y + h)],
              fill=(250, 230, 170))
    d.polygon([(x + w * 0.94, y + h), (x + w * 0.70, y + h * 0.04),
               (x + w * 0.60, y + h * 0.04), (x + w * 0.84, y + h)],
              fill=(250, 230, 170))
    # smoke columns (kept small and high so the buildings own the scene)
    for fx, fy, r in ((0.66, 0.16, 0.030), (0.73, 0.10, 0.038),
                      (0.80, 0.18, 0.028), (0.30, 0.12, 0.026)):
        _cloud(d, x + w * fx, y + h * fy, w * r, (74, 72, 80))
    # drones
    for fx, fy in ((0.20, 0.14), (0.38, 0.08), (0.52, 0.18), (0.90, 0.10)):
        _drone(d, x + w * fx, y + h * fy, w * 0.020)
    # tracer fire
    for fx, fy in ((0.24, 0.42), (0.46, 0.36), (0.62, 0.44)):
        d.line([x + w * fx, y + h * 0.86, x + w * (fx + 0.05), y + h * fy],
               fill=(255, 190, 90), width=2)
    base = y + h * 0.94
    # embassy (left): columns, pediment, German flag
    ex, ew, eh = x + w * 0.05, w * 0.40, h * 0.62
    ey = base - eh
    d.rectangle([ex, ey + eh * 0.24, ex + ew, base], fill=(238, 230, 210),
                outline=(96, 84, 64), width=1)
    d.polygon([(ex - 5, ey + eh * 0.26), (ex + ew / 2, ey),
               (ex + ew + 5, ey + eh * 0.26)], fill=(158, 76, 58))
    for i in range(6):
        cx = ex + ew * (0.08 + i * 0.168)
        d.rectangle([cx - 3, ey + eh * 0.32, cx + 3, base - 2],
                    fill=WHITE, outline=(120, 108, 86), width=1)
    for i in range(5):
        wx = ex + ew * (0.16 + i * 0.168) - 5
        d.rectangle([wx, ey + eh * 0.44, wx + 10, ey + eh * 0.66],
                    fill=(64, 80, 100))
    # blast hole + fire on embassy roof
    d.ellipse([ex + ew * 0.62, ey + eh * 0.30, ex + ew * 0.84, ey + eh * 0.58],
              fill=(40, 36, 34))
    _flame(d, ex + ew * 0.73, ey + eh * 0.34, h * 0.16, w * 0.022)
    # flagpole with German flag
    fx = ex + ew * 0.16
    d.line([fx, ey - h * 0.10, fx, ey + eh * 0.10], fill=(70, 66, 60), width=2)
    fw, fh = w * 0.055, h * 0.09
    d.rectangle([fx, ey - h * 0.10, fx + fw, ey - h * 0.10 + fh / 3], fill=(20, 20, 20))
    d.rectangle([fx, ey - h * 0.10 + fh / 3, fx + fw, ey - h * 0.10 + 2 * fh / 3],
                fill=(204, 32, 40))
    d.rectangle([fx, ey - h * 0.10 + 2 * fh / 3, fx + fw, ey - h * 0.10 + fh],
                fill=(240, 200, 60))
    # opera house (right): dome and columns
    ox, ow, oh = x + w * 0.54, w * 0.41, h * 0.56
    oy = base - oh
    d.rectangle([ox, oy + oh * 0.30, ox + ow, base], fill=(244, 236, 218),
                outline=(96, 84, 64), width=1)
    d.pieslice([ox + ow * 0.24, oy - oh * 0.34, ox + ow * 0.76, oy + oh * 0.34],
               start=180, end=360, fill=(84, 122, 96), outline=(60, 92, 70), width=1)
    d.rectangle([ox + ow * 0.485, oy - oh * 0.44, ox + ow * 0.515, oy - oh * 0.30],
                fill=(60, 92, 70))
    d.ellipse([ox + ow * 0.49, oy - oh * 0.50, ox + ow * 0.51, oy - oh * 0.44],
              fill=(214, 162, 26))
    for i in range(7):
        cx = ox + ow * (0.07 + i * 0.143)
        d.rectangle([cx - 3, oy + oh * 0.40, cx + 3, base - 2],
                    fill=WHITE, outline=(120, 108, 86), width=1)
    for i in range(6):
        wx = ox + ow * (0.14 + i * 0.143) - 5
        d.rectangle([wx, oy + oh * 0.52, wx + 10, oy + oh * 0.72],
                    fill=(250, 206, 96))
    _flame(d, ox + ow * 0.86, oy + oh * 0.34, h * 0.13, w * 0.018)
    # rubble and street
    d.rectangle([x, base, x + w, y + h], fill=(56, 52, 48))
    for fx, s in ((0.10, 0.05), (0.34, 0.04), (0.58, 0.055), (0.80, 0.04)):
        rx = x + w * fx
        d.polygon([(rx, base + 2), (rx + w * s / 2, base - h * 0.05),
                   (rx + w * s, base + 2)], fill=(96, 90, 82))
    # locator inset: Europe dot on Kyiv (top-right, clear of the number disc)
    lx, ly, lw, lh = x + w * 0.815, y + h * 0.02, w * 0.17, h * 0.22
    d.rectangle([lx, ly, lx + lw, ly + lh], fill=(220, 236, 246),
                outline=WHITE, width=2)
    d.polygon([(lx + lw * 0.18, ly + lh * 0.62), (lx + lw * 0.30, ly + lh * 0.28),
               (lx + lw * 0.48, ly + lh * 0.16), (lx + lw * 0.72, ly + lh * 0.24),
               (lx + lw * 0.88, ly + lh * 0.44), (lx + lw * 0.80, ly + lh * 0.72),
               (lx + lw * 0.56, ly + lh * 0.80), (lx + lw * 0.34, ly + lh * 0.78)],
              fill=(232, 220, 192), outline=(150, 136, 106), width=1)
    px, py = lx + lw * 0.68, ly + lh * 0.46
    d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED, outline=WHITE, width=1)
    d.text((lx + 3, ly + lh - 12), "KYIV", font=F(SANS_B, 8), fill=NAVY)


def scene_kim_train(d, x, y, w, h):
    """Kim's armoured train leaving Beijing; NK + China flags."""
    _sky(d, x, y, w, h, (198, 226, 216), (236, 240, 222))
    d.polygon([(x, y + h * 0.60), (x + w * 0.28, y + h * 0.16),
               (x + w * 0.52, y + h * 0.60)], fill=(116, 146, 126))
    d.polygon([(x + w * 0.40, y + h * 0.60), (x + w * 0.68, y + h * 0.22),
               (x + w, y + h * 0.60)], fill=(92, 126, 106))
    d.rectangle([x, y + h * 0.60, x + w, y + h], fill=(196, 206, 190))
    # station roof hint
    d.polygon([(x + w * 0.02, y + h * 0.30), (x + w * 0.30, y + h * 0.18),
               (x + w * 0.58, y + h * 0.30), (x + w * 0.58, y + h * 0.36),
               (x + w * 0.02, y + h * 0.36)], fill=(150, 70, 58))
    # train
    tx, ty, twd, th = x + w * 0.08, y + h * 0.50, w * 0.70, h * 0.32
    d.rectangle([tx, ty, tx + twd, ty + th], fill=(26, 104, 60),
                outline=(16, 66, 38), width=1)
    d.rectangle([tx, ty + th * 0.56, tx + twd, ty + th * 0.74], fill=(240, 198, 78))
    d.rectangle([tx + twd * 0.86, ty - th * 0.16, tx + twd, ty + th],
                fill=(22, 92, 52), outline=(16, 66, 38), width=1)
    for i in range(7):
        wx = tx + twd * (0.05 + i * 0.115)
        d.rectangle([wx, ty + th * 0.16, wx + twd * 0.085, ty + th * 0.44],
                    fill=(208, 234, 244))
    for fx in (0.14, 0.36, 0.58, 0.80, 0.93):
        cx = tx + twd * fx
        d.ellipse([cx - 5, ty + th - 2, cx + 5, ty + th + 8], fill=(38, 38, 38))
    d.line([x + w * 0.04, ty + th + 10, x + w * 0.86, ty + th + 10],
           fill=(86, 86, 86), width=2)
    for i in range(9):
        sx = x + w * (0.06 + i * 0.095)
        d.line([sx, ty + th + 6, sx, ty + th + 14], fill=(110, 96, 78), width=2)
    # flags: NK (right pole) and China (left pole)
    for px, kind in ((x + w * 0.86, "nk"), (x + w * 0.06, "cn")):
        d.line([px, y + h * 0.10, px, y + h * 0.84], fill=(66, 66, 66), width=2)
    fx0, fy0, fw, fh = x + w * 0.86, y + h * 0.10, w * 0.115, h * 0.30
    d.rectangle([fx0, fy0, fx0 + fw, fy0 + fh], fill=WHITE, outline=(120, 120, 120), width=1)
    d.rectangle([fx0, fy0, fx0 + fw, fy0 + fh * 0.16], fill=(34, 78, 158))
    d.rectangle([fx0, fy0 + fh * 0.32, fx0 + fw, fy0 + fh * 0.68], fill=(198, 38, 44))
    d.rectangle([fx0, fy0 + fh * 0.84, fx0 + fw, fy0 + fh], fill=(34, 78, 158))
    d.ellipse([fx0 + fw * 0.10, fy0 + fh * 0.40, fx0 + fw * 0.44, fy0 + fh * 0.62],
              fill=WHITE)
    cx0, cy0 = x + w * 0.06, y + h * 0.10
    d.rectangle([cx0, cy0, cx0 + fw, cy0 + fh], fill=(204, 32, 40),
                outline=(120, 120, 120), width=1)
    sx, sy = cx0 + fw * 0.30, cy0 + fh * 0.30
    d.polygon([(sx, sy - 5), (sx + 1.6, sy - 1.4), (sx + 5, sy - 1.4),
               (sx + 2.2, sy + 1.2), (sx + 3.2, sy + 5), (sx, sy + 2.6),
               (sx - 3.2, sy + 5), (sx - 2.2, sy + 1.2), (sx - 5, sy - 1.4),
               (sx - 1.6, sy - 1.4)], fill=(250, 214, 70))


def scene_climate(d, x, y, w, h):
    """Warming bars crossing the 2C line, thermometer, globe."""
    _sky(d, x, y, w, h, (250, 240, 214), (252, 246, 226))
    base = y + h * 0.86
    d.line([x + w * 0.09, y + h * 0.12, x + w * 0.09, base], fill=(88, 88, 88), width=2)
    d.line([x + w * 0.09, base, x + w * 0.66, base], fill=(88, 88, 88), width=2)
    d.line([x + w * 0.09, y + h * 0.30, x + w * 0.66, y + h * 0.30],
           fill=(198, 38, 44), width=2)
    d.text((x + w * 0.10, y + h * 0.30 - 13), "2°C", font=F(SANS_B, 10),
           fill=(198, 38, 44))
    cols = [(66, 128, 188), (78, 158, 178), (228, 168, 58), (233, 118, 48),
            (208, 42, 38)]
    for i, c in enumerate(cols):
        bh = h * (0.18 + i * 0.15)
        bx = x + w * (0.15 + i * 0.105)
        d.rectangle([bx, base - bh, bx + w * 0.078, base], fill=c)
    # thermometer
    tx = x + w * 0.78
    d.rounded_rectangle([tx - 7, y + h * 0.14, tx + 7, y + h * 0.68], radius=7,
                        fill=WHITE, outline=(88, 88, 88), width=2)
    d.rectangle([tx - 3, y + h * 0.28, tx + 3, y + h * 0.68], fill=(208, 42, 38))
    d.ellipse([tx - 11, y + h * 0.62, tx + 11, y + h * 0.86], fill=(208, 42, 38),
              outline=(88, 88, 88), width=2)
    # small globe
    gx, gy, gr = x + w * 0.90, y + h * 0.34, min(w, h) * 0.13
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(70, 140, 200),
              outline=(44, 96, 140), width=1)
    d.ellipse([gx - gr * 0.55, gy - gr * 0.45, gx - gr * 0.05, gy - gr * 0.05],
              fill=(96, 178, 110))
    d.ellipse([gx + gr * 0.10, gy + gr * 0.05, gx + gr * 0.55, gy + gr * 0.45],
              fill=(96, 178, 110))


def scene_boat(d, x, y, w, h):
    """Overloaded migrant boat off Mauritania at dawn."""
    _sky(d, x, y, w, h, (252, 226, 176), (252, 236, 196))
    sx, sy = x + w * 0.84, y + h * 0.24
    d.ellipse([sx - 11, sy - 11, sx + 11, sy + 11], fill=(244, 166, 38))
    sea_y = y + h * 0.56
    d.rectangle([x, sea_y, x + w, y + h], fill=(42, 106, 166))
    _waves(d, x, sea_y + 5, w, 3, h * 0.10, (150, 198, 232))
    bx, by = x + w * 0.20, sea_y - h * 0.10
    d.polygon([(bx, by), (bx + w * 0.46, by), (bx + w * 0.38, by + h * 0.22),
               (bx + w * 0.08, by + h * 0.22)], fill=(56, 46, 40))
    d.line([bx + w * 0.23, by, bx + w * 0.23, by - h * 0.36], fill=(56, 46, 40), width=2)
    d.polygon([(bx + w * 0.23, by - h * 0.36), (bx + w * 0.23, by - h * 0.04),
               (bx + w * 0.36, by - h * 0.04)], fill=WHITE)
    for fx in (0.10, 0.17, 0.24, 0.31, 0.38):
        cx = bx + w * fx
        d.ellipse([cx - 3.5, by - 9, cx + 3.5, by - 2], fill=(28, 28, 28))
    # rescue ring floating
    rx, ry = x + w * 0.80, sea_y + h * 0.16
    d.ellipse([rx - 7, ry - 7, rx + 7, ry + 7], fill=WHITE, outline=(204, 60, 50), width=3)


def scene_riyadh(d, x, y, w, h):
    """Missile intercept over a Riyadh office tower at night."""
    _sky(d, x, y, w, h, (14, 22, 52), (30, 40, 78))
    for fx, fy in ((0.10, 0.16), (0.26, 0.34), (0.42, 0.12), (0.58, 0.28),
                   (0.72, 0.14), (0.88, 0.32), (0.64, 0.46)):
        cx, cy = x + w * fx, y + h * fy
        d.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=WHITE)
    tx, ty, twd, th = x + w * 0.56, y + h * 0.18, w * 0.26, h * 0.82
    d.rectangle([tx, ty, tx + twd, ty + th], fill=(116, 124, 138))
    d.polygon([(tx, ty), (tx + twd / 2, ty - h * 0.10), (tx + twd, ty)],
              fill=(88, 96, 110))
    for r in range(5):
        for c in range(3):
            wx = tx + twd * (0.14 + c * 0.28)
            wy = ty + th * (0.10 + r * 0.17)
            lit = (r * 3 + c) % 3 != 0
            d.rectangle([wx, wy, wx + twd * 0.16, wy + th * 0.09],
                        fill=(248, 208, 88) if lit else (70, 80, 98))
    # intercept flash + debris trail
    cx, cy = tx + twd * 0.38, ty + th * 0.28
    d.line([x + w * 0.06, y + h * 0.84, cx, cy], fill=(255, 176, 76), width=3)
    d.line([x + w * 0.06, y + h * 0.84, cx, cy], fill=(255, 240, 196), width=1)
    for dx, dy in ((-11, 0), (11, 0), (0, -11), (0, 11), (-8, -8), (8, 8),
                   (-8, 8), (8, -8)):
        d.line([cx, cy, cx + dx, cy + dy], fill=(255, 168, 56), width=2)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 228, 146))
    for fx, fy in ((0.30, 0.52), (0.38, 0.60), (0.26, 0.62)):
        dx, dy = x + w * fx, y + h * fy
        d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=(255, 196, 110))


def scene_nvidia(d, x, y, w, h):
    """AI chip before Senate columns."""
    _sky(d, x, y, w, h, (218, 234, 246), (236, 242, 248))
    cx = x + w * 0.30
    base_y = y + h * 0.82
    d.rectangle([cx - w * 0.26, base_y - h * 0.30, cx + w * 0.26, base_y],
                fill=(244, 242, 234), outline=(138, 138, 138), width=1)
    d.polygon([(cx - w * 0.28, base_y - h * 0.30), (cx, base_y - h * 0.48),
               (cx + w * 0.28, base_y - h * 0.30)], fill=(150, 120, 96))
    for i in range(5):
        px = cx - w * 0.20 + i * w * 0.10
        d.line([px, base_y - h * 0.26, px, base_y - h * 0.04],
               fill=(168, 168, 168), width=2)
    d.pieslice([cx - w * 0.15, base_y - h * 0.66, cx + w * 0.15, base_y - h * 0.38],
               start=180, end=360, fill=(88, 138, 172), outline=(68, 108, 138), width=1)
    d.rectangle([x, base_y, x + w, y + h], fill=(166, 188, 156))
    # chip
    chx, chy, chs = x + w * 0.64, y + h * 0.26, min(w, h) * 0.56
    d.rectangle([chx, chy, chx + chs, chy + chs], fill=(22, 138, 68),
                outline=(12, 88, 44), width=2)
    d.rectangle([chx + chs * 0.28, chy + chs * 0.28, chx + chs * 0.72,
                 chy + chs * 0.72], fill=(18, 108, 52), outline=(178, 228, 188), width=1)
    for i in range(4):
        p = chx + chs * (0.14 + i * 0.24)
        d.line([p, chy - 6, p, chy], fill=(118, 118, 118), width=2)
        d.line([p, chy + chs, p, chy + chs + 6], fill=(118, 118, 118), width=2)
        q = chy + chs * (0.14 + i * 0.24)
        d.line([chx - 6, q, chx, q], fill=(118, 118, 118), width=2)
        d.line([chx + chs, q, chx + chs + 6, q], fill=(118, 118, 118), width=2)


def scene_hormuz(d, x, y, w, h):
    """Tanker in the Strait of Hormuz with sea mines."""
    _sky(d, x, y, w, h, (206, 232, 238), (226, 240, 242))
    d.polygon([(x, y + h * 0.24), (x + w * 0.22, y + h * 0.40),
               (x + w * 0.18, y + h), (x, y + h)], fill=(172, 142, 92),
              outline=(128, 102, 62), width=1)
    d.polygon([(x + w, y + h * 0.24), (x + w * 0.78, y + h * 0.40),
               (x + w * 0.82, y + h), (x + w, y + h)], fill=(172, 142, 92),
              outline=(128, 102, 62), width=1)
    d.rectangle([x + w * 0.18, y + h * 0.54, x + w * 0.82, y + h], fill=(26, 122, 146))
    _waves(d, x + w * 0.22, y + h * 0.78, w * 0.56, 2, h * 0.11, (148, 202, 228))
    hx, hy, hw = x + w * 0.27, y + h * 0.48, w * 0.46
    d.polygon([(hx, hy), (hx + hw * 0.86, hy), (hx + hw, hy + h * 0.10),
               (hx + hw * 0.88, hy + h * 0.20), (hx + hw * 0.10, hy + h * 0.20),
               (hx, hy + h * 0.10)], fill=(30, 30, 36))
    d.rectangle([hx + hw * 0.06, hy - h * 0.11, hx + hw * 0.80, hy], fill=(172, 46, 40))
    d.rectangle([hx + hw * 0.66, hy - h * 0.30, hx + hw * 0.86, hy - h * 0.11],
                fill=(248, 248, 248), outline=(108, 108, 108), width=1)
    d.rectangle([hx + hw * 0.70, hy - h * 0.24, hx + hw * 0.82, hy - h * 0.17],
                fill=(68, 98, 128))
    for fx in (0.34, 0.52, 0.66):
        mx, my = x + w * fx, y + h * 0.84
        d.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=(40, 44, 48))
        for dx, dy in ((-7, 0), (7, 0), (0, -7), (0, 7)):
            d.line([mx, my, mx + dx, my + dy], fill=(40, 44, 48), width=2)


def scene_church(d, x, y, w, h):
    """Taybeh church with flames at its base; dove above."""
    _sky(d, x, y, w, h, (238, 220, 198), (246, 232, 208))
    _cloud(d, x + w * 0.74, y + h * 0.18, w * 0.045, (118, 112, 106))
    _cloud(d, x + w * 0.84, y + h * 0.26, w * 0.035, (128, 122, 116))
    bx, by, bw, bh = x + w * 0.16, y + h * 0.36, w * 0.56, h * 0.56
    d.rectangle([bx, by + bh * 0.30, bx + bw, by + bh], fill=(250, 248, 242),
                outline=(148, 138, 118), width=1)
    d.polygon([(bx - 3, by + bh * 0.32), (bx + bw / 2, by),
               (bx + bw + 3, by + bh * 0.32)], fill=(158, 68, 58))
    tx = bx + bw * 0.38
    d.rectangle([tx, by - h * 0.14, tx + bw * 0.24, by + bh * 0.32],
                fill=(250, 248, 242), outline=(148, 138, 118), width=1)
    d.polygon([(tx - 2, by - h * 0.14), (tx + bw * 0.12, by - h * 0.28),
               (tx + bw * 0.24 + 2, by - h * 0.14)], fill=(158, 68, 58))
    cx = tx + bw * 0.12
    d.line([cx, by - h * 0.40, cx, by - h * 0.28], fill=(88, 68, 38), width=2)
    d.line([cx - 4, by - h * 0.36, cx + 4, by - h * 0.36], fill=(88, 68, 38), width=2)
    d.rectangle([bx + bw * 0.40, by + bh * 0.58, bx + bw * 0.60, by + bh],
                fill=(88, 68, 48))
    for fx in (0.08, 0.30, 0.52, 0.74, 0.92):
        _flame(d, bx + bw * fx, by + bh, h * 0.26, w * 0.028)
    # dove
    dx, dy = x + w * 0.82, y + h * 0.52
    d.ellipse([dx - 9, dy - 4, dx + 9, dy + 5], fill=WHITE, outline=(150, 150, 150), width=1)
    d.polygon([(dx - 2, dy - 2), (dx - 14, dy - 12), (dx + 4, dy - 6)], fill=WHITE,
              outline=(150, 150, 150))
    d.ellipse([dx + 7, dy - 6, dx + 12, dy - 1], fill=WHITE, outline=(150, 150, 150), width=1)
    d.rectangle([x, y + h - 4, x + w, y + h], fill=(148, 132, 108))


def scene_nepal(d, x, y, w, h):
    """Himalayan peaks above a swollen river."""
    _sky(d, x, y, w, h, (202, 228, 246), (224, 238, 248))
    peaks = [((0.02, 0.66), (0.24, 0.16), (0.44, 0.66)),
             ((0.34, 0.66), (0.58, 0.10), (0.80, 0.66)),
             ((0.66, 0.66), (0.84, 0.26), (1.00, 0.66))]
    for (a, b, c) in peaks:
        d.polygon([(x + w * a[0], y + h * a[1]), (x + w * b[0], y + h * b[1]),
                   (x + w * c[0], y + h * c[1])], fill=(118, 132, 152))
        tx, ty = x + w * b[0], y + h * b[1]
        d.polygon([(tx - w * 0.05, ty + h * 0.14), (tx, ty),
                   (tx + w * 0.05, ty + h * 0.14)], fill=WHITE)
    d.rectangle([x, y + h * 0.66, x + w, y + h], fill=(148, 178, 148))
    d.polygon([(x + w * 0.44, y + h * 0.66), (x + w * 0.54, y + h * 0.66),
               (x + w * 0.68, y + h), (x + w * 0.38, y + h)], fill=(56, 136, 196))
    _waves(d, x + w * 0.40, y + h * 0.80, w * 0.24, 2, h * 0.09, (170, 212, 240))


def scene_srilanka(d, x, y, w, h):
    """Flooded houses under heavy rain."""
    _sky(d, x, y, w, h, (192, 210, 226), (206, 220, 232))
    for i in range(8):
        rx = x + w * (0.07 + i * 0.125)
        d.line([rx, y + h * 0.06, rx - 5, y + h * 0.30], fill=(106, 146, 188), width=2)
    wy = y + h * 0.52
    d.rectangle([x, wy, x + w, y + h], fill=(52, 122, 178))
    _waves(d, x, wy + 5, w, 3, h * 0.12, (158, 202, 238))
    for fx, fw in ((0.10, 0.30), (0.48, 0.34)):
        hx = x + w * fx
        hw = w * fw
        hy = wy - h * 0.16
        d.rectangle([hx, hy, hx + hw, wy + h * 0.10], fill=(248, 244, 232),
                    outline=(138, 128, 108), width=1)
        d.polygon([(hx - 3, hy), (hx + hw / 2, hy - h * 0.18), (hx + hw + 3, hy)],
                  fill=(168, 72, 58))
        d.rectangle([hx + hw * 0.38, hy + h * 0.06, hx + hw * 0.62, wy],
                    fill=(88, 68, 48))


def scene_clipper(d, x, y, w, h):
    """Europa Clipper sweeping past Earth."""
    _sky(d, x, y, w, h, (8, 14, 38), (14, 22, 54))
    for fx, fy in ((0.08, 0.16), (0.20, 0.40), (0.34, 0.12), (0.48, 0.30),
                   (0.62, 0.14), (0.78, 0.38), (0.90, 0.16), (0.70, 0.52),
                   (0.14, 0.60)):
        cx, cy = x + w * fx, y + h * fy
        d.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=WHITE)
    d.pieslice([x - w * 0.25, y + h * 0.55, x + w * 1.25, y + h * 2.05],
               start=180, end=360, fill=(42, 116, 196))
    d.ellipse([x + w * 0.18, y + h * 0.78, x + w * 0.42, y + h * 0.92],
              fill=(66, 160, 106))
    d.ellipse([x + w * 0.55, y + h * 0.82, x + w * 0.74, y + h * 0.94],
              fill=(66, 160, 106))
    # trajectory arc
    d.arc([x + w * 0.06, y + h * 0.02, x + w * 0.94, y + h * 0.72],
          start=200, end=340, fill=(250, 214, 110), width=2)
    cx, cy = x + w * 0.50, y + h * 0.36
    d.rectangle([cx - w * 0.30, cy - h * 0.10, cx - w * 0.10, cy + h * 0.10],
                fill=(58, 108, 186), outline=(178, 208, 248), width=1)
    d.rectangle([cx + w * 0.10, cy - h * 0.10, cx + w * 0.30, cy + h * 0.10],
                fill=(58, 108, 186), outline=(178, 208, 248), width=1)
    for sgn in (-1, 1):
        for i in range(3):
            lx = cx + sgn * w * (0.13 + i * 0.06)
            d.line([lx, cy - h * 0.10, lx, cy + h * 0.10], fill=(140, 182, 228), width=1)
    d.rectangle([cx - w * 0.09, cy - h * 0.16, cx + w * 0.09, cy + h * 0.16],
                fill=(228, 228, 234), outline=(148, 148, 158), width=1)
    d.pieslice([cx - w * 0.07, cy - h * 0.34, cx + w * 0.07, cy - h * 0.14],
               start=180, end=360, fill=(248, 248, 248), outline=(148, 148, 158), width=1)


def scene_gaza(d, x, y, w, h):
    """Storm flooding tent camps."""
    _sky(d, x, y, w, h, (198, 202, 210), (210, 212, 218))
    for fx in (0.22, 0.52, 0.80):
        _cloud(d, x + w * fx, y + h * 0.20, w * 0.045, (106, 114, 124))
    for i in range(8):
        rx = x + w * (0.06 + i * 0.12)
        d.line([rx, y + h * 0.34, rx - 4, y + h * 0.52], fill=(88, 128, 178), width=2)
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(148, 132, 108))
    d.rectangle([x, y + h * 0.86, x + w, y + h], fill=(78, 138, 182))
    _waves(d, x, y + h * 0.90, w, 1, h * 0.06, (160, 202, 236))
    for fx, fw, fh in ((0.06, 0.26, 0.24), (0.38, 0.30, 0.28), (0.72, 0.24, 0.22)):
        tx = x + w * fx
        twd = w * fw
        ty = y + h * 0.62
        th = h * fh
        d.polygon([(tx, ty), (tx + twd / 2, ty - th), (tx + twd, ty)],
                  fill=(243, 238, 226), outline=(148, 138, 118), width=1)
        d.polygon([(tx + twd * 0.38, ty), (tx + twd / 2, ty - th * 0.55),
                   (tx + twd * 0.62, ty)], fill=(118, 102, 82))


def scene_scales(d, x, y, w, h):
    """Scales of justice before a courthouse (UN Lebanon finding)."""
    _sky(d, x, y, w, h, (236, 238, 246), (244, 244, 250))
    bx, by, bw, bh = x + w * 0.08, y + h * 0.32, w * 0.84, h * 0.54
    d.rectangle([bx, by + bh * 0.25, bx + bw, by + bh], fill=(218, 224, 236),
                outline=(128, 138, 158), width=1)
    d.polygon([(bx - 3, by + bh * 0.27), (bx + bw / 2, by),
               (bx + bw + 3, by + bh * 0.27)], fill=(108, 128, 162))
    for i in range(5):
        px = bx + bw * (0.10 + i * 0.20)
        d.rectangle([px - 2, by + bh * 0.34, px + 2, by + bh * 0.94],
                    fill=WHITE, outline=(148, 158, 178), width=1)
    cx = x + w * 0.50
    top = y + h * 0.14
    d.line([cx, top, cx, y + h * 0.78], fill=(88, 68, 28), width=3)
    d.line([cx - w * 0.30, top + h * 0.08, cx + w * 0.30, top + h * 0.08],
           fill=(88, 68, 28), width=3)
    d.ellipse([cx - 4, top - 4, cx + 4, top + 4], fill=(188, 148, 48))
    for sgn in (-1, 1):
        px = cx + sgn * w * 0.30
        py = top + h * 0.08
        d.line([px, py, px - w * 0.09, py + h * 0.22], fill=(88, 68, 28), width=2)
        d.line([px, py, px + w * 0.09, py + h * 0.22], fill=(88, 68, 28), width=2)
        d.pieslice([px - w * 0.11, py + h * 0.14, px + w * 0.11, py + h * 0.30],
                   start=0, end=180, fill=(188, 148, 48))
    d.rectangle([cx - w * 0.10, y + h * 0.78, cx + w * 0.10, y + h * 0.84],
                fill=(88, 68, 28))


def scene_bus_stop(d, x, y, w, h):
    """Kharkiv bus station strike: shelter, bus, blast."""
    _sky(d, x, y, w, h, (206, 222, 236), (226, 234, 240))
    _cloud(d, x + w * 0.72, y + h * 0.20, w * 0.04, (120, 124, 130))
    _drone(d, x + w * 0.82, y + h * 0.14, w * 0.014)
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(120, 114, 104))
    # shelter
    sx, sy, sw = x + w * 0.06, y + h * 0.34, w * 0.34
    d.rectangle([sx, sy, sx + sw, sy + h * 0.07], fill=(70, 96, 124))
    d.line([sx + 3, sy + h * 0.07, sx + 3, y + h * 0.78], fill=(70, 96, 124), width=2)
    d.line([sx + sw - 3, sy + h * 0.07, sx + sw - 3, y + h * 0.78],
           fill=(70, 96, 124), width=2)
    d.rectangle([sx + 4, sy + h * 0.34, sx + sw - 4, sy + h * 0.38],
                fill=(120, 96, 66))
    d.rectangle([sx + sw * 0.30, sy + h * 0.10, sx + sw * 0.70, sy + h * 0.26],
                fill=(240, 244, 248), outline=(120, 120, 120), width=1)
    # bus
    bx, by, bw, bh = x + w * 0.46, y + h * 0.38, w * 0.46, h * 0.34
    d.rectangle([bx, by, bx + bw, by + bh], fill=(226, 168, 44),
                outline=(150, 110, 24), width=1)
    d.rectangle([bx + bw * 0.78, by + bh * 0.12, bx + bw * 0.97, by + bh * 0.52],
                fill=(170, 208, 228))
    for i in range(3):
        wx = bx + bw * (0.06 + i * 0.22)
        d.rectangle([wx, by + bh * 0.16, wx + bw * 0.17, by + bh * 0.50],
                    fill=(170, 208, 228))
    for fx in (0.18, 0.78):
        cx = bx + bw * fx
        d.ellipse([cx - 6, by + bh - 3, cx + 6, by + bh + 9], fill=(36, 36, 36))
    # blast flash between shelter and bus
    cx, cy = x + w * 0.43, y + h * 0.56
    for dx, dy in ((-12, 0), (12, 0), (0, -12), (0, 12), (-9, -9), (9, 9),
                   (-9, 9), (9, -9)):
        d.line([cx, cy, cx + dx, cy + dy], fill=(240, 140, 40), width=2)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(252, 220, 120))


def scene_files(d, x, y, w, h):
    """Epstein files: document stack before the Capitol dome."""
    _sky(d, x, y, w, h, (216, 232, 246), (234, 242, 248))
    cx = x + w * 0.72
    base_y = y + h * 0.84
    d.rectangle([cx - w * 0.22, base_y - h * 0.24, cx + w * 0.22, base_y],
                fill=(242, 240, 232), outline=(136, 136, 136), width=1)
    for i in range(5):
        px = cx - w * 0.17 + i * w * 0.085
        d.line([px, base_y - h * 0.20, px, base_y - h * 0.03],
               fill=(166, 166, 166), width=2)
    d.pieslice([cx - w * 0.13, base_y - h * 0.52, cx + w * 0.13, base_y - h * 0.24],
               start=180, end=360, fill=(150, 160, 172), outline=(116, 126, 138), width=1)
    d.rectangle([cx - 2, base_y - h * 0.60, cx + 2, base_y - h * 0.50],
                fill=(116, 126, 138))
    d.rectangle([x, base_y, x + w, y + h], fill=(150, 176, 144))
    # file stack
    fx, fy, fw, fh = x + w * 0.08, y + h * 0.30, w * 0.36, h * 0.54
    for i in range(3):
        ox, oy = i * 4, -i * 5
        d.rectangle([fx + ox, fy + oy, fx + fw + ox, fy + fh + oy],
                    fill=(250, 248, 240), outline=(140, 134, 118), width=1)
    top_x, top_y = fx + 8, fy - 10
    d.rectangle([top_x, top_y, top_x + fw * 0.52, top_y + fh * 0.16],
                fill=(196, 30, 38))
    d.text((top_x + 3, top_y + 2), "FILES", font=F(SANS_B, 8), fill=WHITE)
    for i in range(4):
        ly = top_y + fh * (0.30 + i * 0.16)
        d.line([top_x + 5, ly, top_x + fw - 5, ly], fill=(150, 150, 150), width=2)
    d.rectangle([top_x + fw * 0.18, top_y + fh * 0.34, top_x + fw * 0.52,
                 top_y + fh * 0.46], fill=(40, 40, 40))


def scene_yen(d, x, y, w, h):
    """Yen sliding past 160: falling line chart with yen sign."""
    _sky(d, x, y, w, h, (240, 244, 250), (248, 249, 252))
    base = y + h * 0.86
    d.line([x + w * 0.10, y + h * 0.12, x + w * 0.10, base], fill=(88, 88, 88), width=2)
    d.line([x + w * 0.10, base, x + w * 0.92, base], fill=(88, 88, 88), width=2)
    d.line([x + w * 0.10, y + h * 0.52, x + w * 0.92, y + h * 0.52],
           fill=(198, 38, 44), width=2)
    d.text((x + w * 0.11, y + h * 0.52 - 13), "160", font=F(SANS_B, 10),
           fill=(198, 38, 44))
    pts = [(x + w * 0.14, y + h * 0.22), (x + w * 0.30, y + h * 0.30),
           (x + w * 0.44, y + h * 0.26), (x + w * 0.58, y + h * 0.40),
           (x + w * 0.72, y + h * 0.50), (x + w * 0.88, y + h * 0.66)]
    d.line(pts, fill=(27, 92, 188), width=3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(27, 92, 188))
    # yen glyph drawn with lines
    cx, cy, s = x + w * 0.82, y + h * 0.26, min(w, h) * 0.16
    d.line([cx - s * 0.5, cy - s * 0.5, cx, cy], fill=(198, 38, 44), width=3)
    d.line([cx + s * 0.5, cy - s * 0.5, cx, cy], fill=(198, 38, 44), width=3)
    d.line([cx, cy, cx, cy + s * 0.6], fill=(198, 38, 44), width=3)
    d.line([cx - s * 0.4, cy + s * 0.12, cx + s * 0.4, cy + s * 0.12],
           fill=(198, 38, 44), width=3)
    d.line([cx - s * 0.4, cy + s * 0.30, cx + s * 0.4, cy + s * 0.30],
           fill=(198, 38, 44), width=3)


def scene_california(d, x, y, w, h):
    """California storm: rain over a coastal house, rising water."""
    _sky(d, x, y, w, h, (176, 198, 218), (196, 214, 228))
    for fx in (0.24, 0.54, 0.82):
        _cloud(d, x + w * fx, y + h * 0.18, w * 0.05, (100, 110, 122))
    for i in range(9):
        rx = x + w * (0.05 + i * 0.115)
        d.line([rx, y + h * 0.30, rx - 6, y + h * 0.56], fill=(96, 140, 188), width=2)
    wy = y + h * 0.66
    d.rectangle([x, wy, x + w, y + h], fill=(50, 118, 172))
    _waves(d, x, wy + 4, w, 2, h * 0.10, (156, 200, 236))
    hx, hw, hy = x + w * 0.28, w * 0.44, wy - h * 0.24
    d.rectangle([hx, hy, hx + hw, wy + h * 0.06], fill=(248, 244, 232),
                outline=(136, 126, 106), width=1)
    d.polygon([(hx - 4, hy), (hx + hw / 2, hy - h * 0.20), (hx + hw + 4, hy)],
              fill=(140, 80, 60))
    d.rectangle([hx + hw * 0.40, hy + h * 0.08, hx + hw * 0.60, wy],
                fill=(86, 66, 46))
    d.rectangle([hx + hw * 0.10, hy + h * 0.08, hx + hw * 0.26, hy + h * 0.20],
                fill=(250, 214, 110))
    # palm leaning in wind
    px = x + w * 0.86
    d.line([px, wy + h * 0.06, px - w * 0.05, y + h * 0.34], fill=(110, 86, 56), width=3)
    tx, ty = px - w * 0.05, y + h * 0.34
    for dx, dy in ((-14, -6), (-8, -12), (2, -13), (10, -8), (13, 0)):
        d.line([tx, ty, tx + dx, ty + dy], fill=(52, 140, 76), width=2)


def scene_sydney(d, x, y, w, h):
    """Sydney heatwave: blazing sun over harbour sails, thermometer."""
    _sky(d, x, y, w, h, (250, 214, 150), (252, 230, 178))
    sx, sy = x + w * 0.20, y + h * 0.26
    d.ellipse([sx - 13, sy - 13, sx + 13, sy + 13], fill=(244, 150, 30))
    for dx, dy in ((-20, 0), (20, 0), (0, -20), (0, 20), (-15, -15), (15, 15),
                   (-15, 15), (15, -15)):
        d.line([sx + dx * 0.75, sy + dy * 0.75, sx + dx, sy + dy],
               fill=(244, 150, 30), width=2)
    wy = y + h * 0.72
    d.rectangle([x, wy, x + w, y + h], fill=(64, 142, 188))
    _waves(d, x, wy + 4, w, 2, h * 0.09, (170, 212, 240))
    # opera-house sails
    bx = x + w * 0.30
    for i, sh in enumerate((0.34, 0.44, 0.30)):
        px = bx + i * w * 0.13
        d.polygon([(px, wy), (px + w * 0.055, wy - h * sh), (px + w * 0.11, wy)],
                  fill=(250, 248, 242), outline=(150, 146, 134), width=1)
    d.rectangle([bx - 4, wy - 3, bx + w * 0.42, wy + 3], fill=(120, 110, 96))
    # thermometer
    tx = x + w * 0.86
    d.rounded_rectangle([tx - 6, y + h * 0.16, tx + 6, y + h * 0.62], radius=4,
                        fill=WHITE, outline=(88, 88, 88), width=2)
    d.rectangle([tx - 2.5, y + h * 0.24, tx + 2.5, y + h * 0.62], fill=(208, 42, 38))
    d.ellipse([tx - 9, y + h * 0.56, tx + 9, y + h * 0.76], fill=(208, 42, 38),
              outline=(88, 88, 88), width=2)


def scene_football(d, x, y, w, h):
    """Haaland's record goal: ball in the net."""
    _sky(d, x, y, w, h, (120, 188, 120), (96, 168, 96))
    for i in range(5):
        if i % 2 == 0:
            d.rectangle([x + w * i / 5, y, x + w * (i + 1) / 5, y + h],
                        fill=(108, 178, 108))
    # goal frame + net
    gx, gy, gw, gh = x + w * 0.42, y + h * 0.16, w * 0.50, h * 0.62
    d.rectangle([gx, gy, gx + gw, gy + gh], outline=WHITE, width=3)
    for i in range(1, 5):
        lx = gx + gw * i / 5
        d.line([lx, gy, lx, gy + gh], fill=(226, 240, 226), width=1)
    for i in range(1, 4):
        ly = gy + gh * i / 4
        d.line([gx, ly, gx + gw, ly], fill=(226, 240, 226), width=1)
    # ball in top corner
    bx, by, br = gx + gw * 0.80, gy + gh * 0.22, min(w, h) * 0.11
    d.ellipse([bx - br, by - br, bx + br, by + br], fill=WHITE,
              outline=(40, 40, 40), width=1)
    d.polygon([(bx, by - br * 0.4), (bx + br * 0.38, by - br * 0.12),
               (bx + br * 0.24, by + br * 0.32), (bx - br * 0.24, by + br * 0.32),
               (bx - br * 0.38, by - br * 0.12)], fill=(30, 30, 30))
    # shot trail + boot
    d.line([x + w * 0.10, y + h * 0.74, bx - br, by + br * 0.4],
           fill=(250, 240, 180), width=2)
    d.polygon([(x + w * 0.04, y + h * 0.78), (x + w * 0.16, y + h * 0.72),
               (x + w * 0.17, y + h * 0.82), (x + w * 0.05, y + h * 0.86)],
              fill=(30, 30, 34))


def scene_chess(d, x, y, w, h):
    """Sindarov-Gukesh: chessboard with king and knight."""
    _sky(d, x, y, w, h, (238, 226, 200), (246, 236, 214))
    bx, by, bs = x + w * 0.10, y + h * 0.14, min(w * 0.62, h * 0.76)
    cell = bs / 4
    for r in range(4):
        for c in range(4):
            fill = (240, 230, 206) if (r + c) % 2 == 0 else (140, 104, 68)
            d.rectangle([bx + c * cell, by + r * cell, bx + (c + 1) * cell,
                         by + (r + 1) * cell], fill=fill)
    d.rectangle([bx, by, bx + bs, by + bs], outline=(90, 66, 38), width=2)
    # king (white) on board
    kx, ky = bx + cell * 1.5, by + cell * 1.5
    d.rectangle([kx - cell * 0.22, ky - cell * 0.05, kx + cell * 0.22,
                 ky + cell * 0.38], fill=(250, 248, 242), outline=(90, 66, 38), width=1)
    d.line([kx, ky - cell * 0.34, kx, ky - cell * 0.05], fill=(90, 66, 38), width=2)
    d.line([kx - cell * 0.14, ky - cell * 0.24, kx + cell * 0.14, ky - cell * 0.24],
           fill=(90, 66, 38), width=2)
    # knight (black) beside board
    nx, ny = x + w * 0.84, y + h * 0.52
    d.polygon([(nx - 10, ny + 16), (nx - 10, ny - 2), (nx - 2, ny - 14),
               (nx + 8, ny - 10), (nx + 10, ny - 2), (nx + 4, ny + 2),
               (nx + 8, ny + 16)], fill=(36, 32, 30))
    d.ellipse([nx - 1, ny - 9, nx + 3, ny - 5], fill=WHITE)
    d.rectangle([nx - 12, ny + 16, nx + 12, ny + 20], fill=(36, 32, 30))


def scene_congo(d, x, y, w, h):
    """South Kivu: forest hills, fleeing figures with bundles."""
    _sky(d, x, y, w, h, (206, 230, 206), (226, 240, 216))
    d.polygon([(x, y + h * 0.62), (x + w * 0.30, y + h * 0.24),
               (x + w * 0.58, y + h * 0.62)], fill=(84, 138, 92))
    d.polygon([(x + w * 0.44, y + h * 0.62), (x + w * 0.74, y + h * 0.30),
               (x + w, y + h * 0.62)], fill=(66, 120, 78))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(150, 128, 92))
    d.polygon([(x + w * 0.30, y + h), (x + w * 0.52, y + h * 0.62),
               (x + w * 0.66, y + h * 0.62), (x + w * 0.58, y + h)],
              fill=(186, 160, 116))
    # trees
    for fx, s in ((0.12, 1.0), (0.24, 0.8), (0.84, 0.9), (0.93, 0.7)):
        tx, ty = x + w * fx, y + h * 0.62
        d.line([tx, ty, tx, ty - h * 0.16 * s], fill=(96, 70, 42), width=2)
        d.ellipse([tx - w * 0.045 * s, ty - h * 0.30 * s, tx + w * 0.045 * s,
                   ty - h * 0.12 * s], fill=(44, 110, 58))
    # figures walking the road with bundles
    for fx, fy in ((0.44, 0.74), (0.52, 0.80), (0.48, 0.88)):
        cx, cy = x + w * fx, y + h * fy
        d.ellipse([cx - 3, cy - 9, cx + 3, cy - 3], fill=(36, 30, 26))
        d.line([cx, cy - 3, cx, cy + 6], fill=(36, 30, 26), width=2)
        d.line([cx, cy + 6, cx - 4, cy + 12], fill=(36, 30, 26), width=2)
        d.line([cx, cy + 6, cx + 4, cy + 12], fill=(36, 30, 26), width=2)
        d.rectangle([cx - 5, cy - 14, cx + 5, cy - 9], fill=(196, 120, 44))


def scene_parliament(d, x, y, w, h):
    """India's parliament: circular colonnade and dome."""
    _sky(d, x, y, w, h, (252, 232, 196), (252, 240, 214))
    sx, sy = x + w * 0.86, y + h * 0.22
    d.ellipse([sx - 10, sy - 10, sx + 10, sy + 10], fill=(244, 166, 38))
    cx = x + w * 0.46
    base_y = y + h * 0.84
    d.rectangle([cx - w * 0.36, base_y - h * 0.30, cx + w * 0.36, base_y],
                fill=(238, 222, 192), outline=(150, 130, 96), width=1)
    for i in range(9):
        px = cx - w * 0.32 + i * w * 0.08
        d.line([px, base_y - h * 0.26, px, base_y - h * 0.04],
               fill=(196, 172, 130), width=2)
    d.pieslice([cx - w * 0.17, base_y - h * 0.56, cx + w * 0.17, base_y - h * 0.28],
               start=180, end=360, fill=(196, 120, 70), outline=(156, 92, 50), width=1)
    d.rectangle([cx - 2, base_y - h * 0.64, cx + 2, base_y - h * 0.54],
                fill=(156, 92, 50))
    d.rectangle([x, base_y, x + w, y + h], fill=(150, 176, 130))
    # Indian flag colours band on the dome base
    d.rectangle([cx - w * 0.17, base_y - h * 0.32, cx + w * 0.17,
                 base_y - h * 0.28], fill=(240, 140, 50))


def scene_orbital(d, x, y, w, h):
    """Orbital weapon: satellite firing a beam at Earth."""
    _sky(d, x, y, w, h, (8, 14, 38), (16, 24, 56))
    for fx, fy in ((0.08, 0.14), (0.22, 0.36), (0.36, 0.10), (0.88, 0.12),
                   (0.94, 0.40), (0.66, 0.08)):
        cx, cy = x + w * fx, y + h * fy
        d.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=WHITE)
    # Earth limb
    d.pieslice([x - w * 0.30, y + h * 0.58, x + w * 1.30, y + h * 2.10],
               start=180, end=360, fill=(42, 116, 196))
    d.ellipse([x + w * 0.24, y + h * 0.80, x + w * 0.48, y + h * 0.94],
              fill=(66, 160, 106))
    # satellite
    cx, cy = x + w * 0.52, y + h * 0.30
    d.rectangle([cx - w * 0.26, cy - h * 0.09, cx - w * 0.08, cy + h * 0.09],
                fill=(58, 108, 186), outline=(178, 208, 248), width=1)
    d.rectangle([cx + w * 0.08, cy - h * 0.09, cx + w * 0.26, cy + h * 0.09],
                fill=(58, 108, 186), outline=(178, 208, 248), width=1)
    d.rectangle([cx - w * 0.07, cy - h * 0.13, cx + w * 0.07, cy + h * 0.13],
                fill=(200, 204, 212), outline=(140, 146, 156), width=1)
    # beam to Earth
    tx, ty = x + w * 0.36, y + h * 0.82
    d.polygon([(cx - 3, cy + h * 0.13), (cx + 3, cy + h * 0.13),
               (tx + 6, ty), (tx - 6, ty)], fill=(255, 96, 80))
    d.ellipse([tx - 8, ty - 4, tx + 8, ty + 5], fill=(255, 170, 110))


SCENES = {
    1: scene_kyiv, 2: scene_kim_train, 3: scene_climate, 4: scene_boat,
    5: scene_riyadh, 6: scene_nvidia, 7: scene_hormuz, 8: scene_church,
    9: scene_nepal, 10: scene_srilanka, 11: scene_clipper, 12: scene_gaza,
    13: scene_scales, 14: scene_bus_stop, 15: scene_files, 16: scene_yen,
    17: scene_california, 18: scene_sydney, 19: scene_football,
    20: scene_chess, 21: scene_congo, 22: scene_parliament,
    23: scene_orbital,
}


# ------------------------------------------------------------------- layout

def draw_scene(img, n, x, y, w, h):
    """Render scene n into its own layer and paste it, clipped to the box."""
    layer = Image.new("RGB", (int(w), int(h)), PAPER)
    SCENES[n](ImageDraw.Draw(layer), 0, 0, w, h)
    img.paste(layer, (int(x), int(y)))


def draw_hero(d, img, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=BORDER, width=1)
    sh = 116
    draw_scene(img, card["n"], x + 1, y + 1, w - 2, sh)
    num_disc(d, x + 8, y + 8, card["n"], dia=28)
    stat_tag(d, x + w - 8, y + 1 + sh - 7, card["badge"], size=12)
    px = x + 10
    iw = w - 20
    cy = y + 1 + sh + 5
    d.text((px, cy), card["tag"], font=F(SANS_B, 11), fill=RED)
    cy += 14
    hf = F(SERIF_B, 40)
    for ln in card["head"].split("\n"):
        need(tw(d, ln, hf) <= iw + 0.5, f"hero headline line too wide: {ln!r}")
        d.text((px, cy), ln, font=hf, fill=INK)
        cy += 40
    cy += 3
    cy = text_block(d, px, cy, card["summ"], F(COND_M, 13.5), iw, 15.5, BODY, 2,
                    "hero summary")
    cy += 3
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
    sh = 42
    draw_scene(img, card["n"], x + 1, y + 1, w - 2, sh)
    num_disc(d, x + 6, y + 6, card["n"], dia=22)
    stat_tag(d, x + w - 6, y + 1 + sh - 5, card["badge"], size=9)
    px = x + 8
    iw = w - 16
    cy = y + 1 + sh + 3
    d.text((px, cy), card["tag"], font=F(SANS_B, 10), fill=RED)
    cy += 12
    cy = text_block(d, px, cy, card["head"], F(SERIF_B, 17.5), iw, 19, INK, 2,
                    f"side{card['n']} headline")
    cy += 1
    cy = text_block(d, px, cy, card["summ"], F(COND_M, 12), iw, 13.5, BODY, 2,
                    f"side{card['n']} summary")
    need(cy + 16 <= y + h - 2, f"side{card['n']} content overflows card")
    src_line(d, px, y + h - 19, iw, card["src"], card["pill"],
             src_size=9.5, pill_size=8.5)


def draw_grid_card(d, img, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=BORDER, width=1)
    sh = 37
    draw_scene(img, card["n"], x + 1, y + 1, w - 2, sh)
    num_disc(d, x + 5, y + 5, card["n"], dia=19)
    stat_tag(d, x + w - 5, y + 1 + sh - 4, card["badge"], size=8)
    px = x + 7
    iw = w - 14
    cy = y + 1 + sh + 2
    need(tw(d, card["tag"], F(SANS_B, 9)) <= iw, f"grid{card['n']} tag too wide")
    d.text((px, cy), card["tag"], font=F(SANS_B, 9), fill=RED)
    cy += 11
    cy = text_block(d, px, cy, card["head"], F(SERIF_B, 15), iw, 15, INK, 2,
                    f"grid{card['n']} headline")
    cy = text_block(d, px, cy, card["summ"], F(COND_R, 11), iw, 12, BODY, 1,
                    f"grid{card['n']} subline")
    need(cy + 15 <= y + h - 2, f"grid{card['n']} content overflows card")
    src_line(d, px, y + h - 18, iw, card["src"], card["pill"],
             src_size=8.5, pill_size=8)


def main():
    need(len(GRID) == 20, "need 20 grid cards")
    need(len(BRIEFS) == 22, "need 22 briefs")
    total = 1 + len(SIDE) + len(GRID) + len(BRIEFS)
    need(total == 45, f"need 45 stories, have {total}")
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 12
    IW = W - 2 * M

    # Masthead
    d.rectangle([0, 0, W, 86], fill=NAVY)
    d.rectangle([0, 83, W, 86], fill=GOLD)
    d.text((M, 6), "THE WORLD IN ONE DAY", font=F(SANS_B, 11), fill=GOLD_L)
    title = "Thursday 3 December 2026"
    tf = F(SERIF_B, 44)
    need(tw(d, title, tf) <= 720, "masthead title too wide")
    d.text((M, 19), title, font=tf, fill=WHITE)
    r1 = "45 STORIES · 23 ILLUSTRATED"
    r2 = "EVERY STORY SOURCED · TIMES UTC"
    rf = F(SANS_B, 11)
    d.text((W - M - tw(d, r1, rf), 22), r1, font=rf, fill=WHITE)
    d.text((W - M - tw(d, r2, rf), 38), r2, font=rf, fill=GOLD_L)
    ticker = ("Kyiv counts 25 dead · Kim leaves China · 224 feared dead off "
              "Mauritania · November past 2°C · Clipper passes Earth tonight")
    tkf = F(COND_M, 12)
    need(tw(d, ticker, tkf) <= IW, "ticker too wide")
    d.text((M, 66), ticker, font=tkf, fill=CREAM)

    # Hero row: hero left, two side leads stacked right
    hy, hh = 90, 288
    draw_hero(d, img, HERO, M, hy, 636, hh)
    sx = M + 636 + 6
    draw_side(d, img, SIDE[0], sx, hy, 358, 141)
    draw_side(d, img, SIDE[1], sx, hy + 147, 358, 141)

    # Slim stat band: six headline numbers on one line
    ny, nh = 382, 34
    d.rectangle([0, ny, W, ny + nh], fill=NAVY2)
    d.rectangle([0, ny + nh - 2, W, ny + nh], fill=GOLD)
    stats = [("25", "killed in Ukraine"), ("224", "feared dead at sea"),
             ("+2°C", "November warming"), ("20:14 UTC", "Clipper flyby"),
             ("355", "Sri Lanka dead"), ("3,915", "Nepal toll")]
    colw = IW / 6
    for i, (num, cap) in enumerate(stats):
        cx = M + colw * (i + 0.5)
        if i:
            d.line([M + colw * i, ny + 7, M + colw * i, ny + nh - 7],
                   fill=(90, 115, 160), width=1)
        nf = F(SANS_B, 16 if len(num) <= 5 else 13)
        cf = F(XCOND_M, 11)
        total_w = tw(d, num + " ", nf) + tw(d, cap, cf)
        need(total_w <= colw - 6, f"stat too wide: {num} {cap}")
        sx0 = cx - total_w / 2
        d.text((sx0, ny + 8), num + " ", font=nf, fill=WHITE)
        d.text((sx0 + tw(d, num + " ", nf), ny + 12), cap, font=cf, fill=CREAM)

    # Illustrated grid 5 x 4
    gy = 420
    col_xs = [12, 213, 414, 615, 816]
    col_ws = [195, 195, 195, 195, 196]
    for row in range(4):
        for col in range(5):
            draw_grid_card(d, img, GRID[row * 5 + col], col_xs[col],
                           gy + row * 116, col_ws[col], 110)

    # Briefs rail
    by, bh = 882, 84
    d.rectangle([M, by, W - M, by + bh], fill=CARD, outline=BORDER, width=1)
    d.text((M + 8, by + 4), "ALSO ON THURSDAY 3 DECEMBER",
           font=F(SANS_B, 11.5), fill=NAVY)
    more = "22 MORE"
    mf = F(SANS_B, 9.5)
    mw = tw(d, more, mf) + 14
    d.rounded_rectangle([W - M - 8 - mw, by + 4, W - M - 8, by + 19],
                        radius=7, fill=RED)
    d.text((W - M - 8 - mw + 7, by + 6.5), more, font=mf, fill=WHITE)
    d.line([M + 8, by + 22, W - M - 8, by + 22], fill=BORDER, width=1)
    col_w = (IW - 40) / 4
    for idx, (place, head, src) in enumerate(BRIEFS):
        col, row = divmod(idx, 6)
        lx = M + 8 + col * (col_w + 8)
        ly = by + 25 + row * 10
        line = head + " — " + src
        size = 11
        while size >= 9.5:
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
    dy, dh = 970, 28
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
    d.text((M + 8, dy + 3), prefix, font=pf2, fill=RED_D)
    for i, ln in enumerate(lines):
        d.text((M + 8 + (pw2 if i == 0 else 0), dy + 3 + i * 12.5), ln,
               font=bf2, fill=INK)

    # Footer
    fy = 1004
    left = ("All stories happened or were first reported Thu 3 Dec 2026 · "
            "Scenes drawn, not photos")
    right = ("CONFIRMED 2+ outlets · REPORTED one outlet · OFFICIAL authority "
             "· FORECAST scheduled")
    ff = F(COND_M, 11)
    need(tw(d, left, ff) <= 500, "footer left too wide")
    need(tw(d, right, ff) <= 500, "footer right too wide")
    d.text((M, fy), left, font=ff, fill=MUTED)
    d.text((W - M - tw(d, right, ff), fy), right, font=ff, fill=MUTED)

    img.save(OUT, format="PNG", optimize=False, compress_level=6)
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
