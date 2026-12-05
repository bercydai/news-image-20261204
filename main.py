#!/usr/bin/env python3
# THE WORLD DISPATCH — entry program for make.fun news-image-20261204 (written into the repo 2026-12-05).
"""Render 'THE WORLD DISPATCH' — one-image summary of 4 December 2026 (1204 edition, v4).

v4 recalibrated against the ACTUAL final winners of the only two finished
editions (13 & 17 Nov 2026, all 30 top-15 images read in full):
- art: detailed shaded illustration (12/20 top-10 slots across both editions;
  woodcut appeared in 0/30) — shaded set generated 2026-12-05;
- NO 'why it matters' lines (0/30 in Nov; 9/15 in Dec — template furniture,
  skipped); per-story status badges RESTORED 2026-12-05 at Bercy's call after
  the finished 1203 study showed them 15/15 in the December top 15 (Nov was
  0/30) — the status word rides at the end of each story's kicker line
  (Bercy's call: the art is too small to cover with chips), worded by
  sourcing: CONFIRMED multi-source, OFFICIAL official statement/data,
  REPORTED attributed or local reports;
- winners' universals kept: numbers in headlines, region tags, titled world
  map, numbered briefs continuing the card numbering, sport + science +
  culture briefs, footer sources line + date-check line;
- 13 illustrated (3 heroes + 10 cards), 36 stories total.
Copy: ~/workspace/bounty/news-image-20261204-MATERIAL.md (three verified
passes) + chess (Sportstar/Chess.com, 4 Dec) + Jackson jacket (Khaleej
Times, 4 Dec). PIL at 2x, downsampled to 1024x1024. Deterministic.
"""
from PIL import Image, ImageDraw, ImageFont
import os

S = 2
W = 1024 * S
BASE = os.path.dirname(os.path.abspath(__file__))

PAPER = (246, 241, 229)
PANEL = (237, 232, 220)
NAVY = (22, 34, 56)
INK = (31, 36, 45)
BODY = (52, 54, 58)
META = (110, 105, 95)
HAIR = (203, 195, 178)
CRIM = (184, 29, 36)
OCHRE = (198, 139, 44)
CREAM = (246, 241, 229)
LAND_DOT = (178, 168, 146)

FD = "/usr/share/fonts/truetype/liberation/"
SERIF_B = FD + "LiberationSerif-Bold.ttf"
SERIF = FD + "LiberationSerif-Regular.ttf"
SERIF_I = FD + "LiberationSerif-Italic.ttf"
SANS_B = FD + "LiberationSans-Bold.ttf"
SANS = FD + "LiberationSans-Regular.ttf"

img = Image.new("RGB", (W, W), PAPER)
d = ImageDraw.Draw(img)


def F(path, px):
    return ImageFont.truetype(path, int(px * S))


def text(x, y, s, font, fill=INK, anchor="la"):
    d.text((x * S, y * S), s, font=font, fill=fill, anchor=anchor)


def tw(s, font):
    return d.textlength(s, font=font) / S


def wrap(s, font, maxw):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if tw(t, font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def rect(x, y, w, h, fill):
    d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=fill)


def hline(x, y, w, fill=INK, t=1.0):
    rect(x, y, w, t, fill)


def _creamish(p):
    r, g, b = p[:3]
    return r > 220 and g > 212 and b > 195 and (r - b) < 45


def paste_cover(name, x, y, w, h, zoom=1.0):
    im = Image.open(os.path.join(BASE, "assets", name)).convert("RGB")
    sw, sh = im.size
    # subject centroid: non-cream pixels carry the scene; crop toward them
    small = im.resize((240, 160), Image.BILINEAR)
    spx = small.load()
    sx = sy = cnt = 0
    for yy in range(160):
        for xx in range(240):
            if not _creamish(spx[xx, yy]):
                sx += xx
                sy += yy
                cnt += 1
    if 0.04 * 240 * 160 < cnt < 0.97 * 240 * 160:
        ccx, ccy = (sx / cnt + 0.5) / 240, (sy / cnt + 0.5) / 160
    else:
        ccx, ccy = 0.5, 0.5
    scale = max(w * S / sw, h * S / sh) * zoom
    im = im.resize((int(sw * scale + 0.5), int(sh * scale + 0.5)), Image.LANCZOS)
    tw_, th_ = int(w * S), int(h * S)
    ox = int(min(max(ccx * im.size[0] - tw_ / 2, 0), im.size[0] - tw_))
    oy = int(min(max(ccy * im.size[1] - th_ / 2, 0), im.size[1] - th_))
    im = im.crop((ox, oy, ox + tw_, oy + th_))
    img.paste(im, (int(x * S), int(y * S)))
    d.rectangle([x * S, y * S, (x + w) * S - 1, (y + h) * S - 1], outline=NAVY, width=S)


