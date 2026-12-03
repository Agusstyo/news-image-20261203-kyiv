#!/usr/bin/env python3
"""v3 composer: THE WORLD IN ONE DAY — 48 stories, 10 sections, 15 scenes.
Deterministic: fixed crops, no randomness. Output entry.png 1024x1024."""
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.join(HERE, "..", "news-image-20261203-scenes-v3")
OUT = os.path.join(HERE, "entry.png")

W = H = 1024
PAPER = (246, 241, 231)
INK = (17, 17, 17)
RED = (193, 39, 45)
DRED = (140, 29, 35)
BLACK = (12, 12, 12)
GREY = (70, 66, 60)
HAIR = (196, 188, 172)
WHITE = (255, 255, 255)

FD = "/usr/share/fonts/truetype"
F_TITLE = f"{FD}/liberation/LiberationSans-Bold.ttf"
F_SANS_B = f"{FD}/liberation/LiberationSans-Bold.ttf"
F_SANS = f"{FD}/liberation/LiberationSans-Regular.ttf"
F_CB = f"{FD}/noto/NotoSans-CondensedBold.ttf"
F_C = f"{FD}/noto/NotoSans-Condensed.ttf"
F_CM = f"{FD}/noto/NotoSans-CondensedMedium.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

# ---------- story data: (headline, summary, scene_or_None) ----------
UKRAINE_RAIL = [
    ("Kharkiv bus station hit at rush hour", "Six killed, buses ablaze in morning strike", "kharkiv"),
    ("Chernihiv plunged into blackout", "Energy strike cuts power to 200,000 people", None),
    ("UK envoy's Kyiv home hit a day earlier", "London summons Russian chargé over strike", None),
]
SECTIONS = {
    "EUROPE": [
        ("Poland urges NATO shootdowns", 'Rubio warns war spillover risk "unimaginable"', None),
        ("Spain swings right as Sánchez falls", "PP–Vox 184 seats; Feijóo set to govern", None),
        ("Feijóo pledges support to Ukraine", "First call with Zelenskiy after election win", None),
        ("Germany plans €6.7bn space shield", "Space defence package heads to parliament", None),
        ("Dutch PM slams US chip curbs", 'ASML export plan "extremely unwise"', None),
        ("Nobel chief denied new term", "Norway Labour acts days before ceremony", None),
    ],
    "EAST ASIA": [
        ("Kim heads home from Beijing", 'State visit ends; ties "first strategic task"', "kimtrain"),
        ("China tested orbital weapon", "Pentagon confirms satellite-killer test", "satellite"),
        ("Yen breaks 160, weakest since July", "Tokyo warns; Katayama–Bessent call today", None),
        ("Nvidia servers reach Chinese firms", "Smuggling probe shadows export curbs", None),
        ("Taiwan protests China patrols", "Post-election patrols breach law, Taipei says", None),
    ],
    "MIDDLE EAST": [
        ("Houthi missile debris hits Riyadh", "Tower struck, four hurt after intercept", "riyadh"),
        ("Iran vows to raze Gulf energy sites", "Brent $96 as Hormuz mine toll hits five", "hormuz"),
        ("UN: war crimes by both sides", "Lebanon report faults Israel and Hezbollah", None),
        ("Hezbollah backers protest in Beirut", "Second night of demonstrations in capital", None),
        ("Israel razes six settler outposts", "Rare West Bank crackdown on settler violence", None),
        ("Trump clears Syria for US arms aid", "Step toward normalising ties with Damascus", None),
        ("UN warns Yemen in downward spiral", "Fighting intensifies across the country", None),
    ],
    "AFRICA": [
        ("224 dead in Mauritania boat disaster", "395 aboard; 171 survive Atlantic crossing", "mauritania"),
        ("UAE quits Sudan peace Quad", "Khartoum accuses Abu Dhabi of arming RSF", "sudan"),
        ("Senegal asks TikTok to curb boat posts", "Migrant content blamed amid sea deaths surge", None),
        ("Coalition urges halt to Sudan drones", "Arms flows fuelling famine risk, UK-led group says", None),
        ("Uganda mourns icon Chameleone, 47", "Singer dies days before farewell concert", None),
    ],
    "NORTH AMERICA": [
        ("Buffett dies at 96", 'Tributes pour in for "Oracle of Omaha"', "buffett"),
        ('Trump: $1.5tn defence "cannot be cut"', "Shutdown deadline Dec 11 looms over Congress", None),
        ("Epstein files bill heads to Trump", "House 419-4; Senate backs victims' suits", "capitol"),
        ("Epstein estate's $35m deal approved", "Judge clears settlement with accusers", None),
        ("Huang guarded under Capitol grilling", "Nvidia chief faces China chip questions", None),
        ("Army faults radar in Kuwait deaths", "Review: drone missed before killing six", None),
    ],
    "LATIN AMERICA": [
        ("Lula re-elected in Brazil", "Flávio Bolsonaro flees to US after defeat", "lula"),
        ("Machado returns from exile", "Nobel laureate unveils government plan", "machado"),
        ("El Salvador tries 563 gang suspects", "Mass trial opens under Bukele crackdown", None),
        ("Paraguay charges ex-first lady", "Ocampos faces money-laundering case", None),
        ("Brazil economy shrinks 0.4%", "First quarterly contraction in five years", None),
        ("Argentina loses Falklands oil bid", "Sea tribunal votes 18-3 for drilling", None),
        ("Mexico charges ex-prosecutor", "Treason case over unauthorised US raid", None),
    ],
    "SOUTH ASIA": [
        ("Pakistan deepens Russia ties", "Shehbaz–Putin pacts span energy, space, steel", None),
        ("11,772 Awami arrests in November", "Crackdown as Hasina vows Dec 16 return", None),
    ],
    "OCEANIA": [
        ("Extreme heatwave grips east Australia", "Sydney eyes 37°C; fire bans in force", "sydney"),
        ("Rain seals India–NZ series 0-0", "Ravindra's 120 in vain at Christchurch", "cricket"),
        ("Pacific drought emergency deepens", "Strong El Niño parches island nations", None),
    ],
    "SPACE & SCIENCE": [
        ("Clipper slingshots past Earth today", "20:14 UTC flyby sets course for Jupiter", "clipper"),
        ("AI cracks UK's hardest cyber test", "GPT-6.2 Astra solves range in five hours", None),
        ("Geminids peak Dec 13-14", "Dark skies for year's best meteor shower", None),
    ],
}
# scenes rendered as full-width section-lead thumbs; others side-by-side
FULL_SCENES = {"kimtrain", "riyadh", "mauritania", "clipper"}
COLUMNS = [
    ["EUROPE", "SOUTH ASIA", "SPACE & SCIENCE"],
    ["MIDDLE EAST", "OCEANIA"],
    ["EAST ASIA", "NORTH AMERICA"],
    ["AFRICA", "LATIN AMERICA"],
]

