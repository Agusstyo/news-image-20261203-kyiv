#!/usr/bin/env python3
"""Compose the v6 front page for news-image-20261203.

One 1024x1024 newspaper front page for Thursday 3 December 2026, drawn
entirely with PIL primitives (no photographs, no downloads, no random
state), so two runs write byte-identical PNG bytes.

What v6 changes over the counted v5 entry: the Kyiv hero scene is taller
and built in layers (dawn sky, distant skyline, smoke, searchlights,
two detailed buildings, a foreground street with rubble and a fire
crew); the four strongest one-line briefs (Chernihiv, Wall Street,
Sudan hunger, Poland/NATO) are promoted to pictured feature cards, for
27 illustrated stories in all; every scene uses multi-stop gradients
and saturated colour so the page still reads at 300 px wide. The story
facts are the verified 3 December 2026 facts carried by the v5
edition; nothing from 4 December is added. Total breadth stays 45
stories: 27 pictured cards plus an 18-item briefs rail.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# ---------------------------------------------------------------- palette
PAPER = (247, 241, 228)
PAPER_DOT = (236, 228, 208)
CARD = (255, 254, 248)
NAVY = (10, 26, 58)
NAVY2 = (20, 44, 88)
NAVY3 = (32, 62, 116)
RED = (204, 28, 36)
RED_D = (150, 20, 28)
GOLD = (222, 168, 32)
GOLD_L = (252, 214, 100)
INK = (18, 18, 20)
BODY = (38, 38, 40)
MUTED = (98, 90, 76)
BORDER = (198, 184, 150)
SHADOW = (214, 204, 180)
WHITE = (255, 255, 255)

PILL_FILL = {
    "CONFIRMED": (16, 120, 64),
    "REPORTED": (22, 92, 196),
    "FORECAST": (158, 112, 0),
    "OFFICIAL": (32, 46, 54),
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


def wrap_lines(d, text, font, maxw):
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


def draw_wrapped(d, x, y, text, font, maxw, lh, fill, max_lines, what):
    lines = wrap_lines(d, text, font, maxw)
    need(len(lines) <= max_lines,
         f"{what} needs {len(lines)} lines > {max_lines}: {text!r}")
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=font, fill=fill)
    return y + len(lines) * lh


def draw_centered(d, cx, y, text, font, fill):
    d.text((cx - tw(d, text, font) / 2, y), text, font=font, fill=fill)


def _lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def vgrad(d, x, y, w, h, stops):
    """Vertical gradient through (position, colour) stops, row by row."""
    h = int(h)
    for row in range(h):
        t = row / max(h - 1, 1)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                col = _lerp(c0, c1, (t - p0) / max(p1 - p0, 1e-9))
                break
        else:
            col = stops[-1][1]
        d.line([x, y + row, x + w, y + row], fill=col)


def hgrad(d, x, y, w, h, stops):
    w = int(w)
    for col_i in range(w):
        t = col_i / max(w - 1, 1)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                col = _lerp(c0, c1, (t - p0) / max(p1 - p0, 1e-9))
                break
        else:
            col = stops[-1][1]
        d.line([x + col_i, y, x + col_i, y + h], fill=col)


def card_box(d, x, y, w, h, radius=6):
    d.rounded_rectangle([x + 2, y + 3, x + w + 2, y + h + 3],
                        radius=radius, fill=SHADOW)
    d.rounded_rectangle([x, y, x + w, y + h], radius=radius,
                        fill=CARD, outline=BORDER, width=1)


def pill(d, x_right, y, label, size=9):
    font = F(SANS_B, size)
    w = tw(d, label, font) + 16
    h = size + 7
    x0 = x_right - w
    d.rounded_rectangle([x0, y, x_right, y + h], radius=h // 2,
                        fill=PILL_FILL[label])
    d.text((x0 + (w - tw(d, label, font)) / 2, y + 3), label,
           font=font, fill=WHITE)
    return w


def num_disc(d, x, y, n, dia=24):
    d.ellipse([x + 1, y + 2, x + dia + 1, y + dia + 2], fill=(120, 110, 92))
    d.ellipse([x, y, x + dia, y + dia], fill=RED, outline=WHITE, width=2)
    font = F(SANS_B, 14 if dia >= 24 else 11)
    s = str(n)
    d.text((x + (dia - tw(d, s, font)) / 2, y + dia / 2 - 9), s,
           font=font, fill=WHITE)


def stat_badge(d, x_right, y_bottom, text, size=10):
    font = F(SANS_B, size)
    w = tw(d, text, font) + 14
    h = size + 7
    x0 = x_right - w
    y0 = y_bottom - h
    d.rectangle([x0, y0, x_right, y_bottom], fill=RED)
    d.text((x0 + 7, y0 + 3), text, font=font, fill=WHITE)


def source_row(d, x, y, inner_w, src, pill_label, src_size=8, pill_size=8):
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


def paper_texture(img, count=5200):
    """Sparse deterministic paper grain under the cards."""
    d = ImageDraw.Draw(img)
    state = 20261203
    for _ in range(count):
        state = (state * 1103515245 + 12345) % (2 ** 31)
        px = state % W
        state = (state * 1103515245 + 12345) % (2 ** 31)
        py = state % H
        d.point((px, py), fill=PAPER_DOT)


def paste_scene(img, scene_fn, x, y, w, h):
    """Render one scene on its own canvas, then paste it clipped to its box.

    Drawing on a private canvas keeps wide primitives (Earth limbs,
    arcs) inside the picture box instead of spilling over neighbours.
    """
    tmp = Image.new("RGB", (int(w), int(h)), PAPER)
    td = ImageDraw.Draw(tmp)
    scene_fn(td, 0, 0, int(w), int(h))
    img.paste(tmp, (int(x), int(y)))


# ------------------------------------------------------------------ stories
# Facts: the verified 3 December 2026 facts of the v5 edition. Cards
# 24-27 promote four v5 briefs; the briefs rail keeps the other 18.
HERO = dict(
    n=1, tag="UKRAINE · WAR",
    head="Kyiv counts 25 dead;\nembassy and opera hit",
    summ=("Wednesday's strikes hit the German embassy and the National "
          "Opera; 90+ hurt. Thursday: 4 more killed at Obolon mall."),
    why="Strikes now hit embassies; NATO warns the war could spread.",
    src="BBC · REUTERS", pill="CONFIRMED", badge="25 KILLED",
)

SIDE = [
    dict(n=2, tag="CHINA · NORTH KOREA",
         head="Kim Jong Un ends China visit, heads home",
         summ=("Seoul's spy agency expected him back Thursday after talks "
               "with Xi; first trip billed a 'state visit'."),
         src="YONHAP · NIS", pill="REPORTED", badge="VISIT ENDS"),
    dict(n=3, tag="GLOBAL · CLIMATE",
         head="November is first month past 2°C of warming",
         summ=("AFP analysis of Copernicus data; daily record 2.24°C "
               "above 1850–1900, 23 Nov."),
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

FEATURES = [
    dict(n=24, tag="UKRAINE · ENERGY", head="Chernihiv strike blacks out 200,000",
         summ="Energy strike leaves 200,000 in the dark.",
         src="REUTERS", pill="REPORTED", badge="200,000 DARK"),
    dict(n=25, tag="UNITED STATES · MARKETS", head="Dow futures fall 208 on AI sell-off",
         summ="AI stocks sold off; futures down 208 points.",
         src="INVESTOPEDIA", pill="REPORTED", badge="−208"),
    dict(n=26, tag="AFRICA · HUNGER", head="Sudan: 19m face hunger, UN warns",
         summ="Africa famine risk rising, says the UN.",
         src="UN · AL JAZEERA", pill="OFFICIAL", badge="19M HUNGRY"),
    dict(n=27, tag="EUROPE · NATO", head="Poland urges NATO shootdowns",
         summ="Rubio warns the war could spill over.",
         src="REUTERS", pill="REPORTED", badge="NATO"),
]

BRIEFS = [
    ("AUSTRALIA", "M5.3 quake shakes Mackay", "ABC AUSTRALIA"),
    ("JAPAN", "Rejects China's East China Sea claims", "SCMP · BLOOMBERG"),
    ("HAITI", "Salvadoran troops move on gangs", "FRANCE 24"),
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
    ("25", "killed in Ukraine"),
    ("224", "feared dead at sea"),
    ("+2°C", "November warming"),
    ("20:14 UTC", "Clipper flyby"),
    ("355", "Sri Lanka dead"),
    ("3,915", "Nepal toll"),
]

DATE_CHECK = (
    "Buffett & Michael Caine died 1 Dec (tributes today) · Spain voted 29 Nov · "
    "Kim Keon Hee term upheld 19 Nov · UAE left Sudan Quad 2 Dec · "
    "Kim reached Beijing 1 Dec — today the visit ends · "
    "Kyiv was struck 2 Dec — today Kyiv counts the dead"
)


# ------------------------------------------------------------ scene helpers
def puff(d, cx, cy, r, fill, shade):
    """One smoke/cloud puff: shaded underside, lit top lobes."""
    d.ellipse([cx - r * 1.15, cy - r * 0.45, cx + r * 1.15, cy + r * 0.85],
              fill=shade)
    for ox, oy, rr in ((0, 0, r), (-r * 0.85, r * 0.22, r * 0.72),
                       (r * 0.85, r * 0.22, r * 0.72), (-r * 0.3, -r * 0.3, r * 0.62),
                       (r * 0.35, -r * 0.25, r * 0.58)):
        d.ellipse([cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr],
                  fill=fill)


def flame(d, cx, base_y, fh, fw):
    """Three-layer teardrop flame with a pale halo."""
    d.ellipse([cx - fw * 1.5, base_y - fh * 0.55, cx + fw * 1.5,
               base_y + fh * 0.12], fill=(252, 230, 168))
    d.polygon([(cx - fw, base_y), (cx - fw * 0.25, base_y - fh * 0.55),
               (cx, base_y - fh), (cx + fw * 0.35, base_y - fh * 0.5),
               (cx + fw, base_y)], fill=(232, 104, 24))
    d.polygon([(cx - fw * 0.62, base_y), (cx, base_y - fh * 0.68),
               (cx + fw * 0.62, base_y)], fill=(248, 166, 40))
    d.polygon([(cx - fw * 0.3, base_y), (cx, base_y - fh * 0.38),
               (cx + fw * 0.3, base_y)], fill=(254, 224, 110))


def drone(d, cx, cy, s, fill=(26, 26, 32)):
    """Quadcopter seen from below: crossed arms, rotor discs, body."""
    d.line([cx - s, cy - s * 0.72, cx + s, cy + s * 0.72], fill=fill, width=2)
    d.line([cx - s, cy + s * 0.72, cx + s, cy - s * 0.72], fill=fill, width=2)
    for ox, oy in ((-s, -s * 0.72), (s, -s * 0.72), (-s, s * 0.72), (s, s * 0.72)):
        d.ellipse([cx + ox - s * 0.34, cy + oy - s * 0.16,
                   cx + ox + s * 0.34, cy + oy + s * 0.16],
                  outline=fill, width=1)
    d.rectangle([cx - s * 0.42, cy - s * 0.3, cx + s * 0.42, cy + s * 0.3],
                fill=fill)
    d.ellipse([cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6], fill=(255, 90, 70))


def wave_rows(d, x, y, w, rows, gap, fill, amp=2.2, width=2):
    for i in range(rows):
        yy = y + i * gap
        pts = []
        for k in range(17):
            pts.append((x + w * k / 16, yy + amp * math.sin(k * 1.7 + i * 0.9)))
        d.line(pts, fill=fill, width=width)


def star5(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)


def figure(d, cx, base_y, s, fill=(30, 30, 36)):
    """Standing silhouette: head, torso, legs, one raised arm."""
    d.ellipse([cx - s * 0.16, base_y - s, cx + s * 0.16, base_y - s * 0.68],
              fill=fill)
    d.line([cx, base_y - s * 0.68, cx, base_y - s * 0.32], fill=fill, width=3)
    d.line([cx, base_y - s * 0.32, cx - s * 0.2, base_y], fill=fill, width=3)
    d.line([cx, base_y - s * 0.32, cx + s * 0.22, base_y], fill=fill, width=3)
    d.line([cx, base_y - s * 0.6, cx + s * 0.34, base_y - s * 0.78],
           fill=fill, width=3)


def window_grid(d, x, y, w, h, cols, rows, lit, dark, seed=0):
    cw, ch = w / cols, h / rows
    for r in range(rows):
        for c in range(cols):
            wx = x + c * cw + cw * 0.22
            wy = y + r * ch + ch * 0.2
            on = (r * 7 + c * 3 + seed) % 3 != 0
            d.rectangle([wx, wy, wx + cw * 0.56, wy + ch * 0.6],
                        fill=lit if on else dark)


def tree(d, cx, base_y, s, leaf=(40, 108, 56)):
    d.line([cx, base_y, cx, base_y - s * 0.45], fill=(92, 66, 38), width=3)
    for ox, oy, rr in ((0, -s * 0.72, s * 0.34), (-s * 0.24, -s * 0.52, s * 0.26),
                       (s * 0.24, -s * 0.52, s * 0.26)):
        d.ellipse([cx + ox - rr, base_y + oy - rr, cx + ox + rr,
                   base_y + oy + rr], fill=leaf)


def burst(d, cx, cy, r, fill=(255, 176, 56), core=(255, 232, 150)):
    for k in range(8):
        ang = k * math.pi / 4
        d.line([cx, cy, cx + r * math.cos(ang), cy + r * math.sin(ang)],
               fill=fill, width=2)
    d.ellipse([cx - r * 0.32, cy - r * 0.32, cx + r * 0.32, cy + r * 0.32],
              fill=core)


def dashed(d, x0, y0, x1, y1, fill, width=2, dash=5, gap=4):
    dist = math.hypot(x1 - x0, y1 - y0)
    if dist < 1:
        return
    ux, uy = (x1 - x0) / dist, (y1 - y0) / dist
    t = 0.0
    while t < dist:
        t2 = min(t + dash, dist)
        d.line([x0 + ux * t, y0 + uy * t, x0 + ux * t2, y0 + uy * t2],
               fill=fill, width=width)
        t += dash + gap


# ------------------------------------------------------------------- hero
def scene_kyiv(d, x, y, w, h):
    """Kyiv at dawn: embassy and opera hit, layered foreground to sky."""
    vgrad(d, x, y, w, h, [(0.0, (14, 22, 62)), (0.34, (58, 58, 108)),
                          (0.60, (188, 92, 72)), (0.82, (244, 160, 86)),
                          (1.0, (250, 198, 116))])
    # dawn glow low behind the opera dome
    gx, gy = x + w * 0.72, y + h * 0.66
    for rr, col in ((h * 0.34, (250, 190, 110)), (h * 0.24, (252, 208, 128)),
                    (h * 0.15, (254, 226, 156))):
        d.ellipse([gx - rr, gy - rr, gx + rr, gy + rr], fill=col)
    # distant skyline silhouette
    horizon = y + h * 0.68
    skyline = [(0.00, 0.20), (0.05, 0.30), (0.10, 0.22), (0.16, 0.34),
               (0.22, 0.24), (0.30, 0.30), (0.38, 0.20), (0.46, 0.32),
               (0.54, 0.24), (0.62, 0.30), (0.70, 0.20), (0.78, 0.32),
               (0.86, 0.24), (0.93, 0.30), (1.00, 0.22)]
    pts = [(x, horizon)]
    for fx, fh in skyline:
        pts.append((x + w * fx, horizon - h * fh * 0.42))
    pts.append((x + w, horizon))
    d.polygon(pts, fill=(52, 58, 92))
    # searchlight cones (nested, lightest core last)
    for bx, tx_ in ((0.10, 0.34), (0.92, 0.62)):
        for shrink, col in ((0.0, (238, 210, 140)), (0.35, (250, 228, 168)),
                            (0.62, (254, 242, 196))):
            half = w * 0.045 * (1 - shrink * 0.7)
            d.polygon([(x + w * bx - half * 0.4, y + h),
                       (x + w * tx_ - half, y + h * 0.05),
                       (x + w * tx_ + half, y + h * 0.05),
                       (x + w * bx + half * 0.4, y + h)], fill=col)
    # smoke plumes drifting from both buildings
    for fx, fy, r in ((0.70, 0.20, 0.022), (0.76, 0.13, 0.030),
                      (0.83, 0.22, 0.020), (0.34, 0.15, 0.019),
                      (0.40, 0.09, 0.024), (0.62, 0.30, 0.016)):
        puff(d, x + w * fx, y + h * fy, w * r, (138, 136, 146), (108, 106, 118))
    # drones at three depths
    drone(d, x + w * 0.13, y + h * 0.16, w * 0.030)
    drone(d, x + w * 0.44, y + h * 0.10, w * 0.020)
    drone(d, x + w * 0.56, y + h * 0.22, w * 0.016)
    drone(d, x + w * 0.90, y + h * 0.12, w * 0.018)
    # tracer fire rising from rooftops
    dashed(d, x + w * 0.28, y + h * 0.82, x + w * 0.42, y + h * 0.30,
           (255, 198, 96), width=2)
    dashed(d, x + w * 0.60, y + h * 0.84, x + w * 0.52, y + h * 0.36,
           (255, 198, 96), width=2)
    base = y + h * 0.86
    # ---- German embassy (left): shaded block, pediment, columns, flag
    ex, ew, eh = x + w * 0.035, w * 0.415, h * 0.66
    ey = base - eh
    d.polygon([(ex + ew, ey + eh * 0.22), (ex + ew + w * 0.018, ey + eh * 0.30),
               (ex + ew + w * 0.018, base), (ex + ew, base)],
              fill=(204, 192, 164))
    d.rectangle([ex, ey + eh * 0.22, ex + ew, base], fill=(242, 234, 214),
                outline=(92, 80, 60), width=1)
    d.polygon([(ex - 6, ey + eh * 0.24), (ex + ew / 2, ey - eh * 0.04),
               (ex + ew + 6, ey + eh * 0.24)], fill=(162, 78, 58),
              outline=(110, 52, 38))
    d.ellipse([ex + ew * 0.44, ey + eh * 0.10, ex + ew * 0.56, ey + eh * 0.20],
              fill=(242, 234, 214), outline=(110, 52, 38), width=1)
    for i in range(8):
        cx = ex + ew * (0.065 + i * 0.124)
        d.rectangle([cx - 3.5, ey + eh * 0.30, cx + 3.5, base - 3],
                    fill=WHITE, outline=(124, 112, 88), width=1)
        d.rectangle([cx + 1.5, ey + eh * 0.30, cx + 3.5, base - 3],
                    fill=(216, 208, 188))
    window_grid(d, ex + ew * 0.05, ey + eh * 0.36, ew * 0.9, eh * 0.5,
                7, 2, (250, 208, 96), (58, 74, 96), seed=2)
    # blast scorch: jagged hole in the facade, with cracks
    bx, by = ex + ew * 0.72, ey + eh * 0.48
    jag = [(bx - ew * 0.09, by), (bx - ew * 0.05, by - eh * 0.11),
           (bx + ew * 0.01, by - eh * 0.07), (bx + ew * 0.07, by - eh * 0.12),
           (bx + ew * 0.10, by - eh * 0.02), (bx + ew * 0.06, by + eh * 0.08),
           (bx, by + eh * 0.12), (bx - ew * 0.06, by + eh * 0.07)]
    d.polygon(jag, fill=(38, 34, 32))
    for ang in (0.4, 1.2, 2.2, 3.4, 4.4, 5.4):
        d.line([bx, by, bx + ew * 0.13 * math.cos(ang),
                by + eh * 0.16 * math.sin(ang)], fill=(38, 34, 32), width=1)
    flame(d, ex + ew * 0.72, ey + eh * 0.30, h * 0.20, w * 0.024)
    flame(d, ex + ew * 0.20, ey + eh * 0.62, h * 0.11, w * 0.014)
    # German flag, slight wave
    fx = ex + ew * 0.14
    d.line([fx, ey - h * 0.16, fx, ey + eh * 0.08], fill=(62, 58, 52), width=2)
    fw, fh = w * 0.062, h * 0.11
    fy = ey - h * 0.16
    d.polygon([(fx, fy), (fx + fw, fy + fh * 0.06), (fx + fw, fy + fh * 0.36),
               (fx, fy + fh / 3)], fill=(18, 18, 18))
    d.polygon([(fx, fy + fh / 3), (fx + fw, fy + fh * 0.36),
               (fx + fw, fy + fh * 0.68), (fx, fy + 2 * fh / 3)],
              fill=(206, 30, 40))
    d.polygon([(fx, fy + 2 * fh / 3), (fx + fw, fy + fh * 0.68),
               (fx + fw, fy + fh), (fx, fy + fh)], fill=(242, 202, 60))
    # ---- National Opera (right): ribbed dome, glowing arches, UA flag
    ox, ow, oh = x + w * 0.535, w * 0.42, h * 0.60
    oy = base - oh
    d.polygon([(ox + ow, oy + oh * 0.28), (ox + ow + w * 0.016, oy + oh * 0.36),
               (ox + ow + w * 0.016, base), (ox + ow, base)],
              fill=(210, 198, 168))
    d.rectangle([ox, oy + oh * 0.28, ox + ow, base], fill=(246, 238, 220),
                outline=(92, 80, 60), width=1)
    d.pieslice([ox + ow * 0.28, oy - oh * 0.30, ox + ow * 0.72, oy + oh * 0.30],
               start=180, end=360, fill=(78, 120, 94), outline=(54, 88, 66),
               width=1)
    d.pieslice([ox + ow * 0.50, oy - oh * 0.30, ox + ow * 0.72, oy + oh * 0.30],
               start=270, end=360, fill=(62, 100, 78))
    for k in range(5):
        ang = math.pi + k * math.pi / 4
        d.line([ox + ow * 0.5, oy, ox + ow * 0.5 + ow * 0.22 * math.cos(ang),
                oy + oh * 0.30 * math.sin(ang)], fill=(54, 88, 66), width=1)
    d.rectangle([ox + ow * 0.48, oy - oh * 0.42, ox + ow * 0.52, oy - oh * 0.29],
                fill=(54, 88, 66))
    d.ellipse([ox + ow * 0.485, oy - oh * 0.50, ox + ow * 0.515, oy - oh * 0.42],
              fill=GOLD)
    for i in range(7):
        cx = ox + ow * (0.07 + i * 0.143)
        d.rectangle([cx - 3.5, oy + oh * 0.38, cx + 3.5, base - 3],
                    fill=WHITE, outline=(124, 112, 88), width=1)
        d.rectangle([cx + 1.5, oy + oh * 0.38, cx + 3.5, base - 3],
                    fill=(220, 212, 192))
    for i in range(6):
        wx = ox + ow * (0.14 + i * 0.143) - 5
        d.pieslice([wx, oy + oh * 0.48, wx + 10, oy + oh * 0.60],
                   start=180, end=360, fill=(252, 212, 102))
        d.rectangle([wx, oy + oh * 0.54, wx + 10, oy + oh * 0.74],
                    fill=(252, 212, 102))
    flame(d, ox + ow * 0.88, oy + oh * 0.32, h * 0.15, w * 0.019)
    ufx = ox + ow * 0.12
    d.line([ufx, oy - h * 0.10, ufx, oy + oh * 0.14], fill=(62, 58, 52), width=2)
    d.rectangle([ufx, oy - h * 0.10, ufx + w * 0.045, oy - h * 0.055],
                fill=(52, 116, 196))
    d.rectangle([ufx, oy - h * 0.055, ufx + w * 0.045, oy - h * 0.01],
                fill=(250, 206, 60))
    # ---- foreground street: rubble, fire crew, hose arc
    d.rectangle([x, base, x + w, y + h], fill=(52, 48, 44))
    d.rectangle([x, base, x + w, base + 3], fill=(88, 80, 70))
    for fx, s in ((0.08, 0.06), (0.30, 0.045), (0.52, 0.06), (0.74, 0.045),
                  (0.90, 0.05)):
        rx = x + w * fx
        d.polygon([(rx, base + 3), (rx + w * s * 0.5, base - h * 0.055),
                   (rx + w * s, base + 3)], fill=(104, 96, 84))
        d.polygon([(rx + w * s * 0.2, base + 3), (rx + w * s * 0.5, base - h * 0.03),
                   (rx + w * s * 0.8, base + 3)], fill=(132, 122, 104))
    # fire truck silhouette, far left foreground
    tx, ty = x + w * 0.015, base - h * 0.13
    d.rectangle([tx, ty, tx + w * 0.11, base + h * 0.05], fill=(140, 30, 34))
    d.rectangle([tx + w * 0.11, ty + h * 0.04, tx + w * 0.145, base + h * 0.05],
                fill=(120, 26, 30))
    d.rectangle([tx + w * 0.115, ty + h * 0.055, tx + w * 0.14, ty + h * 0.10],
                fill=(170, 208, 230))
    d.rectangle([tx + w * 0.008, ty + h * 0.05, tx + w * 0.10, ty + h * 0.085],
                fill=(226, 226, 232))
    for wx in (0.025, 0.095, 0.13):
        cx = tx + w * wx
        d.ellipse([cx - 5, base + h * 0.03, cx + 5, base + h * 0.09],
                  fill=(24, 24, 26))
    d.ellipse([tx + w * 0.05, ty - 4, tx + w * 0.05 + 7, ty + 2],
              fill=(255, 80, 70))
    d.ellipse([tx + w * 0.075, ty - 4, tx + w * 0.075 + 7, ty + 2],
              fill=(90, 160, 255))
    # crew figures + water arc toward the embassy roof fire
    figure(d, x + w * 0.20, y + h * 0.985, h * 0.14)
    figure(d, x + w * 0.25, y + h * 0.985, h * 0.12)
    arc = []
    for k in range(13):
        t = k / 12
        arc.append((x + w * (0.21 + 0.16 * t),
                    y + h * (0.88 - 0.42 * math.sin(t * math.pi * 0.62))))
    d.line(arc, fill=(168, 212, 240), width=2)
    # locator inset: Europe with Kyiv marked
    lx, ly, lw, lh = x + w * 0.80, y + h * 0.03, w * 0.185, h * 0.30
    d.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=4,
                        fill=(222, 238, 248), outline=WHITE, width=2)
    d.polygon([(lx + lw * 0.14, ly + lh * 0.66), (lx + lw * 0.26, ly + lh * 0.30),
               (lx + lw * 0.46, ly + lh * 0.14), (lx + lw * 0.72, ly + lh * 0.22),
               (lx + lw * 0.90, ly + lh * 0.42), (lx + lw * 0.82, ly + lh * 0.72),
               (lx + lw * 0.56, ly + lh * 0.84), (lx + lw * 0.32, ly + lh * 0.80)],
              fill=(234, 222, 194), outline=(148, 134, 104), width=1)
    px, py = lx + lw * 0.68, ly + lh * 0.46
    star5(d, px, py, 6, RED)
    d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=WHITE)
    d.text((lx + 4, ly + lh - 13), "KYIV", font=F(SANS_B, 9), fill=NAVY)
    d.rectangle([x, y, x + w, y + h], outline=(24, 28, 48), width=2)


def scene_kim_train(d, x, y, w, h):
    """Armoured train leaving Beijing under two flags."""
    vgrad(d, x, y, w, h, [(0.0, (186, 220, 210)), (0.6, (222, 236, 216)),
                          (1.0, (238, 242, 224))])
    d.polygon([(x, y + h * 0.62), (x + w * 0.26, y + h * 0.14),
               (x + w * 0.52, y + h * 0.62)], fill=(122, 152, 130))
    d.polygon([(x + w * 0.38, y + h * 0.62), (x + w * 0.66, y + h * 0.20),
               (x + w, y + h * 0.62)], fill=(96, 130, 108))
    d.polygon([(x + w * 0.66, y + h * 0.20), (x + w * 0.60, y + h * 0.32),
               (x + w * 0.72, y + h * 0.32)], fill=WHITE)
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(198, 208, 190))
    d.polygon([(x + w * 0.02, y + h * 0.28), (x + w * 0.30, y + h * 0.15),
               (x + w * 0.58, y + h * 0.28), (x + w * 0.58, y + h * 0.35),
               (x + w * 0.02, y + h * 0.35)], fill=(154, 72, 60))
    d.line([x + w * 0.30, y + h * 0.15, x + w * 0.30, y + h * 0.35],
           fill=(120, 56, 46), width=2)
    # train: two cars, gold stripe, lit windows, motion lines
    tx, ty, twd, th = x + w * 0.07, y + h * 0.50, w * 0.72, h * 0.33
    d.rectangle([tx, ty, tx + twd, ty + th], fill=(24, 102, 58),
                outline=(14, 64, 36), width=1)
    d.rectangle([tx, ty + th * 0.55, tx + twd, ty + th * 0.73],
                fill=(242, 200, 80))
    d.rectangle([tx + twd * 0.85, ty - th * 0.18, tx + twd, ty + th],
                fill=(20, 90, 50), outline=(14, 64, 36), width=1)
    d.line([tx + twd * 0.42, ty, tx + twd * 0.42, ty + th],
           fill=(14, 64, 36), width=2)
    for i in range(7):
        wx = tx + twd * (0.045 + i * 0.115)
        d.rectangle([wx, ty + th * 0.15, wx + twd * 0.085, ty + th * 0.43],
                    fill=(252, 222, 130) if i % 2 else (210, 236, 246))
    for fx in (0.13, 0.34, 0.56, 0.79, 0.93):
        cx = tx + twd * fx
        d.ellipse([cx - 5, ty + th - 2, cx + 5, ty + th + 8], fill=(36, 36, 36))
    d.line([x + w * 0.03, ty + th + 10, x + w * 0.88, ty + th + 10],
           fill=(84, 84, 84), width=2)
    for i in range(10):
        sx = x + w * (0.05 + i * 0.09)
        d.line([sx, ty + th + 6, sx, ty + th + 14], fill=(112, 98, 80), width=2)
    for k in range(3):
        d.line([x + w * 0.01, ty + th * (0.2 + k * 0.25),
                x + w * 0.055, ty + th * (0.2 + k * 0.25)],
               fill=(150, 170, 160), width=2)
    # flags: China left, North Korea right
    for px in (x + w * 0.10, x + w * 0.865):
        d.line([px, y + h * 0.08, px, y + h * 0.86], fill=(64, 64, 64), width=2)
        d.ellipse([px - 2, y + h * 0.08 - 3, px + 2, y + h * 0.08 + 1],
                  fill=GOLD)
    fw, fh = w * 0.115, h * 0.32
    cx0, cy0 = x + w * 0.10, y + h * 0.08
    d.rectangle([cx0, cy0, cx0 + fw, cy0 + fh], fill=(206, 30, 40),
                outline=(118, 118, 118), width=1)
    star5(d, cx0 + fw * 0.28, cy0 + fh * 0.30, 5.5, (252, 216, 72))
    for ox, oy in ((0.52, 0.14), (0.58, 0.32), (0.58, 0.52), (0.52, 0.68)):
        star5(d, cx0 + fw * ox, cy0 + fh * oy, 2.6, (252, 216, 72))
    fx0, fy0 = x + w * 0.865, y + h * 0.08
    d.rectangle([fx0, fy0, fx0 + fw, fy0 + fh], fill=WHITE,
                outline=(118, 118, 118), width=1)
    d.rectangle([fx0, fy0, fx0 + fw, fy0 + fh * 0.15], fill=(32, 76, 156))
    d.rectangle([fx0, fy0 + fh * 0.30, fx0 + fw, fy0 + fh * 0.70],
                fill=(200, 36, 44))
    d.rectangle([fx0, fy0 + fh * 0.85, fx0 + fw, fy0 + fh], fill=(32, 76, 156))
    d.ellipse([fx0 + fw * 0.08, fy0 + fh * 0.38, fx0 + fw * 0.46,
               fy0 + fh * 0.64], fill=WHITE)
    star5(d, fx0 + fw * 0.27, fy0 + fh * 0.51, 4.2, (200, 36, 44))


def scene_climate(d, x, y, w, h):
    """Warming bars crossing 2C, thermometer and globe."""
    vgrad(d, x, y, w, h, [(0.0, (252, 238, 206)), (1.0, (254, 248, 228))])
    sx, sy = x + w * 0.08, y + h * 0.18
    d.ellipse([sx - 9, sy - 9, sx + 9, sy + 9], fill=(246, 160, 34))
    for k in range(8):
        ang = k * math.pi / 4
        d.line([sx + 11 * math.cos(ang), sy + 11 * math.sin(ang),
                sx + 15 * math.cos(ang), sy + 15 * math.sin(ang)],
               fill=(246, 160, 34), width=2)
    base = y + h * 0.88
    d.line([x + w * 0.10, y + h * 0.14, x + w * 0.10, base], fill=(86, 86, 86), width=2)
    d.line([x + w * 0.10, base, x + w * 0.64, base], fill=(86, 86, 86), width=2)
    dashed(d, x + w * 0.10, y + h * 0.30, x + w * 0.64, y + h * 0.30,
           (200, 36, 44), width=2, dash=6, gap=3)
    d.text((x + w * 0.11, y + h * 0.30 - 14), "2°C", font=F(SANS_B, 11),
           fill=(200, 36, 44))
    cols = [((64, 126, 190), (96, 160, 214)), ((76, 156, 178), (110, 186, 198)),
            ((226, 166, 56), (244, 194, 96)), ((232, 116, 46), (248, 150, 84)),
            ((206, 40, 36), (232, 80, 66))]
    for i, (c0, c1) in enumerate(cols):
        bh = h * (0.18 + i * 0.155)
        bx = x + w * (0.16 + i * 0.102)
        vgrad(d, bx, base - bh, w * 0.076, bh, [(0.0, c1), (1.0, c0)])
        d.rectangle([bx, base - bh, bx + w * 0.076, base],
                    outline=(90, 90, 90), width=1)
    tx = x + w * 0.76
    d.rounded_rectangle([tx - 7, y + h * 0.12, tx + 7, y + h * 0.66], radius=7,
                        fill=WHITE, outline=(86, 86, 86), width=2)
    d.rectangle([tx - 3, y + h * 0.26, tx + 3, y + h * 0.66], fill=(208, 40, 36))
    for k in range(4):
        ty = y + h * (0.20 + k * 0.11)
        d.line([tx + 7, ty, tx + 11, ty], fill=(86, 86, 86), width=1)
    d.ellipse([tx - 11, y + h * 0.60, tx + 11, y + h * 0.86], fill=(208, 40, 36),
              outline=(86, 86, 86), width=2)
    gx, gy, gr = x + w * 0.905, y + h * 0.32, min(w, h) * 0.14
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(66, 138, 200),
              outline=(42, 94, 138), width=1)
    d.ellipse([gx - gr * 0.58, gy - gr * 0.48, gx - gr * 0.04, gy - gr * 0.04],
              fill=(94, 176, 108))
    d.ellipse([gx + gr * 0.08, gy + gr * 0.04, gx + gr * 0.56, gy + gr * 0.46],
              fill=(94, 176, 108))
    d.arc([gx - gr, gy - gr * 0.4, gx + gr, gy + gr * 0.4], start=0, end=180,
          fill=(200, 228, 248), width=1)


# ------------------------------------------------------------- grid scenes
# Grid strips are wide and short (about 195x30): each scene is one bold
# silhouette over a gradient so it reads at thumbnail size.
def scene_boat(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (252, 224, 168)), (0.55, (252, 234, 192)),
                          (0.56, (44, 108, 168)), (1.0, (30, 84, 140))])
    sx, sy = x + w * 0.86, y + h * 0.26
    d.ellipse([sx - 8, sy - 8, sx + 8, sy + 8], fill=(246, 168, 36))
    wave_rows(d, x, y + h * 0.66, w, 2, h * 0.14, (156, 202, 236), amp=1.8)
    bx, by = x + w * 0.16, y + h * 0.52
    d.polygon([(bx, by), (bx + w * 0.52, by), (bx + w * 0.44, by + h * 0.30),
               (bx + w * 0.09, by + h * 0.30)], fill=(52, 42, 36))
    d.line([bx + w * 0.26, by, bx + w * 0.26, by - h * 0.42],
           fill=(52, 42, 36), width=2)
    d.polygon([(bx + w * 0.26, by - h * 0.42), (bx + w * 0.26, by - h * 0.05),
               (bx + w * 0.42, by - h * 0.05)], fill=WHITE)
    for fx in (0.10, 0.18, 0.26, 0.34, 0.42, 0.48):
        cx = bx + w * fx
        d.ellipse([cx - 3, by - 7, cx + 3, by - 1], fill=(26, 26, 26))
    rx, ry = x + w * 0.82, y + h * 0.76
    d.ellipse([rx - 6, ry - 6, rx + 6, ry + 6], fill=WHITE,
              outline=(206, 60, 50), width=3)


def scene_riyadh(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (12, 20, 50)), (1.0, (32, 42, 82))])
    for fx, fy in ((0.08, 0.20), (0.22, 0.40), (0.36, 0.14), (0.48, 0.34),
                   (0.88, 0.20), (0.70, 0.44)):
        cx, cy = x + w * fx, y + h * fy
        d.ellipse([cx - 1.3, cy - 1.3, cx + 1.3, cy + 1.3], fill=WHITE)
    tx, ty, twd, th = x + w * 0.60, y + h * 0.12, w * 0.24, h * 0.88
    d.rectangle([tx, ty, tx + twd, ty + th], fill=(120, 128, 142))
    d.polygon([(tx, ty), (tx + twd / 2, ty - h * 0.12), (tx + twd, ty)],
              fill=(90, 98, 112))
    window_grid(d, tx + 3, ty + 3, twd - 6, th - 6, 3, 4,
                (250, 212, 92), (66, 76, 94), seed=1)
    d.line([x + w * 0.04, y + h * 0.90, tx + twd * 0.4, ty + th * 0.30],
           fill=(255, 178, 78), width=3)
    d.line([x + w * 0.04, y + h * 0.90, tx + twd * 0.4, ty + th * 0.30],
           fill=(255, 242, 200), width=1)
    burst(d, tx + twd * 0.4, ty + th * 0.30, 10)
    for fx, fy in ((0.30, 0.58), (0.38, 0.66), (0.26, 0.68)):
        dx, dy = x + w * fx, y + h * fy
        d.ellipse([dx - 1.8, dy - 1.8, dx + 1.8, dy + 1.8],
                  fill=(255, 198, 112))


def scene_nvidia(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (214, 232, 246)), (1.0, (238, 244, 250))])
    cx = x + w * 0.26
    base_y = y + h * 0.90
    d.rectangle([cx - w * 0.22, base_y - h * 0.42, cx + w * 0.22, base_y],
                fill=(246, 244, 236), outline=(136, 136, 136), width=1)
    d.polygon([(cx - w * 0.24, base_y - h * 0.42), (cx, base_y - h * 0.64),
               (cx + w * 0.24, base_y - h * 0.42)], fill=(152, 122, 98))
    d.pieslice([cx - w * 0.12, base_y - h * 0.88, cx + w * 0.12,
                base_y - h * 0.58], start=180, end=360, fill=(90, 140, 174),
               outline=(66, 106, 136), width=1)
    for i in range(5):
        px = cx - w * 0.17 + i * w * 0.085
        d.line([px, base_y - h * 0.36, px, base_y - h * 0.05],
               fill=(170, 170, 170), width=2)
    d.rectangle([x, base_y, x + w, y + h], fill=(168, 190, 158))
    chx, chy, chs = x + w * 0.62, y + h * 0.14, min(w, h) * 0.74
    for i in range(5):
        p = chx + chs * (0.10 + i * 0.20)
        d.line([p, chy - 5, p, chy], fill=(116, 116, 116), width=2)
        d.line([p, chy + chs, p, chy + chs + 5], fill=(116, 116, 116), width=2)
        q = chy + chs * (0.10 + i * 0.20)
        d.line([chx - 5, q, chx, q], fill=(116, 116, 116), width=2)
        d.line([chx + chs, q, chx + chs + 5, q], fill=(116, 116, 116), width=2)
    d.rectangle([chx, chy, chx + chs, chy + chs], fill=(20, 140, 68),
                outline=(10, 86, 42), width=2)
    d.rectangle([chx + chs * 0.26, chy + chs * 0.26, chx + chs * 0.74,
                 chy + chs * 0.74], fill=(16, 106, 50),
                outline=(182, 230, 190), width=1)
    d.line([chx + chs * 0.26, chy + chs * 0.5, chx + chs * 0.74,
            chy + chs * 0.5], fill=(182, 230, 190), width=1)


def scene_hormuz(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (204, 232, 240)), (1.0, (228, 242, 244))])
    d.polygon([(x, y + h * 0.18), (x + w * 0.20, y + h * 0.42),
               (x + w * 0.16, y + h), (x, y + h)], fill=(174, 144, 94),
              outline=(126, 100, 60), width=1)
    d.polygon([(x + w, y + h * 0.18), (x + w * 0.80, y + h * 0.42),
               (x + w * 0.84, y + h), (x + w, y + h)], fill=(174, 144, 94),
              outline=(126, 100, 60), width=1)
    d.rectangle([x + w * 0.16, y + h * 0.56, x + w * 0.84, y + h],
                fill=(24, 124, 148))
    wave_rows(d, x + w * 0.20, y + h * 0.82, w * 0.60, 1, h * 0.1,
              (150, 204, 230), amp=1.6)
    hx, hy, hw = x + w * 0.28, y + h * 0.48, w * 0.44
    d.polygon([(hx, hy), (hx + hw * 0.86, hy), (hx + hw, hy + h * 0.12),
               (hx + hw * 0.88, hy + h * 0.24), (hx + hw * 0.10, hy + h * 0.24),
               (hx, hy + h * 0.12)], fill=(28, 28, 34))
    d.rectangle([hx + hw * 0.06, hy - h * 0.12, hx + hw * 0.80, hy],
                fill=(174, 44, 38))
    d.rectangle([hx + hw * 0.66, hy - h * 0.34, hx + hw * 0.86, hy - h * 0.12],
                fill=(250, 250, 250), outline=(106, 106, 106), width=1)
    for fx in (0.36, 0.54, 0.68):
        mx, my = x + w * fx, y + h * 0.86
        d.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=(38, 42, 46))
        for dx, dy in ((-6, 0), (6, 0), (0, -6), (0, 6)):
            d.line([mx, my, mx + dx, my + dy], fill=(38, 42, 46), width=2)


def scene_church(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (240, 222, 200)), (1.0, (248, 234, 210))])
    puff(d, x + w * 0.78, y + h * 0.22, w * 0.045, (120, 114, 108),
         (98, 92, 88))
    bx, by, bw, bh = x + w * 0.14, y + h * 0.30, w * 0.54, h * 0.62
    d.rectangle([bx, by + bh * 0.30, bx + bw, by + bh], fill=(252, 250, 244),
                outline=(146, 136, 116), width=1)
    d.polygon([(bx - 3, by + bh * 0.32), (bx + bw / 2, by),
               (bx + bw + 3, by + bh * 0.32)], fill=(160, 66, 56))
    tx = bx + bw * 0.38
    d.rectangle([tx, by - h * 0.16, tx + bw * 0.24, by + bh * 0.32],
                fill=(252, 250, 244), outline=(146, 136, 116), width=1)
    d.polygon([(tx - 2, by - h * 0.16), (tx + bw * 0.12, by - h * 0.32),
               (tx + bw * 0.24 + 2, by - h * 0.16)], fill=(160, 66, 56))
    cx = tx + bw * 0.12
    d.line([cx, by - h * 0.44, cx, by - h * 0.32], fill=(86, 66, 36), width=2)
    d.line([cx - 4, by - h * 0.40, cx + 4, by - h * 0.40], fill=(86, 66, 36),
           width=2)
    d.rectangle([bx + bw * 0.40, by + bh * 0.58, bx + bw * 0.60, by + bh],
                fill=(86, 66, 46))
    for fx in (0.08, 0.30, 0.52, 0.74, 0.92):
        flame(d, bx + bw * fx, by + bh, h * 0.30, w * 0.026)
    dx, dy = x + w * 0.84, y + h * 0.56
    d.ellipse([dx - 8, dy - 4, dx + 8, dy + 5], fill=WHITE,
              outline=(148, 148, 148), width=1)
    d.polygon([(dx - 2, dy - 2), (dx - 13, dy - 11), (dx + 4, dy - 5)],
              fill=WHITE, outline=(148, 148, 148))
    d.rectangle([x, y + h - 3, x + w, y + h], fill=(150, 134, 110))


def scene_nepal(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (200, 228, 248)), (1.0, (226, 240, 250))])
    peaks = [((0.00, 0.68), (0.22, 0.12), (0.42, 0.68)),
             ((0.32, 0.68), (0.56, 0.06), (0.78, 0.68)),
             ((0.64, 0.68), (0.84, 0.22), (1.00, 0.68))]
    for (a, b, c) in peaks:
        d.polygon([(x + w * a[0], y + h * a[1]), (x + w * b[0], y + h * b[1]),
                   (x + w * c[0], y + h * c[1])], fill=(116, 132, 154))
        tx, ty = x + w * b[0], y + h * b[1]
        d.polygon([(tx - w * 0.045, ty + h * 0.16), (tx, ty),
                   (tx + w * 0.045, ty + h * 0.16)], fill=WHITE)
    d.rectangle([x, y + h * 0.68, x + w, y + h], fill=(146, 180, 146))
    d.polygon([(x + w * 0.44, y + h * 0.68), (x + w * 0.54, y + h * 0.68),
               (x + w * 0.68, y + h), (x + w * 0.38, y + h)],
              fill=(54, 138, 198))
    wave_rows(d, x + w * 0.42, y + h * 0.84, w * 0.20, 1, h * 0.08,
              (172, 214, 242), amp=1.4)


def scene_srilanka(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (190, 210, 228)), (1.0, (208, 222, 234))])
    for i in range(9):
        rx = x + w * (0.06 + i * 0.11)
        d.line([rx, y + h * 0.05, rx - 5, y + h * 0.34], fill=(104, 144, 190),
               width=2)
    wy = y + h * 0.54
    d.rectangle([x, wy, x + w, y + h], fill=(50, 124, 180))
    wave_rows(d, x, wy + 4, w, 2, h * 0.13, (160, 204, 240), amp=1.7)
    for fx, fw in ((0.08, 0.32), (0.50, 0.34)):
        hx = x + w * fx
        hw = w * fw
        hy = wy - h * 0.18
        d.rectangle([hx, hy, hx + hw, wy + h * 0.10], fill=(250, 246, 234),
                    outline=(136, 126, 106), width=1)
        d.polygon([(hx - 3, hy), (hx + hw / 2, hy - h * 0.20), (hx + hw + 3, hy)],
                  fill=(170, 70, 56))
        d.rectangle([hx + hw * 0.38, hy + h * 0.06, hx + hw * 0.62, wy],
                    fill=(86, 66, 46))
        d.rectangle([hx + hw * 0.10, hy + h * 0.06, hx + hw * 0.26,
                     hy + h * 0.18], fill=(252, 216, 112))


def scene_clipper(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (6, 12, 36)), (1.0, (16, 24, 56))])
    for fx, fy in ((0.08, 0.18), (0.20, 0.42), (0.34, 0.12), (0.48, 0.30),
                   (0.64, 0.14), (0.80, 0.40), (0.92, 0.18)):
        cx, cy = x + w * fx, y + h * fy
        d.ellipse([cx - 1.3, cy - 1.3, cx + 1.3, cy + 1.3], fill=WHITE)
    d.pieslice([x - w * 0.25, y + h * 0.58, x + w * 1.25, y + h * 2.08],
               start=180, end=360, fill=(42, 118, 198))
    d.ellipse([x + w * 0.16, y + h * 0.80, x + w * 0.42, y + h * 0.94],
              fill=(66, 162, 106))
    d.ellipse([x + w * 0.56, y + h * 0.84, x + w * 0.76, y + h * 0.96],
              fill=(66, 162, 106))
    d.arc([x + w * 0.05, y + h * 0.00, x + w * 0.95, y + h * 0.74],
          start=200, end=340, fill=(252, 216, 112), width=2)
    cx, cy = x + w * 0.50, y + h * 0.36
    d.rectangle([cx - w * 0.30, cy - h * 0.11, cx - w * 0.10, cy + h * 0.11],
                fill=(56, 110, 188), outline=(180, 210, 250), width=1)
    d.rectangle([cx + w * 0.10, cy - h * 0.11, cx + w * 0.30, cy + h * 0.11],
                fill=(56, 110, 188), outline=(180, 210, 250), width=1)
    for sgn in (-1, 1):
        for i in range(3):
            lx = cx + sgn * w * (0.13 + i * 0.06)
            d.line([lx, cy - h * 0.11, lx, cy + h * 0.11],
                   fill=(142, 184, 230), width=1)
    d.rectangle([cx - w * 0.09, cy - h * 0.17, cx + w * 0.09, cy + h * 0.17],
                fill=(230, 230, 236), outline=(146, 146, 156), width=1)
    d.pieslice([cx - w * 0.07, cy - h * 0.36, cx + w * 0.07, cy - h * 0.15],
               start=180, end=360, fill=(250, 250, 250),
               outline=(146, 146, 156), width=1)


def scene_gaza(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (196, 200, 210)), (1.0, (212, 214, 220))])
    for fx in (0.22, 0.52, 0.80):
        puff(d, x + w * fx, y + h * 0.20, w * 0.045, (108, 116, 126),
             (88, 96, 106))
    for i in range(9):
        rx = x + w * (0.05 + i * 0.11)
        d.line([rx, y + h * 0.34, rx - 4, y + h * 0.54], fill=(86, 126, 180),
               width=2)
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(150, 134, 110))
    d.rectangle([x, y + h * 0.86, x + w, y + h], fill=(76, 140, 184))
    wave_rows(d, x, y + h * 0.91, w, 1, h * 0.06, (162, 204, 238), amp=1.3)
    for fx, fw, fh in ((0.05, 0.27, 0.26), (0.37, 0.31, 0.30),
                       (0.72, 0.25, 0.24)):
        tx = x + w * fx
        twd = w * fw
        ty = y + h * 0.62
        th = h * fh
        d.polygon([(tx, ty), (tx + twd / 2, ty - th), (tx + twd, ty)],
                  fill=(245, 240, 228), outline=(146, 136, 116), width=1)
        d.polygon([(tx + twd * 0.38, ty), (tx + twd / 2, ty - th * 0.55),
                   (tx + twd * 0.62, ty)], fill=(116, 100, 80))


def scene_scales(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (236, 238, 248)), (1.0, (246, 246, 252))])
    bx, by, bw, bh = x + w * 0.06, y + h * 0.34, w * 0.88, h * 0.56
    d.rectangle([bx, by + bh * 0.25, bx + bw, by + bh], fill=(220, 226, 238),
                outline=(126, 136, 156), width=1)
    d.polygon([(bx - 3, by + bh * 0.27), (bx + bw / 2, by),
               (bx + bw + 3, by + bh * 0.27)], fill=(106, 128, 164))
    for i in range(6):
        px = bx + bw * (0.08 + i * 0.168)
        d.rectangle([px - 2, by + bh * 0.34, px + 2, by + bh * 0.94],
                    fill=WHITE, outline=(146, 156, 176), width=1)
    cx = x + w * 0.50
    top = y + h * 0.12
    d.line([cx, top, cx, y + h * 0.80], fill=(86, 66, 26), width=3)
    d.line([cx - w * 0.31, top + h * 0.09, cx + w * 0.31, top + h * 0.09],
           fill=(86, 66, 26), width=3)
    d.ellipse([cx - 4, top - 4, cx + 4, top + 4], fill=(190, 150, 48))
    for sgn in (-1, 1):
        px = cx + sgn * w * 0.31
        py = top + h * 0.09
        d.line([px, py, px - w * 0.09, py + h * 0.24], fill=(86, 66, 26),
               width=2)
        d.line([px, py, px + w * 0.09, py + h * 0.24], fill=(86, 66, 26),
               width=2)
        d.pieslice([px - w * 0.11, py + h * 0.16, px + w * 0.11, py + h * 0.32],
                   start=0, end=180, fill=(190, 150, 48))
    d.rectangle([cx - w * 0.10, y + h * 0.80, cx + w * 0.10, y + h * 0.87],
                fill=(86, 66, 26))


def scene_bus_stop(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (204, 222, 238)), (1.0, (228, 236, 242))])
    puff(d, x + w * 0.74, y + h * 0.20, w * 0.04, (122, 126, 132),
         (100, 104, 110))
    drone(d, x + w * 0.84, y + h * 0.14, w * 0.014)
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(122, 116, 106))
    sx, sy, sw = x + w * 0.05, y + h * 0.32, w * 0.35
    d.rectangle([sx, sy, sx + sw, sy + h * 0.08], fill=(68, 96, 126))
    d.line([sx + 3, sy + h * 0.08, sx + 3, y + h * 0.78], fill=(68, 96, 126),
           width=2)
    d.line([sx + sw - 3, sy + h * 0.08, sx + sw - 3, y + h * 0.78],
           fill=(68, 96, 126), width=2)
    d.rectangle([sx + 4, sy + h * 0.36, sx + sw - 4, sy + h * 0.40],
                fill=(122, 98, 68))
    d.rectangle([sx + sw * 0.30, sy + h * 0.11, sx + sw * 0.70, sy + h * 0.28],
                fill=(242, 246, 250), outline=(118, 118, 118), width=1)
    bx, by, bw, bh = x + w * 0.47, y + h * 0.36, w * 0.46, h * 0.36
    d.rectangle([bx, by, bx + bw, by + bh], fill=(228, 170, 42),
                outline=(148, 108, 22), width=1)
    d.rectangle([bx + bw * 0.78, by + bh * 0.12, bx + bw * 0.97, by + bh * 0.52],
                fill=(172, 210, 230))
    for i in range(3):
        wx = bx + bw * (0.06 + i * 0.22)
        d.rectangle([wx, by + bh * 0.16, wx + bw * 0.17, by + bh * 0.50],
                    fill=(172, 210, 230))
    for fx in (0.18, 0.78):
        cx = bx + bw * fx
        d.ellipse([cx - 6, by + bh - 3, cx + 6, by + bh + 9], fill=(34, 34, 34))
    burst(d, x + w * 0.43, y + h * 0.56, 11, fill=(242, 142, 38),
          core=(254, 222, 122))


def scene_files(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (214, 232, 248)), (1.0, (236, 244, 250))])
    cx = x + w * 0.73
    base_y = y + h * 0.86
    d.rectangle([cx - w * 0.22, base_y - h * 0.26, cx + w * 0.22, base_y],
                fill=(244, 242, 234), outline=(134, 134, 134), width=1)
    for i in range(5):
        px = cx - w * 0.17 + i * w * 0.085
        d.line([px, base_y - h * 0.21, px, base_y - h * 0.03],
               fill=(168, 168, 168), width=2)
    d.pieslice([cx - w * 0.13, base_y - h * 0.54, cx + w * 0.13,
                base_y - h * 0.26], start=180, end=360, fill=(152, 162, 174),
               outline=(114, 124, 136), width=1)
    d.rectangle([cx - 2, base_y - h * 0.62, cx + 2, base_y - h * 0.52],
                fill=(114, 124, 136))
    d.rectangle([x, base_y, x + w, y + h], fill=(152, 178, 146))
    fx, fy, fw, fh = x + w * 0.07, y + h * 0.28, w * 0.37, h * 0.58
    for i in range(3):
        ox, oy = i * 4, -i * 5
        d.rectangle([fx + ox, fy + oy, fx + fw + ox, fy + fh + oy],
                    fill=(252, 250, 242), outline=(138, 132, 116), width=1)
    top_x, top_y = fx + 8, fy - 10
    d.rectangle([top_x, top_y, top_x + fw * 0.54, top_y + fh * 0.18],
                fill=RED)
    d.text((top_x + 3, top_y + 2), "FILES", font=F(SANS_B, 8), fill=WHITE)
    for i in range(4):
        ly = top_y + fh * (0.32 + i * 0.16)
        d.line([top_x + 5, ly, top_x + fw - 5, ly], fill=(152, 152, 152),
               width=2)
    d.rectangle([top_x + fw * 0.18, top_y + fh * 0.36, top_x + fw * 0.54,
                 top_y + fh * 0.48], fill=(38, 38, 38))


def scene_yen(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (242, 246, 252)), (1.0, (250, 250, 254))])
    base = y + h * 0.88
    d.line([x + w * 0.09, y + h * 0.12, x + w * 0.09, base], fill=(86, 86, 86),
           width=2)
    d.line([x + w * 0.09, base, x + w * 0.93, base], fill=(86, 86, 86), width=2)
    dashed(d, x + w * 0.09, y + h * 0.52, x + w * 0.93, y + h * 0.52,
           (200, 36, 44), width=2, dash=6, gap=3)
    d.text((x + w * 0.10, y + h * 0.52 - 14), "160", font=F(SANS_B, 11),
           fill=(200, 36, 44))
    pts = [(x + w * 0.14, y + h * 0.20), (x + w * 0.30, y + h * 0.29),
           (x + w * 0.44, y + h * 0.25), (x + w * 0.58, y + h * 0.40),
           (x + w * 0.72, y + h * 0.50), (x + w * 0.88, y + h * 0.68)]
    d.line(pts, fill=(24, 94, 190), width=3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(24, 94, 190),
                  outline=WHITE, width=1)
    cx, cy, s = x + w * 0.82, y + h * 0.24, min(w, h) * 0.34
    d.line([cx - s * 0.5, cy - s * 0.5, cx, cy], fill=(200, 36, 44), width=3)
    d.line([cx + s * 0.5, cy - s * 0.5, cx, cy], fill=(200, 36, 44), width=3)
    d.line([cx, cy, cx, cy + s * 0.62], fill=(200, 36, 44), width=3)
    d.line([cx - s * 0.42, cy + s * 0.12, cx + s * 0.42, cy + s * 0.12],
           fill=(200, 36, 44), width=3)
    d.line([cx - s * 0.42, cy + s * 0.31, cx + s * 0.42, cy + s * 0.31],
           fill=(200, 36, 44), width=3)


def scene_california(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (174, 198, 220)), (1.0, (198, 216, 230))])
    for fx in (0.24, 0.54, 0.82):
        puff(d, x + w * fx, y + h * 0.18, w * 0.05, (102, 112, 124),
             (82, 92, 104))
    for i in range(10):
        rx = x + w * (0.04 + i * 0.105)
        d.line([rx, y + h * 0.30, rx - 6, y + h * 0.58], fill=(94, 140, 190),
               width=2)
    wy = y + h * 0.66
    d.rectangle([x, wy, x + w, y + h], fill=(48, 120, 174))
    wave_rows(d, x, wy + 4, w, 2, h * 0.10, (158, 202, 238), amp=1.6)
    hx, hw, hy = x + w * 0.27, w * 0.45, wy - h * 0.26
    d.rectangle([hx, hy, hx + hw, wy + h * 0.06], fill=(250, 246, 234),
                outline=(134, 124, 104), width=1)
    d.polygon([(hx - 4, hy), (hx + hw / 2, hy - h * 0.22), (hx + hw + 4, hy)],
              fill=(142, 78, 58))
    d.rectangle([hx + hw * 0.40, hy + h * 0.08, hx + hw * 0.60, wy],
                fill=(84, 64, 44))
    d.rectangle([hx + hw * 0.10, hy + h * 0.08, hx + hw * 0.26, hy + h * 0.21],
                fill=(252, 216, 112))
    d.rectangle([hx + hw * 0.72, hy + h * 0.08, hx + hw * 0.88, hy + h * 0.21],
                fill=(252, 216, 112))
    px = x + w * 0.87
    d.line([px, wy + h * 0.06, px - w * 0.05, y + h * 0.32], fill=(108, 84, 54),
           width=3)
    tx, ty = px - w * 0.05, y + h * 0.32
    for dx, dy in ((-15, -6), (-8, -12), (2, -13), (10, -8), (13, 0), (-13, 2)):
        d.line([tx, ty, tx + dx, ty + dy], fill=(50, 142, 76), width=2)


def scene_sydney(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (252, 212, 148)), (1.0, (254, 232, 180))])
    sx, sy = x + w * 0.18, y + h * 0.26
    d.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], fill=(246, 150, 28))
    for k in range(8):
        ang = k * math.pi / 4
        d.line([sx + 14 * math.cos(ang), sy + 14 * math.sin(ang),
                sx + 19 * math.cos(ang), sy + 19 * math.sin(ang)],
               fill=(246, 150, 28), width=2)
    wy = y + h * 0.72
    d.rectangle([x, wy, x + w, y + h], fill=(62, 144, 190))
    wave_rows(d, x, wy + 4, w, 2, h * 0.09, (172, 214, 242), amp=1.5)
    bx = x + w * 0.30
    for i, sh in enumerate((0.34, 0.46, 0.30)):
        px = bx + i * w * 0.13
        d.polygon([(px, wy), (px + w * 0.055, wy - h * sh), (px + w * 0.11, wy)],
                  fill=(252, 250, 244), outline=(148, 144, 132), width=1)
        d.line([px + w * 0.055, wy - h * sh, px + w * 0.055, wy],
                fill=(200, 194, 178), width=1)
    d.rectangle([bx - 4, wy - 3, bx + w * 0.42, wy + 3], fill=(118, 108, 94))
    tx = x + w * 0.87
    d.rounded_rectangle([tx - 6, y + h * 0.14, tx + 6, y + h * 0.62], radius=4,
                        fill=WHITE, outline=(86, 86, 86), width=2)
    d.rectangle([tx - 2.5, y + h * 0.22, tx + 2.5, y + h * 0.62],
                fill=(208, 40, 36))
    d.ellipse([tx - 9, y + h * 0.56, tx + 9, y + h * 0.78], fill=(208, 40, 36),
              outline=(86, 86, 86), width=2)


def scene_football(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (122, 190, 122)), (1.0, (92, 166, 92))])
    for i in range(5):
        if i % 2 == 0:
            d.rectangle([x + w * i / 5, y, x + w * (i + 1) / 5, y + h],
                        fill=(110, 180, 110))
    gx, gy, gw, gh = x + w * 0.42, y + h * 0.12, w * 0.52, h * 0.68
    d.rectangle([gx, gy, gx + gw, gy + gh], outline=WHITE, width=3)
    for i in range(1, 6):
        lx = gx + gw * i / 6
        d.line([lx, gy, lx, gy + gh], fill=(228, 242, 228), width=1)
    for i in range(1, 4):
        ly = gy + gh * i / 4
        d.line([gx, ly, gx + gw, ly], fill=(228, 242, 228), width=1)
    bx, by, br = gx + gw * 0.80, gy + gh * 0.24, min(w, h) * 0.24
    dashed(d, x + w * 0.12, y + h * 0.76, bx - br, by + br * 0.4,
           (252, 242, 182), width=2, dash=4, gap=3)
    d.ellipse([bx - br, by - br, bx + br, by + br], fill=WHITE,
              outline=(38, 38, 38), width=1)
    d.polygon([(bx, by - br * 0.4), (bx + br * 0.38, by - br * 0.12),
               (bx + br * 0.24, by + br * 0.32), (bx - br * 0.24, by + br * 0.32),
               (bx - br * 0.38, by - br * 0.12)], fill=(28, 28, 28))
    d.polygon([(x + w * 0.03, y + h * 0.80), (x + w * 0.16, y + h * 0.72),
               (x + w * 0.17, y + h * 0.84), (x + w * 0.04, y + h * 0.88)],
              fill=(28, 28, 32))


def scene_chess(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (240, 228, 202)), (1.0, (248, 238, 216))])
    bx, by, bs = x + w * 0.08, y + h * 0.05, min(w * 0.64, h * 0.92)
    cell = bs / 4
    for r in range(4):
        for c in range(4):
            fill = (242, 232, 208) if (r + c) % 2 == 0 else (142, 104, 66)
            d.rectangle([bx + c * cell, by + r * cell, bx + (c + 1) * cell,
                         by + (r + 1) * cell], fill=fill)
    d.rectangle([bx, by, bx + bs, by + bs], outline=(88, 64, 36), width=2)
    kx, ky = bx + cell * 1.5, by + cell * 1.5
    d.rectangle([kx - cell * 0.22, ky - cell * 0.05, kx + cell * 0.22,
                 ky + cell * 0.38], fill=(252, 250, 244),
                outline=(88, 64, 36), width=1)
    d.line([kx, ky - cell * 0.36, kx, ky - cell * 0.05], fill=(88, 64, 36),
           width=2)
    d.line([kx - cell * 0.15, ky - cell * 0.25, kx + cell * 0.15,
            ky - cell * 0.25], fill=(88, 64, 36), width=2)
    qx, qy = bx + cell * 2.5, by + cell * 2.5
    d.ellipse([qx - cell * 0.18, qy - cell * 0.30, qx + cell * 0.18,
               qy - cell * 0.02], fill=(252, 250, 244), outline=(88, 64, 36),
              width=1)
    d.rectangle([qx - cell * 0.20, qy - cell * 0.02, qx + cell * 0.20,
                 qy + cell * 0.36], fill=(252, 250, 244),
                outline=(88, 64, 36), width=1)
    nx, ny = x + w * 0.85, y + h * 0.52
    d.polygon([(nx - 10, ny + 16), (nx - 10, ny - 2), (nx - 2, ny - 14),
               (nx + 8, ny - 10), (nx + 10, ny - 2), (nx + 4, ny + 2),
               (nx + 8, ny + 16)], fill=(34, 30, 28))
    d.ellipse([nx - 1, ny - 9, nx + 3, ny - 5], fill=WHITE)
    d.rectangle([nx - 12, ny + 16, nx + 12, ny + 20], fill=(34, 30, 28))


def scene_congo(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (204, 230, 208)), (1.0, (228, 242, 218))])
    d.polygon([(x, y + h * 0.62), (x + w * 0.30, y + h * 0.20),
               (x + w * 0.58, y + h * 0.62)], fill=(82, 140, 94))
    d.polygon([(x + w * 0.44, y + h * 0.62), (x + w * 0.74, y + h * 0.26),
               (x + w, y + h * 0.62)], fill=(64, 122, 80))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(152, 130, 94))
    d.polygon([(x + w * 0.30, y + h), (x + w * 0.52, y + h * 0.62),
               (x + w * 0.66, y + h * 0.62), (x + w * 0.58, y + h)],
              fill=(188, 162, 118))
    for fx, s in ((0.10, 1.0), (0.22, 0.8), (0.84, 0.9), (0.93, 0.7)):
        tree(d, x + w * fx, y + h * 0.66, h * 0.42 * s)
    for fx, fy, s in ((0.44, 0.78, 0.30), (0.53, 0.84, 0.34), (0.48, 0.94, 0.38)):
        cx, cy = x + w * fx, y + h * fy
        figure(d, cx, cy, h * s, fill=(34, 28, 24))
        d.rectangle([cx - 5, cy - h * s - 4, cx + 5, cy - h * s + 1],
                    fill=(198, 122, 42))


def scene_parliament(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (254, 232, 194)), (1.0, (254, 242, 216))])
    sx, sy = x + w * 0.87, y + h * 0.20
    d.ellipse([sx - 9, sy - 9, sx + 9, sy + 9], fill=(246, 168, 36))
    cx = x + w * 0.45
    base_y = y + h * 0.86
    d.rectangle([cx - w * 0.37, base_y - h * 0.32, cx + w * 0.37, base_y],
                fill=(240, 224, 194), outline=(148, 128, 94), width=1)
    for i in range(10):
        px = cx - w * 0.33 + i * w * 0.073
        d.line([px, base_y - h * 0.27, px, base_y - h * 0.04],
               fill=(198, 174, 132), width=2)
    d.pieslice([cx - w * 0.17, base_y - h * 0.58, cx + w * 0.17,
                base_y - h * 0.30], start=180, end=360, fill=(198, 122, 70),
               outline=(154, 90, 48), width=1)
    d.rectangle([cx - 2, base_y - h * 0.66, cx + 2, base_y - h * 0.56],
                fill=(154, 90, 48))
    d.rectangle([cx - w * 0.17, base_y - h * 0.34, cx + w * 0.17,
                 base_y - h * 0.30], fill=(242, 142, 48))
    d.rectangle([x, base_y, x + w, y + h], fill=(152, 178, 132))


def scene_orbital(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (6, 12, 36)), (1.0, (18, 26, 58))])
    for fx, fy in ((0.08, 0.16), (0.22, 0.38), (0.36, 0.10), (0.88, 0.14),
                   (0.94, 0.42), (0.66, 0.08)):
        cx, cy = x + w * fx, y + h * fy
        d.ellipse([cx - 1.3, cy - 1.3, cx + 1.3, cy + 1.3], fill=WHITE)
    d.pieslice([x - w * 0.30, y + h * 0.64, x + w * 1.30, y + h * 2.16],
               start=180, end=360, fill=(42, 118, 198))
    d.ellipse([x + w * 0.22, y + h * 0.84, x + w * 0.48, y + h * 0.98],
              fill=(66, 162, 106))
    cx, cy = x + w * 0.52, y + h * 0.26
    d.polygon([(cx - 4, cy + h * 0.16), (cx + 4, cy + h * 0.16),
               (cx + w * 0.10, y + h * 0.84), (cx - w * 0.10, y + h * 0.84)],
              fill=(252, 120, 90))
    d.polygon([(cx - 2, cy + h * 0.16), (cx + 2, cy + h * 0.16),
               (cx + w * 0.05, y + h * 0.84), (cx - w * 0.05, y + h * 0.84)],
              fill=(254, 200, 150))
    burst(d, cx, y + h * 0.84, 9, fill=(255, 150, 90), core=(255, 230, 170))
    d.rectangle([cx - w * 0.32, cy - h * 0.12, cx - w * 0.10, cy + h * 0.12],
                fill=(56, 110, 188), outline=(180, 210, 250), width=1)
    d.rectangle([cx + w * 0.10, cy - h * 0.12, cx + w * 0.32, cy + h * 0.12],
                fill=(56, 110, 188), outline=(180, 210, 250), width=1)
    d.rectangle([cx - w * 0.09, cy - h * 0.17, cx + w * 0.09, cy + h * 0.17],
                fill=(202, 206, 214), outline=(138, 144, 154), width=1)


# ----------------------------------------------------------- feature scenes
# Feature pictures are upright (about 112x92): room for layered detail.
def scene_chernihiv(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (10, 16, 44)), (1.0, (26, 34, 68))])
    mx, my = x + w * 0.82, y + h * 0.16
    d.ellipse([mx - 9, my - 9, mx + 9, my + 9], fill=(244, 240, 220))
    d.ellipse([mx - 4, my - 10, mx + 11, my + 6], fill=(18, 26, 56))
    for fx, fy in ((0.12, 0.14), (0.30, 0.26), (0.52, 0.10), (0.64, 0.30)):
        cx, cy = x + w * fx, y + h * fy
        d.ellipse([cx - 1.2, cy - 1.2, cx + 1.2, cy + 1.2], fill=WHITE)
    # dark apartment blocks, almost no lit windows
    for fx, fw, fh, seed in ((0.04, 0.34, 0.52, 0), (0.62, 0.34, 0.44, 2)):
        bx = x + w * fx
        by = y + h - h * fh
        d.rectangle([bx, by, bx + w * fw, y + h], fill=(30, 34, 48),
                    outline=(52, 58, 76), width=1)
        for r in range(4):
            for c in range(3):
                wx = bx + w * fw * (0.12 + c * 0.30)
                wy = by + h * fh * (0.10 + r * 0.22)
                lit = (r * 3 + c + seed) == 5
                d.rectangle([wx, wy, wx + w * fw * 0.18, wy + h * fh * 0.13],
                            fill=(250, 212, 100) if lit else (20, 24, 36))
    # pylon with sagging wires and a sparking transformer
    px = x + w * 0.50
    top = y + h * 0.10
    bot = y + h * 0.98
    d.line([px - w * 0.10, bot, px, top], fill=(150, 156, 168), width=2)
    d.line([px + w * 0.10, bot, px, top], fill=(150, 156, 168), width=2)
    d.line([px - w * 0.16, top + h * 0.08, px + w * 0.16, top + h * 0.08],
           fill=(150, 156, 168), width=2)
    d.line([px - w * 0.07, top + h * 0.34, px + w * 0.07, top + h * 0.34],
           fill=(150, 156, 168), width=1)
    d.line([px - w * 0.08, top + h * 0.58, px + w * 0.08, top + h * 0.58],
           fill=(150, 156, 168), width=1)
    d.line([px - w * 0.10, bot, px + w * 0.07, top + h * 0.34],
           fill=(150, 156, 168), width=1)
    d.line([px + w * 0.10, bot, px - w * 0.07, top + h * 0.34],
           fill=(150, 156, 168), width=1)
    for sgn in (-1, 1):
        pts = []
        for k in range(9):
            t = k / 8
            pts.append((px + sgn * (w * 0.16 + w * 0.30 * t),
                        top + h * 0.08 + h * 0.10 * math.sin(t * math.pi)))
        d.line(pts, fill=(170, 176, 188), width=1)
    burst(d, px, top + h * 0.10, 11, fill=(140, 210, 255),
          core=(240, 250, 255))
    flame(d, px, top + h * 0.22, h * 0.14, w * 0.05)


def scene_wallst(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (16, 20, 34)), (1.0, (26, 32, 50))])
    for i in range(4):
        gy = y + h * (0.18 + i * 0.20)
        d.line([x + w * 0.08, gy, x + w * 0.94, gy], fill=(52, 60, 82), width=1)
    candles = [(0.16, 0.30, 0.52, True), (0.32, 0.38, 0.60, False),
               (0.48, 0.46, 0.68, False), (0.64, 0.54, 0.76, False),
               (0.80, 0.62, 0.84, False)]
    for fx, t0, t1, up in candles:
        cx = x + w * fx
        col = (52, 200, 120) if up else (232, 64, 64)
        d.line([cx, y + h * (t0 - 0.08), cx, y + h * (t1 + 0.06)],
               fill=col, width=2)
        d.rectangle([cx - w * 0.05, y + h * t0, cx + w * 0.05, y + h * t1],
                    fill=col)
    d.line([(x + w * 0.12, y + h * 0.34), (x + w * 0.36, y + h * 0.46),
            (x + w * 0.58, y + h * 0.56), (x + w * 0.84, y + h * 0.78)],
           fill=(252, 214, 100), width=3)
    d.polygon([(x + w * 0.84, y + h * 0.78), (x + w * 0.74, y + h * 0.76),
               (x + w * 0.82, y + h * 0.66)], fill=(252, 214, 100))
    # small AI chip, cracked corner
    chx, chy, chs = x + w * 0.08, y + h * 0.06, w * 0.26
    d.rectangle([chx, chy, chx + chs, chy + chs], fill=(20, 140, 68),
                outline=(120, 220, 160), width=1)
    d.rectangle([chx + chs * 0.28, chy + chs * 0.28, chx + chs * 0.72,
                 chy + chs * 0.72], fill=(16, 106, 50))
    d.line([chx + chs * 0.72, chy + chs * 0.72, chx + chs, chy + chs],
           fill=(240, 240, 240), width=1)
    d.text((x + w * 0.08, y + h * 0.86), "DOW FUTURES", font=F(SANS_B, 8),
           fill=(180, 190, 210))


def scene_sudan(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (252, 214, 150)), (0.55, (252, 230, 178)),
                          (1.0, (244, 220, 178))])
    sx, sy = x + w * 0.78, y + h * 0.20
    d.ellipse([sx - 13, sy - 13, sx + 13, sy + 13], fill=(246, 150, 28))
    for k in range(8):
        ang = k * math.pi / 4
        d.line([sx + 15 * math.cos(ang), sy + 15 * math.sin(ang),
                sx + 20 * math.cos(ang), sy + 20 * math.sin(ang)],
               fill=(246, 150, 28), width=2)
    gy = y + h * 0.58
    d.rectangle([x, gy, x + w, y + h], fill=(214, 178, 118))
    cracks = [((0.06, 0.66), (0.24, 0.74), (0.20, 0.86)),
              ((0.36, 0.64), (0.52, 0.76), (0.48, 0.92)),
              ((0.62, 0.68), (0.78, 0.78), (0.86, 0.90)),
              ((0.24, 0.74), (0.40, 0.80)), ((0.52, 0.76), (0.70, 0.84))]
    for seg in cracks:
        d.line([(x + w * a, y + h * b) for a, b in seg], fill=(140, 104, 60),
               width=2)
    # dry wheat stalks, drooping heads
    for fx, tall in ((0.18, 0.40), (0.34, 0.48), (0.50, 0.42), (0.66, 0.46)):
        bx = x + w * fx
        top = gy - h * tall
        d.line([bx, gy + h * 0.06, bx + w * 0.03, top], fill=(186, 148, 62),
               width=2)
        hx, hy = bx + w * 0.03, top
        for k in range(4):
            yy = hy + k * h * 0.045
            d.line([hx, yy, hx - w * 0.05, yy - h * 0.03], fill=(212, 172, 76),
                   width=2)
            d.line([hx, yy, hx + w * 0.05, yy - h * 0.03], fill=(212, 172, 76),
                   width=2)
    # empty bowl in the foreground
    bx, by = x + w * 0.50, y + h * 0.86
    d.pieslice([bx - w * 0.20, by - h * 0.10, bx + w * 0.20, by + h * 0.14],
               start=0, end=180, fill=(150, 92, 52), outline=(110, 64, 34),
               width=1)
    d.line([bx - w * 0.20, by + h * 0.02, bx + w * 0.20, by + h * 0.02],
           fill=(110, 64, 34), width=2)


def scene_poland(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, (170, 204, 238)), (1.0, (214, 232, 248))])
    puff(d, x + w * 0.24, y + h * 0.16, w * 0.07, WHITE, (214, 226, 240))
    puff(d, x + w * 0.78, y + h * 0.12, w * 0.055, WHITE, (214, 226, 240))
    # jet silhouette climbing right
    jx, jy = x + w * 0.52, y + h * 0.34
    d.polygon([(jx - w * 0.34, jy + h * 0.10), (jx - w * 0.10, jy + h * 0.02),
               (jx + w * 0.30, jy - h * 0.10), (jx + w * 0.38, jy - h * 0.04),
               (jx + w * 0.06, jy + h * 0.08), (jx - w * 0.06, jy + h * 0.16),
               (jx - w * 0.22, jy + h * 0.16)], fill=(52, 62, 80))
    d.polygon([(jx - w * 0.04, jy + h * 0.06), (jx + w * 0.06, jy - h * 0.06),
               (jx + w * 0.16, jy + h * 0.04)], fill=(40, 50, 66))
    d.polygon([(jx - w * 0.30, jy + h * 0.08), (jx - w * 0.36, jy - h * 0.04),
               (jx - w * 0.22, jy + h * 0.04)], fill=(40, 50, 66))
    dashed(d, x + w * 0.06, y + h * 0.52, jx - w * 0.32, jy + h * 0.12,
           (240, 240, 240), width=2, dash=4, gap=3)
    # shield emblem lower left
    sx, sy, sw, sh = x + w * 0.10, y + h * 0.52, w * 0.34, h * 0.40
    d.polygon([(sx, sy), (sx + sw, sy), (sx + sw, sy + sh * 0.55),
               (sx + sw / 2, sy + sh), (sx, sy + sh * 0.55)],
              fill=(24, 64, 140), outline=WHITE, width=2)
    star5(d, sx + sw / 2, sy + sh * 0.38, 9, (252, 216, 72))
    d.arc([sx + sw * 0.18, sy + sh * 0.10, sx + sw * 0.82, sy + sh * 0.66],
          start=0, end=360, fill=(180, 210, 250), width=1)
    # border posts and ground
    d.rectangle([x, y + h * 0.92, x + w, y + h], fill=(120, 150, 110))
    for fx in (0.58, 0.72, 0.86):
        px = x + w * fx
        d.rectangle([px, y + h * 0.78, px + 5, y + h * 0.92],
                    fill=(240, 240, 240), outline=(120, 120, 120), width=1)
        d.rectangle([px, y + h * 0.78, px + 5, y + h * 0.85], fill=(206, 30, 40))


GRID_SCENES = {
    4: scene_boat, 5: scene_riyadh, 6: scene_nvidia, 7: scene_hormuz,
    8: scene_church, 9: scene_nepal, 10: scene_srilanka, 11: scene_clipper,
    12: scene_gaza, 13: scene_scales, 14: scene_bus_stop, 15: scene_files,
    16: scene_yen, 17: scene_california, 18: scene_sydney,
    19: scene_football, 20: scene_chess, 21: scene_congo,
    22: scene_parliament, 23: scene_orbital,
}
FEATURE_SCENES = {
    24: scene_chernihiv, 25: scene_wallst, 26: scene_sudan, 27: scene_poland,
}
SIDE_SCENES = [scene_kim_train, scene_climate]

MX = 12
CONTENT_W = W - 2 * MX


# ------------------------------------------------------------------- layout
def masthead(d):
    vgrad(d, 0, 0, W, 96, [(0.0, NAVY), (0.7, NAVY2), (1.0, NAVY3)])
    d.rectangle([0, 93, W, 96], fill=GOLD)
    d.rectangle([0, 96, W, 98], fill=RED)
    d.text((MX, 7), "THE WORLD IN ONE DAY", font=F(SANS_B, 13), fill=GOLD_L)
    d.text((MX, 24), "Thursday 3 December 2026", font=F(SERIF_B, 43),
           fill=WHITE)
    ticker = ("Kyiv counts 25 dead · Kim leaves China · 224 feared dead off "
              "Mauritania · November past 2°C · Clipper passes Earth tonight")
    tf = F(COND_M, 12)
    need(tw(d, ticker, tf) <= CONTENT_W, "ticker too wide")
    d.text((MX, 74), ticker, font=tf, fill=(238, 232, 214))
    r1 = "45 STORIES · 27 ILLUSTRATED"
    r2 = "EVERY STORY SOURCED · TIMES UTC"
    d.text((W - MX - tw(d, r1, F(SANS_B, 12)), 9), r1, font=F(SANS_B, 12),
           fill=WHITE)
    d.text((W - MX - tw(d, r2, F(SANS_B, 10)), 27), r2, font=F(SANS_B, 10),
           fill=GOLD_L)
    d.rectangle([W - MX - 118, 46, W - MX, 62], fill=RED)
    draw_centered(d, W - MX - 59, 49, "3 DECEMBER", F(SANS_B, 11), WHITE)


def hero_card(img, d, x, y, w, h):
    card_box(d, x, y, w, h, radius=7)
    ix, iy, iw, ih = x + 6, y + 6, w - 12, 124
    paste_scene(img, scene_kyiv, ix, iy, iw, ih)
    num_disc(d, ix + 7, iy + 7, HERO["n"], dia=27)
    stat_badge(d, ix + iw - 7, iy + ih - 7, HERO["badge"], size=12)
    tx = x + 12
    inner = w - 24
    cy = iy + ih + 6
    d.text((tx, cy), HERO["tag"], font=F(COND_B, 11), fill=RED)
    cy += 13
    hf = F(SERIF_B, 33)
    for ln in HERO["head"].split("\n"):
        need(tw(d, ln, hf) <= inner, f"hero headline too wide: {ln!r}")
        d.text((tx, cy), ln, font=hf, fill=INK)
        cy += 35
    cy += 1
    cy = draw_wrapped(d, tx, cy, HERO["summ"], F(SANS_R, 11), inner, 12.5,
                      BODY, 2, "hero summary")
    cy += 2
    why_y = cy
    why_label = "WHY IT MATTERS: "
    d.text((tx, why_y), why_label, font=F(COND_B, 11), fill=RED_D)
    lx = tx + tw(d, why_label, F(COND_B, 11))
    need(tw(d, HERO["why"], F(COND_M, 11)) <= x + w - 12 - lx,
         "hero why line too wide")
    d.text((lx, why_y), HERO["why"], font=F(COND_M, 11), fill=BODY)
    need(why_y + 12 <= y + h - 20, "hero text overflows its card")
    source_row(d, tx, y + h - 20, inner, HERO["src"], HERO["pill"],
               src_size=9, pill_size=9)


def side_card(img, d, x, y, w, h, story, scene_fn):
    card_box(d, x, y, w, h, radius=6)
    ix, iy, iw, ih = x + 5, y + 5, w - 10, 50
    paste_scene(img, scene_fn, ix, iy, iw, ih)
    d.rectangle([ix, iy, ix + iw, iy + ih], outline=(70, 74, 84), width=1)
    num_disc(d, ix + 5, iy + 5, story["n"], dia=22)
    stat_badge(d, ix + iw - 5, iy + ih - 5, story["badge"], size=9)
    tx = x + 9
    inner = w - 18
    cy = iy + ih + 4
    d.text((tx, cy), story["tag"], font=F(COND_B, 10), fill=RED)
    cy += 12
    cy = draw_wrapped(d, tx, cy, story["head"], F(COND_B, 15.5), inner, 16.5,
                      INK, 2, f"side {story['n']} headline")
    cy = draw_wrapped(d, tx, cy + 1, story["summ"], F(COND_R, 10), inner,
                      11.5, BODY, 2, f"side {story['n']} summary")
    need(cy <= y + h - 20, f"side {story['n']} text overflows its card")
    source_row(d, tx, y + h - 19, inner, story["src"], story["pill"],
               src_size=8, pill_size=8)


def numbers_band(d, x, y, w, h):
    vgrad(d, x, y, w, h, [(0.0, NAVY2), (1.0, NAVY)])
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=1)
    cell = w / len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        cx = x + i * cell
        if i:
            d.line([cx, y + 4, cx, y + h - 4], fill=(96, 116, 156), width=1)
        nf = F(SANS_B, 14)
        lf = F(COND_M, 9.5)
        total = tw(d, num, nf) + 6 + tw(d, label, lf)
        need(total <= cell - 10, f"number cell too wide: {num} {label}")
        sx = cx + (cell - total) / 2
        d.text((sx, y + 5), num, font=nf, fill=GOLD_L)
        d.text((sx + tw(d, num, nf) + 6, y + 8), label, font=lf, fill=WHITE)


def grid_card(img, d, x, y, w, h, story):
    card_box(d, x, y, w, h, radius=5)
    ix, iy, iw, ih = x + 4, y + 3, w - 8, 29
    paste_scene(img, GRID_SCENES[story["n"]], ix, iy, iw, ih)
    d.rectangle([ix, iy, ix + iw, iy + ih], outline=(70, 74, 84), width=1)
    num_disc(d, ix + 4, iy + 3, story["n"], dia=19)
    stat_badge(d, ix + iw - 4, iy + ih - 3, story["badge"], size=8)
    tx = x + 7
    inner = w - 14
    cy = iy + ih + 1
    d.text((tx, cy), story["tag"], font=F(COND_B, 8), fill=RED)
    cy += 8
    cy = draw_wrapped(d, tx, cy, story["head"], F(COND_B, 11.5), inner, 11.5,
                      INK, 2, f"grid {story['n']} headline")
    cy = draw_wrapped(d, tx, cy, story["summ"], F(COND_R, 8.5), inner, 9,
                      BODY, 1, f"grid {story['n']} summary")
    need(cy <= y + h - 16, f"grid {story['n']} text overflows its card")
    source_row(d, tx, y + h - 16, inner, story["src"], story["pill"],
               src_size=7.5, pill_size=7)


def feature_card(img, d, x, y, w, h, story):
    card_box(d, x, y, w, h, radius=6)
    ix, iy, iw, ih = x + 4, y + 4, 112, h - 8
    paste_scene(img, FEATURE_SCENES[story["n"]], ix, iy, iw, ih)
    d.rectangle([ix, iy, ix + iw, iy + ih], outline=(70, 74, 84), width=1)
    num_disc(d, ix + 4, iy + 4, story["n"], dia=20)
    stat_badge(d, ix + iw - 4, iy + ih - 4, story["badge"], size=8)
    tx = ix + iw + 7
    inner = x + w - 7 - tx
    cy = y + 4
    d.text((tx, cy), story["tag"], font=F(COND_B, 8), fill=RED)
    cy += 9
    cy = draw_wrapped(d, tx, cy, story["head"], F(COND_B, 12), inner, 12,
                      INK, 3, f"feature {story['n']} headline")
    cy = draw_wrapped(d, tx, cy + 1, story["summ"], F(COND_R, 9), inner, 10.5,
                      BODY, 2, f"feature {story['n']} summary")
    need(cy <= y + h - 17, f"feature {story['n']} text overflows its card")
    source_row(d, tx, y + h - 16, inner, story["src"], story["pill"],
               src_size=7.5, pill_size=7)


def brief_line(d, x, y, w, place, text, src):
    size = 9
    while size >= 7:
        pf = F(COND_B, size)
        rf = F(COND_R, size)
        rest = f" {text} — {src}"
        if tw(d, place, pf) + tw(d, rest, rf) <= w:
            break
        size -= 0.5
    pf = F(COND_B, size)
    rf = F(COND_R, size)
    rest = f" {text} — {src}"
    need(tw(d, place, pf) + tw(d, rest, rf) <= w + 0.5,
         f"brief too wide: {place} {text}")
    d.text((x, y), place, font=pf, fill=RED_D)
    d.text((x + tw(d, place, pf), y), rest, font=rf, fill=BODY)


def briefs_block(d, x, y, w, h):
    d.text((x, y), "ALSO ON THURSDAY 3 DECEMBER", font=F(COND_B, 11),
           fill=RED)
    tail = "18 MORE STORIES · SOURCES AT LINE END"
    d.text((x + w - tw(d, tail, F(COND_M, 9)), y + 2), tail,
           font=F(COND_M, 9), fill=MUTED)
    d.line([x, y + 15, x + w, y + 15], fill=BORDER, width=1)
    col_xs = [x, x + 338, x + 676]
    col_w = 324
    for i, (place, text, src) in enumerate(BRIEFS):
        col, row = i % 3, i // 3
        brief_line(d, col_xs[col], y + 18 + row * 9.2, col_w, place, text, src)


def datecheck_block(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=5,
                        fill=(252, 240, 234), outline=(216, 150, 140), width=1)
    d.rectangle([x, y, x + 5, y + h], fill=RED)
    d.text((x + 11, y + 5), "NOT 3 DECEMBER", font=F(COND_B, 10), fill=RED_D)
    d.text((x + 11, y + 17), "— LEFT OUT", font=F(COND_B, 10), fill=RED_D)
    draw_wrapped(d, x + 118, y + 4, DATE_CHECK, F(COND_R, 9), w - 128, 11,
                 BODY, 2, "date-check strip")


def footer(d, x, y, w):
    left = ("All stories happened or were first reported Thu 3 Dec 2026 · "
            "Scenes drawn, not photos")
    right = ("CONFIRMED 2+ outlets · REPORTED one outlet · OFFICIAL "
             "authority · FORECAST scheduled")
    lf = F(COND_R, 9)
    rf = F(COND_R, 9)
    need(tw(d, left, lf) + tw(d, right, rf) + 16 <= w, "footer too wide")
    d.text((x, y), left, font=lf, fill=MUTED)
    d.text((x + w - tw(d, right, rf), y), right, font=rf, fill=MUTED)


def build():
    need(len(GRID) == 20 and len(FEATURES) == 4 and len(SIDE) == 2,
         "pictured story counts drifted")
    need(len(BRIEFS) == 18, "briefs count drifted")
    pictured = 1 + len(SIDE) + len(GRID) + len(FEATURES)
    need(pictured == 27 and pictured + len(BRIEFS) == 45,
         "breadth must stay 45 stories")
    need(sorted(GRID_SCENES) == [s["n"] for s in GRID], "grid scenes missing")
    need(sorted(FEATURE_SCENES) == [s["n"] for s in FEATURES],
         "feature scenes missing")

    img = Image.new("RGB", (W, H), PAPER)
    paper_texture(img)
    d = ImageDraw.Draw(img)

    masthead(d)
    hero_card(img, d, MX, 102, 640, 280)
    side_card(img, d, 660, 102, 352, 137, SIDE[0], SIDE_SCENES[0])
    side_card(img, d, 660, 245, 352, 137, SIDE[1], SIDE_SCENES[1])
    numbers_band(d, MX, 388, CONTENT_W, 26)

    col_w = [195, 195, 195, 195, 196]
    col_x = [MX + sum(col_w[:i]) + 6 * i for i in range(5)]
    for i, story in enumerate(GRID):
        col, row = i % 5, i // 5
        grid_card(img, d, col_x[col], 420 + row * 96, col_w[col], 90, story)

    feat_w = [245, 245, 246, 246]
    feat_x = [MX + sum(feat_w[:i]) + 6 * i for i in range(4)]
    for i, story in enumerate(FEATURES):
        feature_card(img, d, feat_x[i], 804, feat_w[i], 80, story)

    briefs_block(d, MX, 890, CONTENT_W, 64)
    datecheck_block(d, MX, 958, CONTENT_W, 32)
    footer(d, MX, 996, CONTENT_W)

    need(img.size == (1024, 1024), "canvas drifted")
    img.save(OUT, format="PNG", compress_level=6)
    data = open(OUT, "rb").read()
    need(len(data) <= 1024 * 1024, "entry.png exceeds 1 MiB")
    import hashlib
    print(f"entry.png {len(data)} bytes sha256 "
          f"{hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    build()