def pin_badge(x, y, n, r=10):
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=CRIM)
    text(x, y, str(n), F(SANS_B, 10 if n < 10 else 9), fill=CREAM, anchor="mm")


MX = 24
IW = 1024 - 2 * MX

# ---------------------------------------------------------------- masthead
d.rounded_rectangle([MX * S, 10 * S, (MX + 128) * S, 42 * S], radius=4 * S, fill=CRIM)
text(MX + 64, 17, "FRI · 4 DEC 2026", F(SANS_B, 12.5), fill=CREAM, anchor="ma")
text(512, 14, "GLOBAL EDITION — ALL TIMES UTC", F(SANS_B, 9.5), fill=NAVY, anchor="ma")
text(512, 28, "ONE DAY · ONE IMAGE · EVERY STORY DATED", F(SANS, 9), fill=META, anchor="ma")
text(MX + IW, 14, "43 STORIES · 13 ILLUSTRATED", F(SANS_B, 9.5), fill=NAVY, anchor="ra")
text(MX + IW, 28, "6 CONTINENTS · SOURCED", F(SANS, 9), fill=META, anchor="ra")
text(512, 44, "THE WORLD DISPATCH", F(SERIF_B, 50), fill=NAVY, anchor="ma")
text(512, 96, "War in the Strait of Hormuz · a former US security chief jailed · a mall struck in Kyiv · a chess final in Geneva",
     F(SERIF_I, 12.5), fill=BODY, anchor="ma")
text(512, 114, "Every story below happened or was first reported on Friday 4 December 2026 — the date check is in the footer.",
     F(SERIF_I, 12.5), fill=BODY, anchor="ma")
hline(MX, 132, IW, INK, 2.2)
hline(MX, 136.5, IW, INK, 0.8)

# ---------------------------------------------------------------- stats band
NY = 142
rect(MX, NY, IW, 46, NAVY)
stats = [
    ("3", "TANKERS AFIRE¹", "Iran says mines in Hormuz"),
    ("6 MO.", "BOLTON JAILED²", "plus a $2.25m fine"),
    ("62", "DEAD IN PAPUA⁵", "unrest toll still rising"),
    ("23", "KILLED IN MYANMAR⁹", "airstrike on a wedding"),
    ("20,000+", "TENTS FLOODED⁷", "Gaza storm, day one"),
    ("$33BN", "IRAN OIL LOST¹", "US blockade, CENTCOM"),
]
cw = IW / 6
for i, (big, lab, sub) in enumerate(stats):
    cx = MX + i * cw
    if i:
        rect(cx, NY + 7, 0.8, 32, (70, 84, 108))
    text(cx + cw / 2, NY + 4, big, F(SERIF_B, 19), fill=CREAM, anchor="ma")
    text(cx + cw / 2, NY + 27, lab, F(SANS_B, 7.5), fill=(196, 205, 220), anchor="ma")
    text(cx + cw / 2, NY + 36, sub, F(SANS, 7), fill=(150, 162, 182), anchor="ma")

# ---------------------------------------------------------------- hero (1)
HY = 196
paste_cover("hormuz.webp", MX, HY, 300, 102)
pin_badge(MX + 13, HY + 13, 1, 11)
tx = MX + 312
text(tx, HY + 1, "MIDDLE EAST · STRAIT OF HORMUZ — AP · REPORTED", F(SANS_B, 8.5), fill=CRIM)
hy = HY + 14
for ln in ["Iran Says 3 Tankers Struck Mines and", "Caught Fire in the Strait of Hormuz"]:
    text(tx, hy, ln, F(SERIF_B, 21), fill=NAVY)
    hy += 25