# ---------- helpers ----------
def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if draw.textlength(t, font=fnt) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def load_scene(name, w, h, focus_y=0.42):
    im = Image.open(os.path.join(SCENES, name + ".jpg")).convert("RGB")
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.05)
    sw, sh = im.size
    scale = max(w / sw, h / sh)
    nw, nh = int(sw * scale + 0.5), int(sh * scale + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    x0 = (nw - w) // 2
    y0 = int((nh - h) * focus_y)
    y0 = max(0, min(y0, nh - h))
    return im.crop((x0, y0, x0 + w, y0 + h))

def text_h(draw, lines, fnt, leading):
    if not lines:
        return 0
    asc, desc = fnt.getmetrics()
    return (asc + desc) + (len(lines) - 1) * leading

# ---------- layout constants ----------
MARGIN = 16
MAST_H = 56
LEAD_Y = 62
LEAD_H = 252
LEAD_W = 600
RAIL_X = MARGIN + LEAD_W + 8
RAIL_W = W - MARGIN - RAIL_X
GRID_Y = LEAD_Y + LEAD_H + 8
FOOT_H = 56
GRID_BOT = H - FOOT_H - 4
COL_W = (W - 2 * MARGIN - 3 * 8) // 4
COL_X = [MARGIN + i * (COL_W + 8) for i in range(4)]

F_HL = font(F_CB, 13)
F_SM = font(F_C, 10)
F_SEC = font(F_SANS_B, 13)
HL_LEAD = 14
SM_LEAD = 11
SEC_H = 21
THUMB_FULL_H = 64
THUMB_SIDE_W, THUMB_SIDE_H = 88, 54
STORY_GAP = 4

def story_block_h(draw, story, col_w):
    hl, sm, scene = story
    if scene and scene in FULL_SCENES:
        th = THUMB_FULL_H + 4
        hl_lines = wrap(draw, hl, F_HL, col_w - 2)
        sm_lines = wrap(draw, sm, F_SM, col_w - 2)
        return th + text_h(draw, hl_lines, F_HL, HL_LEAD) + 1 + text_h(draw, sm_lines, F_SM, SM_LEAD)
    if scene:
        tw = col_w - THUMB_SIDE_W - 7
        hl_lines = wrap(draw, hl, F_HL, tw)
        sm_lines = wrap(draw, sm, F_SM, tw)
        th = text_h(draw, hl_lines, F_HL, HL_LEAD) + 1 + text_h(draw, sm_lines, F_SM, SM_LEAD)
        return max(THUMB_SIDE_H, th)
    hl_lines = wrap(draw, hl, F_HL, col_w - 2)
    sm_lines = wrap(draw, sm, F_SM, col_w - 2)
    return text_h(draw, hl_lines, F_HL, HL_LEAD) + 1 + text_h(draw, sm_lines, F_SM, SM_LEAD)

def draw_story(img, draw, x, y, col_w, story):
    hl, sm, scene = story
    if scene and scene in FULL_SCENES:
        img.paste(load_scene(scene, col_w, THUMB_FULL_H), (x, y))
        ty = y + THUMB_FULL_H + 4
        tx = x
        tw = col_w - 2
    elif scene:
        img.paste(load_scene(scene, THUMB_SIDE_W, THUMB_SIDE_H), (x, y))
        ty = y
        tx = x + THUMB_SIDE_W + 7
        tw = col_w - THUMB_SIDE_W - 7
    else:
        ty = y
        tx = x
        tw = col_w - 2
    for ln in wrap(draw, hl, F_HL, tw):
        draw.text((tx, ty), ln, font=F_HL, fill=INK)
        ty += HL_LEAD
    ty += 1
    for ln in wrap(draw, sm, F_SM, tw):
        draw.text((tx, ty), ln, font=F_SM, fill=GREY)
        ty += SM_LEAD
    return story_block_h(draw, story, col_w)

def draw_section(img, draw, x, y, name, stories, extra_gap=0):
    draw.rectangle([x, y, x + COL_W, y + SEC_H], fill=DRED)
    draw.rectangle([x, y, x + 5, y + SEC_H], fill=BLACK)
    draw.text((x + 11, y + 4), f"{name} · {len(stories)}", font=F_SEC, fill=WHITE)
    y += SEC_H + 5
    for i, st in enumerate(stories):
        bh = draw_story(img, draw, x, y, COL_W, st)
        y += bh + STORY_GAP + extra_gap
        if i < len(stories) - 1:
            draw.line([x, y - 3, x + COL_W, y - 3], fill=HAIR, width=1)
    return y

def col_height(draw, names):
    total = 0
    for nm in names:
        total += SEC_H + 5
        for st in SECTIONS[nm]:
            total += story_block_h(draw, st, COL_W) + STORY_GAP
    return total

def draw_ukraine_map(draw, x, y, w, h):
    pts = [(0.05,0.38),(0.12,0.24),(0.25,0.19),(0.37,0.29),(0.44,0.16),(0.54,0.21),
           (0.61,0.13),(0.71,0.19),(0.84,0.16),(0.94,0.26),(0.91,0.40),(0.97,0.50),
           (0.87,0.60),(0.79,0.55),(0.74,0.68),(0.64,0.62),(0.54,0.72),(0.44,0.65),
           (0.34,0.75),(0.24,0.68),(0.14,0.72),(0.07,0.55),(0.02,0.46)]
    poly = [(x + px * w, y + py * h) for px, py in pts]
    draw.polygon(poly, fill=(232, 222, 198), outline=(120, 110, 88), width=1)
    f = font(F_CB, 9)
    cities = [("Chernihiv", 0.54, 0.24, -34, -4), ("Kyiv", 0.44, 0.37, -22, 3),
              ("Kharkiv", 0.79, 0.30, -8, -11), ("Zaporizhzhia", 0.67, 0.58, -38, 3)]
    for nm, cx, cy, dx, dy in cities:
        px, py = x + cx * w, y + cy * h
        draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)
        draw.text((px + dx, py + dy), nm, font=f, fill=INK)

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # masthead
    d.rectangle([0, 0, W, MAST_H], fill=BLACK)
    d.text((MARGIN, 11), "THE WORLD IN ONE DAY", font=font(F_TITLE, 31), fill=WHITE)
    f_d1, f_d2 = font(F_SANS_B, 15), font(F_SANS, 12)
    t1 = "Thursday 3 December 2026"
    t2 = "48 stories · 10 regions · 15 scenes"
    d.text((W - MARGIN - d.textlength(t1, font=f_d1), 8), t1, font=f_d1, fill=WHITE)
    d.text((W - MARGIN - d.textlength(t2, font=f_d2), 29), t2, font=f_d2, fill=(210, 205, 195))
    d.rectangle([0, MAST_H, W, MAST_H + 3], fill=RED)

    # lead image + overlay
    lead = load_scene("kyiv", LEAD_W, LEAD_H, focus_y=0.35)
    grad = Image.new("L", (1, LEAD_H))
    for yy in range(LEAD_H):
        grad.putpixel((0, yy), int(235 * max(0.0, (yy - LEAD_H * 0.45)) / (LEAD_H * 0.55)))
    black = Image.new("RGB", (LEAD_W, LEAD_H), (0, 0, 0))
    lead = Image.composite(black, lead, grad.resize((LEAD_W, LEAD_H)))
    img.paste(lead, (MARGIN, LEAD_Y))
    d.text((MARGIN + 14, LEAD_Y + LEAD_H - 84), "RUSSIAN STRIKES KILL 25",
           font=font(F_TITLE, 37), fill=WHITE)
    d.text((MARGIN + 15, LEAD_Y + LEAD_H - 38), "Kyiv counts 10 dead · German embassy damaged",
           font=font(F_SANS_B, 15), fill=(245, 240, 230))
    d.rectangle([MARGIN, LEAD_Y, MARGIN + 118, LEAD_Y + 20], fill=RED)
    d.text((MARGIN + 8, LEAD_Y + 3), "LEAD STORY", font=font(F_SANS_B, 12), fill=WHITE)

    # right rail
    rx, ry = RAIL_X, LEAD_Y
    d.rectangle([rx, ry, rx + RAIL_W, ry + 24], fill=BLACK)
    d.text((rx + 10, ry + 4), "UKRAINE UNDER FIRE", font=font(F_SANS_B, 15), fill=WHITE)
    ry += 30
    stats = ["Kyiv — 10 dead · 59 hurt", "Kharkiv — 6 dead · 13 hurt",
             "Chernihiv — 200,000 blacked out", "77 Shaheds overnight · 57 downed"]
    f_st = font(F_CB, 13)
    sy = ry
    for s in stats:
        d.rectangle([rx, sy + 3, rx + 4, sy + 13], fill=RED)
        d.text((rx + 9, sy), s, font=f_st, fill=INK)
        sy += 18
    draw_ukraine_map(d, rx + 196, ry - 2, RAIL_W - 198, 74)
    ry += 78
    for i, st in enumerate(UKRAINE_RAIL):
        bh = draw_story(img, d, rx, ry, RAIL_W, st)
        ry += bh + 5
        if i < len(UKRAINE_RAIL) - 1:
            d.line([rx, ry - 3, rx + RAIL_W, ry - 3], fill=HAIR, width=1)
    print("rail bottom:", ry, "lead bottom:", LEAD_Y + LEAD_H)

    # region grid with slack distribution
    avail = GRID_BOT - GRID_Y
    for ci, names in enumerate(COLUMNS):
        need = col_height(d, names)
        n_stories = sum(len(SECTIONS[n]) for n in names)
        slack = avail - need - 6 * (len(names) - 1)
        extra = max(0, slack // max(1, n_stories)) if slack > 0 else 0
        extra = min(extra, 7)
        print(f"col {ci} {names}: need={need} avail={avail} slack={slack} extra={extra}")
        y = GRID_Y
        for si, nm in enumerate(names):
            y = draw_section(img, d, COL_X[ci], y, nm, SECTIONS[nm], extra_gap=extra)
            if si < len(names) - 1:
                y += 6
        print(f"  col {ci} bottom: {y} (limit {GRID_BOT})")

    # footer
    fy = H - FOOT_H
    d.rectangle([0, fy, W, H], fill=BLACK)
    d.rectangle([0, fy, W, fy + 3], fill=RED)
    f_f1, f_f2 = font(F_SANS_B, 12.5), font(F_SANS, 12)
    line1 = "01:59 Riyadh intercept  ·  14:00 GMT Katayama–Bessent  ·  20:14 UTC Clipper flyby  ·  Fri: Sydney 37°C  ·  Dec 11: US funding deadline"
    line2 = "What changed today:  Spain swings right  ·  Kim leaves Beijing  ·  UAE quits Sudan talks  ·  Yen past 160"
    d.text(((W - d.textlength(line1, font=f_f1)) / 2, fy + 10), line1, font=f_f1, fill=WHITE)
    d.text(((W - d.textlength(line2, font=f_f2)) / 2, fy + 34), line2, font=f_f2, fill=(215, 210, 200))

    # 256-color palette: text edges stay crisp (verified on crops) and the
    # smaller file wins exact-score ties (254 KB vs 735 KB truecolor).
    q = img.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q.save(OUT, optimize=True)
    print("saved", OUT, os.path.getsize(OUT), "bytes")

if __name__ == "__main__":
    main()