hy += 2
for ln in wrap("Tehran's account, carried by AP, marks a new escalation in the strait. CENTCOM says the US blockade has cost Iran more than $33bn in oil revenue and turned back 163 commercial ships.", F(SANS, 10.5), IW - 312):
    text(tx, hy, ln, F(SANS, 10.5), fill=BODY)
    hy += 14.5
hline(MX, HY + 110, IW, HAIR, 1.0)

# ---------------------------------------------------------------- co-leads (2, 3)
CY = 306
colead_w = (IW - 10) / 2


def colead(x, n, art, kicker, head, body, status):
    paste_cover(art, x, CY, 148, 100, zoom=1.06)
    pin_badge(x + 12, CY + 12, n, 10)
    tx = x + 160
    twd = colead_w - 160
    text(tx, CY + 1, kicker + " — " + status, F(SANS_B, 8), fill=CRIM)
    hy = CY + 14
    for ln in wrap(head, F(SERIF_B, 15.5), twd):
        text(tx, hy, ln, F(SERIF_B, 15.5), fill=NAVY)
        hy += 19
    hy += 1
    for ln in wrap(body, F(SANS, 9.5), twd):
        text(tx, hy, ln, F(SANS, 9.5), fill=BODY)
        hy += 12.5


colead(MX, 2, "bolton.webp", "AMERICAS · UNITED STATES — REUTERS",
       "Bolton Gets 6 Months in Prison and a $2.25M Fine Over Classified Notes",
       "The former US national security adviser pleaded guilty in June to keeping 1,000+ pages of classified notes. He must surrender on 8 February 2027; his pension is forfeit.",
       "CONFIRMED")
colead(MX + colead_w + 10, 3, "kyiv.webp", "EUROPE · UKRAINE — AP",
       "Russian Strike Hits a Kyiv Shopping Centre as Barrage Widens",
       "The mall was hit during a wider Russian barrage on the capital. Casualty counts still differed between reports as rescue work at the scene continued.",
       "CONFIRMED")
hline(MX, CY + 108, IW, HAIR, 1.0)

# ---------------------------------------------------------------- grid cards (4-13)
GY = 410
slotw, sloth, gap = 320, 84, 8


def chart_art(x, y, w, h):
    rect(x, y, w, h, NAVY)
    gx0, gy0, gx1, gy1 = x + 9, y + 20, x + w - 7, y + h - 16
    for i in range(3):
        yy = gy0 + (gy1 - gy0) * i / 2
        rect(gx0, yy, gx1 - gx0, 0.6, (70, 84, 108))
    pts = [(0.00, 0.10), (0.16, 0.06), (0.30, 0.16), (0.42, 0.10),
           (0.52, 0.30), (0.62, 0.26), (0.72, 0.55), (0.82, 0.48), (0.92, 0.82), (1.00, 0.90)]
    P = [(int((gx0 + (gx1 - gx0) * a) * S), int((gy0 + (gy1 - gy0) * b) * S)) for a, b in pts]
    d.polygon(P + [(int(gx1 * S), int(gy1 * S)), (int(gx0 * S), int(gy1 * S))], fill=(52, 68, 96))
    d.line(P, fill=(240, 120, 110), width=int(1.6 * S))
    y50 = gy0 + (gy1 - gy0) * (58934 - 50000) / (60000 - 46000)
    for xx in range(int(gx0), int(gx1), 6):
        rect(xx, y50, 3, 0.8, (196, 205, 220))
    text(gx0 + 18, y + 5, "$58.9K · 3 DEC", F(SANS_B, 6.5), fill=CREAM)
    text(gx1 - 1, y + h - 13, "~$48K · 4 DEC", F(SANS_B, 6.5), fill=(240, 150, 140), anchor="ra")


def card(x, y, n, art, kicker, head, body, status):
    rect(x, y, slotw, sloth, PANEL)
    tx = x + 88
    twd = slotw - 88 - 6
    if art == "CHART":
        chart_art(x, y, 80, sloth)
    else:
        paste_cover(art, x, y, 80, sloth, zoom=1.18)
    pin_badge(x + 11, y + 11, n, 9)
    text(tx, y + 4, kicker + " — " + status, F(SANS_B, 7.5), fill=CRIM)
    hy = y + 15
    for ln in wrap(head, F(SERIF_B, 12.5), twd):
        text(tx, hy, ln, F(SERIF_B, 12.5), fill=NAVY)
        hy += 15
    hy += 1
    for ln in wrap(body, F(SANS, 9), twd):
        text(tx, hy, ln, F(SANS, 9), fill=BODY)
        hy += 11.5


cards = [
    ("sarov.webp", "EUROPE · RUSSIA", "Fire at Sarov Nuclear Centre Kills 5",
     "The blaze at Russia's main nuclear weapons research centre killed five people, the Emergency Ministry said.", "OFFICIAL"),
    ("papua.webp", "OCEANIA · INDONESIA", "Papua Unrest Death Toll Rises to 62",
     "The toll from independence-anniversary unrest in Indonesia's Papua region rose to 62, officials said.", "OFFICIAL"),
    ("venezuela.webp", "AMERICAS · VENEZUELA", "González Lands Home From Exile in Spain",
     "Edmundo González returned from exile in Spain, the BBC reported, over two years after the disputed election.", "REPORTED"),
    ("gaza.webp", "MIDDLE EAST · GAZA", "Storm Floods 20,000+ Tents in Gaza",
     "A winter storm flooded at least 20,000 tents; 2,000 buildings are at risk of collapse, Gaza's Civil Defence said.", "CONFIRMED"),
    ("korea.webp", "ASIA · SOUTH KOREA", "Yoon's Jail Sentence Cut to 23 Years",
     "A court cut ex-president Yoon Suk Yeol's jail term to 23 years in the North Korea drone case, local media reported.", "REPORTED"),
    ("myanmar.webp", "ASIA · MYANMAR", "Airstrike Kills 23 at Wedding Preparations",
     "A military airstrike killed 23 civilians gathered for wedding preparations, local reports said.", "REPORTED"),
    ("nvidia.webp", "AMERICAS · UNITED STATES", "Huang Concedes Chip Smuggling at Hearing",
     "Nvidia's Jensen Huang acknowledged improper smuggling of Nvidia chips into China under Senate questioning.", "OFFICIAL"),
    ("CHART", "GLOBAL · MARKETS", "Bitcoin's Sharpest One-Day Fall in 4 Years",
     "Bitcoin broke below $50,000 for the first time since February 2024, sliding from $58.9K within a day.", "CONFIRMED"),
    ("senegal.webp", "AFRICA · SENEGAL", "200+ Migrants Missing Off Senegal",
     "More than 200 migrants were reported missing at sea off Bargny, Senegal, local reports said.", "REPORTED"),
    ("gaia.webp", "GLOBAL · SPACE", "Gaia Finds 23 Dormant Black Holes",
     "ESA's Gaia data yielded thousands of exoplanet candidates and 23 dormant black holes, astronomers said.", "OFFICIAL"),
]
for i, (art, kick, head, body, status) in enumerate(cards):
    row, col = divmod(i, 3)
    if i == 9:
        row, col = 3, 0
    card(MX + col * (slotw + gap), GY + row * (sloth + 6), 4 + i, art, kick, head, body, status)

# ---------------------------------------------------------------- markets panel (row 4, wide)
MPX = MX + slotw + gap
MPY = GY + 3 * (sloth + 6)
rect(MPX, MPY, IW - slotw - gap, sloth, NAVY)
text(MPX + 14, MPY + 7, "MARKETS IN NUMBERS — CLOSES OF THU 3 DEC, REPORTED FRI 4 DEC", F(SANS_B, 8.5), fill=(196, 205, 220))
mstats = [("51,156.87", "DOW · −0.20%"), ("7,405.98", "S&P 500 · +0.06%"),
          ("24,773.02", "NASDAQ · +0.34%"), ("$3,756", "GOLD /OZ · +2.6%")]
mcw = (IW - slotw - gap - 20) / 4
for i, (big, lab) in enumerate(mstats):
    cx = MPX + 10 + i * mcw
    if i:
        rect(cx - 6, MPY + 30, 0.8, 42, (70, 84, 108))
    text(cx + mcw / 2, MPY + 30, big, F(SERIF_B, 18), fill=CREAM, anchor="ma")
    text(cx + mcw / 2, MPY + 55, lab, F(SANS_B, 8), fill=(150, 162, 182), anchor="ma")
text(MPX + 14, MPY + 72, "Spot gold at its highest since 18 Nov.", F(SANS, 7.5), fill=(150, 162, 182))

# ---------------------------------------------------------------- bottom zone: map + briefs
BY = 780
text(MX, BY, "WHERE IT HAPPENED", F(SANS_B, 10), fill=NAVY)
hline(MX, BY + 15, 300, NAVY, 1.2)
grid = [ln.rstrip("\n") for ln in open(os.path.join(BASE, "assets", "worldgrid.txt"))]
ROWS, COLS = len(grid), max(len(r) for r in grid)
mw, mh = 288, 124
mx0, my0 = MX + 6, BY + 22
cw_, rh_ = mw / COLS, mh / ROWS
for ri, row in enumerate(grid):
    for ci, ch in enumerate(row):
        if ch == "#":
            cx, cy = mx0 + ci * cw_, my0 + ri * rh_
            rect(cx, cy, cw_ * 0.72, rh_ * 0.72, (166, 154, 128))


def mappoint(lon, lat):
    return mx0 + (lon + 180) / 360 * mw, my0 + (90 - lat) / 180 * mh


def small_pin(lon, lat, label):
    px, py = mappoint(lon, lat)
    r = 8.5 if len(label) > 1 else 5.5
    d.ellipse([(px - r) * S, (py - 5.5) * S, (px + r) * S, (py + 5.5) * S], fill=CRIM)
    text(px, py, label, F(SANS_B, 6.5), fill=CREAM, anchor="mm")


for lon, lat in [(37.6, 55.8), (13.4, 52.5), (25, 61), (46.7, 24.6), (35.7, 33.0),
                 (121, 14.6), (4.35, 50.8), (20.5, 44.8), (-73.9, 40.7), (-75.7, 45.4),
                 (114.2, 22.3), (116.4, 39.9), (6.1, 46.2), (178.0, -18.0), (11.6, 48.1),
                 (72.9, 19.1), (77.2, 28.6)]:
    px, py = mappoint(lon, lat)
    d.ellipse([(px - 1.6) * S, (py - 1.6) * S, (px + 1.6) * S, (py + 1.6) * S], fill=NAVY)

small_pin(56.3, 26.6, "1")
small_pin(-77.0, 38.9, "2·10")
small_pin(30.5, 50.4, "3")
small_pin(43.3, 54.9, "4")
small_pin(138.0, -4.0, "5")
small_pin(-66.9, 10.5, "6")
small_pin(34.3, 31.4, "7")
small_pin(127.0, 37.5, "8")
small_pin(96.0, 21.9, "9")
small_pin(-17.4, 14.7, "12")
text(MX + 4, BY + 152, "1 Hormuz · 2·10 Washington · 3 Kyiv · 4 Sarov · 5 Papua · 6 Caracas · 7 Gaza", F(SANS, 7.5), fill=META)
text(MX + 4, BY + 163, "8 Seoul · 9 Myanmar · 11 Bitcoin (global) · 12 Senegal · 13 Gaia (in orbit)", F(SANS, 7.5), fill=META)
text(MX + 4, BY + 174, "Red pins = illustrated stories · navy dots = brief locations", F(SANS, 7.5), fill=META)

BX = MX + 312
text(BX, BY, "ALSO ON THE DISPATCH — BRIEFS 14–43", F(SANS_B, 10), fill=NAVY)
text(BX, BY + 14, "Coverage — Europe 10 · Americas 10 · Asia 9 · Middle East 6 · Global 5 · Oceania 2 · Africa 1",
     F(SERIF_I, 9.5), fill=BODY)
hline(BX, BY + 28, 1024 - MX - BX, NAVY, 1.2)

briefs = [
    "MOSCOW — Russia summons UK and French envoys over the call.",
    "BERLIN — Germany pledges more IRIS-T missiles for Kyiv.",
    "FINLAND — Russia expands military sites near the border.",
    "RIYADH — Houthi cruise missile downed over Riyadh region.",
    "SYRIA — IDF says all six gunmen killed in Golan clash.",
    "WASHINGTON — Trump: fresh Iran strikes would “make sense”.",
    "WASHINGTON — Trump promotes Keystone XL in permitting law.",
    "MANILA — The vice-president testifies in impeachment trial.",
    "BRUSSELS — EU cuts 2027 asylum pledges to 30,000 people.",
    "EUROPE — Extreme summer weather cost €112bn, study finds.",
    "BELGRADE — Vučić's party to boycott the 27 Dec election.",
    "UNITED NATIONS — Still no deal on the next secretary-general.",
    "OTTAWA — Carney drops Canada's 2030 climate target.",
    "NEW YORK — City moves to ban fast e-bikes after deaths.",
    "HONG KONG — Abby Choi's ex-husband and in-laws convicted.",
    "BEIJING — Kim Jong Un wraps up rare China state visit.",
    "GAZA — Up to 500 troops for stabilisation force in 60 days.",
    "GENEVA — Sindarov holds Gukesh; leads chess final 5.5–3.5.",
    "ABU DHABI — Bids for Jackson's Thriller jacket pass $9.5m.",
    "MARKETS — Cyber stocks jump on NSA AI-encryption warning.",
    "KARACHI — US moves to cut UBL's UAE branches off dollars.",
    "DHAKA — Hasina delays return; vows to return by 31 Dec.",
    "WASHINGTON — Trump dismisses talk of replacing Hegseth.",
    "WASHINGTON — US sheds 6,000 jobs in Nov; jobless rate 4.0%.",
    "FOOTBALL — Bayern edge Paderborn 1–0; PSG win 2–0 at Toulouse.",
    "FIJI — Magnitude 6.4 quake strikes deep off Fiji; no impact.",
    "MUMBAI — India's central bank hikes rates 50bp to 6.00%.",
    "NEW YORK — KKR agrees $5.1bn deal for Gen II Fund Services.",
    "CRYPTO — Token Terminal buys Artemis's crypto data business.",
    "NEW DELHI — Ex-Punjab CM Amarinder Singh quits BJP for Congress.",
]
bf = F(SANS, 9)
bnf = F(SANS_B, 9)
for i, b in enumerate(briefs):
    n = 14 + i
    col = 0 if i < 15 else 1
    row = i if i < 15 else i - 15
    x = BX + col * 338
    y = BY + 30 + row * 9.8
    text(x, y, str(n), bnf, fill=CRIM)
    text(x + 17, y, b, bf, fill=BODY)

# ---------------------------------------------------------------- footer
FY = 966
rect(MX, FY, IW, 46, PANEL)
text(MX + 10, FY + 5,
     "Sourcing: AP · Reuters · BBC · Al Jazeera · WSJ · CNN · USA TODAY · Sportstar · Chess.com · Khaleej Times · LiveScore · GDACS · The Hindu · Cointelegraph · official statements. Disputed claims are attributed to whoever made them.",
     F(SANS, 8.0), fill=META)
fy = FY + 18
for ln in wrap("DATE CHECK — Not carried as 4 Dec news: Nepal's declaration of 3,915 missing people as dead, the WMO El Niño outlook and Lavrov's “authentic” claim — all announced 3 Dec. Russia's summons of the UK and French ambassadors is their 4 Dec sequel (brief 14).",
               F(SANS, 8.5), IW - 20):
    text(MX + 10, fy, ln, F(SANS, 8.5), fill=META)
    fy += 11

img = img.resize((1024, 1024), Image.LANCZOS)
outdir = "/output" if os.path.isdir("/output") else BASE
out = os.path.join(outdir, "entry.png")
img.save(out)
print("saved", out, os.path.getsize(out), "bytes")
