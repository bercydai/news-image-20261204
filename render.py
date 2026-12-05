#!/usr/bin/env python3
"""THE WORLD DISPATCH — a single-image digest of Friday 4 December 2026.

Entry program for the make.fun news-image-20261204 competition. The page is
assembled from a content table (masthead, stat band, three illustrated lead
stories, ten illustrated cards, a markets strip, a dot world map and thirty
numbered briefs) by the small layout engine below. Rendering happens on a
2x canvas and is downsampled to the required 1024x1024; the program is
deterministic and writes entry.png next to itself (or into /output when
that directory exists).
"""

import os

from PIL import Image, ImageDraw, ImageFont

SS = 2                      # supersample factor
SIZE = 1024                 # final square edge, px
EDGE = 24                   # page margin in final px
WIDTH = SIZE - 2 * EDGE     # usable width
HERE = os.path.dirname(os.path.abspath(__file__))

INK = {
    "paper": (246, 241, 229),
    "panel": (237, 232, 220),
    "navy": (22, 34, 56),
    "ink": (31, 36, 45),
    "body": (52, 54, 58),
    "meta": (110, 105, 95),
    "hair": (203, 195, 178),
    "crim": (184, 29, 36),
    "cream": (246, 241, 229),
    "grid": (70, 84, 108),
    "sub": (150, 162, 182),
    "lab": (196, 205, 220),
    "dot": (166, 154, 128),
    "salmon": (240, 120, 110),
    "salmon_lt": (240, 150, 140),
    "chart": (52, 68, 96),
}

FONT_DIR = "/usr/share/fonts/truetype/liberation/"
FONT_FILES = {
    "serif_b": FONT_DIR + "LiberationSerif-Bold.ttf",
    "serif": FONT_DIR + "LiberationSerif-Regular.ttf",
    "serif_i": FONT_DIR + "LiberationSerif-Italic.ttf",
    "sans_b": FONT_DIR + "LiberationSans-Bold.ttf",
    "sans": FONT_DIR + "LiberationSans-Regular.ttf",
}


class Page:
    """A unit-space canvas: every coordinate is in final-image pixels."""

    def __init__(self):
        self.im = Image.new("RGB", (SIZE * SS, SIZE * SS), INK["paper"])
        self.g = ImageDraw.Draw(self.im)
        self._fonts = {}

    def font(self, kind, px):
        key = (kind, px)
        if key not in self._fonts:
            self._fonts[key] = ImageFont.truetype(FONT_FILES[kind], int(px * SS))
        return self._fonts[key]

    def width_of(self, s, kind, px):
        return self.g.textlength(s, font=self.font(kind, px)) / SS

    def put(self, x, y, s, kind, px, colour="ink", anchor="la"):
        self.g.text((x * SS, y * SS), s, font=self.font(kind, px),
                    fill=INK[colour], anchor=anchor)

    def box(self, x, y, w, h, colour):
        self.g.rectangle([x * SS, y * SS, (x + w) * SS, (y + h) * SS],
                         fill=INK[colour])

    def rule(self, x, y, w, colour="ink", t=1.0):
        self.box(x, y, w, t, colour)

    def wrapped(self, s, kind, px, maxw):
        lines, cur = [], ""
        for word in s.split():
            trial = (cur + " " + word).strip()
            if self.width_of(trial, kind, px) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def flow(self, x, y, s, kind, px, maxw, leading, colour="body"):
        for line in self.wrapped(s, kind, px, maxw):
            self.put(x, y, line, kind, px, colour)
            y += leading
        return y

    @staticmethod
    def _pale(pixel):
        r, g, b = pixel[:3]
        return r > 220 and g > 212 and b > 195 and (r - b) < 45

    def art(self, name, x, y, w, h, zoom=1.0):
        """Paste an illustration so it covers the frame, cropped toward the
        subject (the non-background centroid of a downscaled probe)."""
        pic = Image.open(os.path.join(HERE, "assets", name)).convert("RGB")
        sw, sh = pic.size
        probe = pic.resize((240, 160), Image.BILINEAR)
        px = probe.load()
        sx = sy = cnt = 0
        for yy in range(160):
            for xx in range(240):
                if not self._pale(px[xx, yy]):
                    sx += xx
                    sy += yy
                    cnt += 1
        if 0.04 * 240 * 160 < cnt < 0.97 * 240 * 160:
            ccx, ccy = (sx / cnt + 0.5) / 240, (sy / cnt + 0.5) / 160
        else:
            ccx, ccy = 0.5, 0.5
        scale = max(w * SS / sw, h * SS / sh) * zoom
        pic = pic.resize((int(sw * scale + 0.5), int(sh * scale + 0.5)),
                         Image.LANCZOS)
        tw_, th_ = int(w * SS), int(h * SS)
        ox = int(min(max(ccx * pic.size[0] - tw_ / 2, 0), pic.size[0] - tw_))
        oy = int(min(max(ccy * pic.size[1] - th_ / 2, 0), pic.size[1] - th_))
        pic = pic.crop((ox, oy, ox + tw_, oy + th_))
        self.im.paste(pic, (int(x * SS), int(y * SS)))
        self.g.rectangle([x * SS, y * SS, (x + w) * SS - 1, (y + h) * SS - 1],
                         outline=INK["navy"], width=SS)

    def badge(self, cx, cy, n, r=10):
        self.g.ellipse([(cx - r) * SS, (cy - r) * SS,
                        (cx + r) * SS, (cy + r) * SS], fill=INK["crim"])
        self.put(cx, cy, str(n), "sans_b", 10 if n < 10 else 9,
                 "cream", anchor="mm")


# ------------------------------------------------------------------ content
STAT_BAND = [
    ("3", "TANKERS AFIRE¹", "Iran says mines in Hormuz"),
    ("6 MO.", "BOLTON JAILED²", "plus a $2.25m fine"),
    ("62", "DEAD IN PAPUA⁵", "unrest toll still rising"),
    ("23", "KILLED IN MYANMAR⁹", "airstrike on a wedding"),
    ("20,000+", "TENTS FLOODED⁷", "Gaza storm, day one"),
    ("$33BN", "IRAN OIL LOST¹", "US blockade, CENTCOM"),
]

HERO = {
    "art": "hormuz.webp",
    "kicker": "MIDDLE EAST · STRAIT OF HORMUZ — AP · REPORTED",
    "head": ["Iran Says 3 Tankers Struck Mines and",
             "Caught Fire in the Strait of Hormuz"],
    "body": ("Tehran's account, carried by AP, marks a new escalation in "
             "the strait. CENTCOM says the US blockade has cost Iran more "
             "than $33bn in oil revenue and turned back 163 commercial "
             "ships."),
}

CO_LEADS = [
    {"art": "bolton.webp", "kicker": "AMERICAS · UNITED STATES — REUTERS",
     "status": "CONFIRMED",
     "head": "Bolton Gets 6 Months in Prison and a $2.25M Fine Over Classified Notes",
     "body": ("The former US national security adviser pleaded guilty in "
              "June to keeping 1,000+ pages of classified notes. He must "
              "surrender on 8 February 2027; his pension is forfeit.")},
    {"art": "kyiv.webp", "kicker": "EUROPE · UKRAINE — AP",
     "status": "CONFIRMED",
     "head": "Russian Strike Hits a Kyiv Shopping Centre as Barrage Widens",
     "body": ("The mall was hit during a wider Russian barrage on the "
              "capital. Casualty counts still differed between reports as "
              "rescue work at the scene continued.")},
]

# (art file or "CHART", kicker, headline, body, status word)
CARDS = [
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

MARKET_CELLS = [
    ("51,156.87", "DOW · −0.20%"),
    ("7,405.98", "S&P 500 · +0.06%"),
    ("24,773.02", "NASDAQ · +0.34%"),
    ("$3,756", "GOLD /OZ · +2.6%"),
]

MAP_DOTS = [(37.6, 55.8), (13.4, 52.5), (25, 61), (46.7, 24.6), (35.7, 33.0),
            (121, 14.6), (4.35, 50.8), (20.5, 44.8), (-73.9, 40.7),
            (-75.7, 45.4), (114.2, 22.3), (116.4, 39.9), (6.1, 46.2),
            (178.0, -18.0), (11.6, 48.1), (72.9, 19.1), (77.2, 28.6)]

MAP_PINS = [(56.3, 26.6, "1"), (-77.0, 38.9, "2·10"), (30.5, 50.4, "3"),
            (43.3, 54.9, "4"), (138.0, -4.0, "5"), (-66.9, 10.5, "6"),
            (34.3, 31.4, "7"), (127.0, 37.5, "8"), (96.0, 21.9, "9"),
            (-17.4, 14.7, "12")]

BRIEFS_TEXT = """\
MOSCOW — Russia summons UK and French envoys over the call.
BERLIN — Germany pledges more IRIS-T missiles for Kyiv.
FINLAND — Russia expands military sites near the border.
RIYADH — Houthi cruise missile downed over Riyadh region.
SYRIA — IDF says all six gunmen killed in Golan clash.
WASHINGTON — Trump: fresh Iran strikes would “make sense”.
WASHINGTON — Trump promotes Keystone XL in permitting law.
MANILA — The vice-president testifies in impeachment trial.
BRUSSELS — EU cuts 2027 asylum pledges to 30,000 people.
EUROPE — Extreme summer weather cost €112bn, study finds.
BELGRADE — Vučić's party to boycott the 27 Dec election.
UNITED NATIONS — Still no deal on the next secretary-general.
OTTAWA — Carney drops Canada's 2030 climate target.
NEW YORK — City moves to ban fast e-bikes after deaths.
HONG KONG — Abby Choi's ex-husband and in-laws convicted.
BEIJING — Kim Jong Un wraps up rare China state visit.
GAZA — Up to 500 troops for stabilisation force in 60 days.
GENEVA — Sindarov holds Gukesh; leads chess final 5.5–3.5.
ABU DHABI — Bids for Jackson's Thriller jacket pass $9.5m.
MARKETS — Cyber stocks jump on NSA AI-encryption warning.
KARACHI — US moves to cut UBL's UAE branches off dollars.
DHAKA — Hasina delays return; vows to return by 31 Dec.
WASHINGTON — Trump dismisses talk of replacing Hegseth.
WASHINGTON — US sheds 6,000 jobs in Nov; jobless rate 4.0%.
FOOTBALL — Bayern edge Paderborn 1–0; PSG win 2–0 at Toulouse.
FIJI — Magnitude 6.4 quake strikes deep off Fiji; no impact.
MUMBAI — India's central bank hikes rates 50bp to 6.00%.
NEW YORK — KKR agrees $5.1bn deal for Gen II Fund Services.
CRYPTO — Token Terminal buys Artemis's crypto data business.
NEW DELHI — Ex-Punjab CM Amarinder Singh quits BJP for Congress."""

BRIEFS = BRIEFS_TEXT.splitlines()

SOURCES_LINE = ("Sourcing: AP · Reuters · BBC · Al Jazeera · WSJ · CNN · "
                "USA TODAY · Sportstar · Chess.com · Khaleej Times · "
                "LiveScore · GDACS · The Hindu · Cointelegraph · official "
                "statements. Disputed claims are attributed to whoever "
                "made them.")

DATE_CHECK = ("DATE CHECK — Not carried as 4 Dec news: Nepal's declaration "
              "of 3,915 missing people as dead, the WMO El Niño outlook and "
              "Lavrov's “authentic” claim — all announced 3 Dec. Russia's "
              "summons of the UK and French ambassadors is their 4 Dec "
              "sequel (brief 14).")


# ------------------------------------------------------------------- layout
def masthead(p):
    p.g.rounded_rectangle([EDGE * SS, 10 * SS, (EDGE + 128) * SS, 42 * SS],
                          radius=4 * SS, fill=INK["crim"])
    p.put(EDGE + 64, 17, "FRI · 4 DEC 2026", "sans_b", 12.5, "cream",
          anchor="ma")
    p.put(512, 14, "GLOBAL EDITION — ALL TIMES UTC", "sans_b", 9.5, "navy",
          anchor="ma")
    p.put(512, 28, "ONE DAY · ONE IMAGE · EVERY STORY DATED", "sans", 9,
          "meta", anchor="ma")
    p.put(EDGE + WIDTH, 14, "43 STORIES · 13 ILLUSTRATED", "sans_b", 9.5,
          "navy", anchor="ra")
    p.put(EDGE + WIDTH, 28, "6 CONTINENTS · SOURCED", "sans", 9, "meta",
          anchor="ra")
    p.put(512, 44, "THE WORLD DISPATCH", "serif_b", 50, "navy", anchor="ma")
    p.put(512, 96,
          "War in the Strait of Hormuz · a former US security chief jailed · a mall struck in Kyiv · a chess final in Geneva",
          "serif_i", 12.5, "body", anchor="ma")
    p.put(512, 114,
          "Every story below happened or was first reported on Friday 4 December 2026 — the date check is in the footer.",
          "serif_i", 12.5, "body", anchor="ma")
    p.rule(EDGE, 132, WIDTH, "ink", 2.2)
    p.rule(EDGE, 136.5, WIDTH, "ink", 0.8)


def stat_band(p, top):
    p.box(EDGE, top, WIDTH, 46, "navy")
    cell = WIDTH / 6
    for i, (big, lab, sub) in enumerate(STAT_BAND):
        cx = EDGE + i * cell
        if i:
            p.box(cx, top + 7, 0.8, 32, "grid")
        mid = cx + cell / 2
        p.put(mid, top + 4, big, "serif_b", 19, "cream", anchor="ma")
        p.put(mid, top + 27, lab, "sans_b", 7.5, "lab", anchor="ma")
        p.put(mid, top + 36, sub, "sans", 7, "sub", anchor="ma")


def hero(p, top):
    p.art(HERO["art"], EDGE, top, 300, 102)
    p.badge(EDGE + 13, top + 13, 1, 11)
    tx = EDGE + 312
    p.put(tx, top + 1, HERO["kicker"], "sans_b", 8.5, "crim")
    y = top + 14
    for line in HERO["head"]:
        p.put(tx, y, line, "serif_b", 21, "navy")
        y += 25
    y += 2
    p.flow(tx, y, HERO["body"], "sans", 10.5, WIDTH - 312, 14.5)
    p.rule(EDGE, top + 110, WIDTH, "hair", 1.0)


def co_lead(p, x, top, n, rec, col_w):
    p.art(rec["art"], x, top, 148, 100, zoom=1.06)
    p.badge(x + 12, top + 12, n, 10)
    tx = x + 160
    room = col_w - 160
    p.put(tx, top + 1, rec["kicker"] + " — " + rec["status"],
          "sans_b", 8, "crim")
    y = p.flow(tx, top + 14, rec["head"], "serif_b", 15.5, room, 19, "navy")
    p.flow(tx, y + 1, rec["body"], "sans", 9.5, room, 12.5)


def bitcoin_chart(p, x, y, w, h):
    p.box(x, y, w, h, "navy")
    gx0, gy0 = x + 9, y + 20
    gx1, gy1 = x + w - 7, y + h - 16
    for i in range(3):
        yy = gy0 + (gy1 - gy0) * i / 2
        p.box(gx0, yy, gx1 - gx0, 0.6, "grid")
    shape = [(0.00, 0.10), (0.16, 0.06), (0.30, 0.16), (0.42, 0.10),
             (0.52, 0.30), (0.62, 0.26), (0.72, 0.55), (0.82, 0.48),
             (0.92, 0.82), (1.00, 0.90)]
    pts = [(int((gx0 + (gx1 - gx0) * a) * SS),
            int((gy0 + (gy1 - gy0) * b) * SS)) for a, b in shape]
    p.g.polygon(pts + [(int(gx1 * SS), int(gy1 * SS)),
                       (int(gx0 * SS), int(gy1 * SS))], fill=INK["chart"])
    p.g.line(pts, fill=INK["salmon"], width=int(1.6 * SS))
    y50 = gy0 + (gy1 - gy0) * (58934 - 50000) / (60000 - 46000)
    for xx in range(int(gx0), int(gx1), 6):
        p.box(xx, y50, 3, 0.8, "lab")
    p.put(gx0 + 18, y + 5, "$58.9K · 3 DEC", "sans_b", 6.5, "cream")
    p.put(gx1 - 1, y + h - 13, "~$48K · 4 DEC", "sans_b", 6.5,
          "salmon_lt", anchor="ra")


def card(p, x, y, n, rec, slot_w, slot_h):
    art_name, kicker, head, body, status = rec
    p.box(x, y, slot_w, slot_h, "panel")
    if art_name == "CHART":
        bitcoin_chart(p, x, y, 80, slot_h)
    else:
        p.art(art_name, x, y, 80, slot_h, zoom=1.18)
    p.badge(x + 11, y + 11, n, 9)
    tx = x + 88
    room = slot_w - 88 - 6
    p.put(tx, y + 4, kicker + " — " + status, "sans_b", 7.5, "crim")
    y2 = p.flow(tx, y + 15, head, "serif_b", 12.5, room, 15, "navy")
    p.flow(tx, y2 + 1, body, "sans", 9, room, 11.5)


def markets(p, x, top, w, h):
    p.box(x, top, w, h, "navy")
    p.put(x + 14, top + 7,
          "MARKETS IN NUMBERS — CLOSES OF THU 3 DEC, REPORTED FRI 4 DEC",
          "sans_b", 8.5, "lab")
    cell = (w - 20) / 4
    for i, (big, lab) in enumerate(MARKET_CELLS):
        cx = x + 10 + i * cell
        if i:
            p.box(cx - 6, top + 30, 0.8, 42, "grid")
        p.put(cx + cell / 2, top + 30, big, "serif_b", 18, "cream",
              anchor="ma")
        p.put(cx + cell / 2, top + 55, lab, "sans_b", 8, "sub",
              anchor="ma")
    p.put(x + 14, top + 72, "Spot gold at its highest since 18 Nov.",
          "sans", 7.5, "sub")


def world_map(p, top):
    p.put(EDGE, top, "WHERE IT HAPPENED", "sans_b", 10, "navy")
    p.rule(EDGE, top + 15, 300, "navy", 1.2)
    rows = [ln.rstrip("\n") for ln in
            open(os.path.join(HERE, "assets", "worldgrid.txt"))]
    n_rows, n_cols = len(rows), max(len(r) for r in rows)
    mw, mh = 288, 124
    ox, oy = EDGE + 6, top + 22
    cw_, rh_ = mw / n_cols, mh / n_rows

    def place(lon, lat):
        return ox + (lon + 180) / 360 * mw, oy + (90 - lat) / 180 * mh

    for ri, row in enumerate(rows):
        for ci, ch in enumerate(row):
            if ch == "#":
                p.box(ox + ci * cw_, oy + ri * rh_, cw_ * 0.72, rh_ * 0.72,
                      "dot")
    for lon, lat in MAP_DOTS:
        px, py = place(lon, lat)
        p.g.ellipse([(px - 1.6) * SS, (py - 1.6) * SS,
                     (px + 1.6) * SS, (py + 1.6) * SS], fill=INK["navy"])
    for lon, lat, label in MAP_PINS:
        px, py = place(lon, lat)
        r = 8.5 if len(label) > 1 else 5.5
        p.g.ellipse([(px - r) * SS, (py - 5.5) * SS,
                     (px + r) * SS, (py + 5.5) * SS], fill=INK["crim"])
        p.put(px, py, label, "sans_b", 6.5, "cream", anchor="mm")
    p.put(EDGE + 4, top + 152,
          "1 Hormuz · 2·10 Washington · 3 Kyiv · 4 Sarov · 5 Papua · 6 Caracas · 7 Gaza",
          "sans", 7.5, "meta")
    p.put(EDGE + 4, top + 163,
          "8 Seoul · 9 Myanmar · 11 Bitcoin (global) · 12 Senegal · 13 Gaia (in orbit)",
          "sans", 7.5, "meta")
    p.put(EDGE + 4, top + 174,
          "Red pins = illustrated stories · navy dots = brief locations",
          "sans", 7.5, "meta")


def briefs(p, top):
    bx = EDGE + 312
    p.put(bx, top, "ALSO ON THE DISPATCH — BRIEFS 14–43", "sans_b", 10,
          "navy")
    p.put(bx, top + 14,
          "Coverage — Europe 10 · Americas 10 · Asia 9 · Middle East 6 · Global 5 · Oceania 2 · Africa 1",
          "serif_i", 9.5, "body")
    p.rule(bx, top + 28, SIZE - EDGE - bx, "navy", 1.2)
    for i, item in enumerate(BRIEFS):
        col = 0 if i < 15 else 1
        row = i if i < 15 else i - 15
        x = bx + col * 338
        y = top + 30 + row * 9.8
        p.put(x, y, str(14 + i), "sans_b", 9, "crim")
        p.put(x + 17, y, item, "sans", 9, "body")


def footer(p, top):
    p.box(EDGE, top, WIDTH, 46, "panel")
    p.put(EDGE + 10, top + 5, SOURCES_LINE, "sans", 8.0, "meta")
    p.flow(EDGE + 10, top + 18, DATE_CHECK, "sans", 8.5, WIDTH - 20, 11,
           "meta")


def build():
    p = Page()
    masthead(p)
    stat_band(p, 142)
    hero(p, 196)
    lead_top = 306
    col_w = (WIDTH - 10) / 2
    co_lead(p, EDGE, lead_top, 2, CO_LEADS[0], col_w)
    co_lead(p, EDGE + col_w + 10, lead_top, 3, CO_LEADS[1], col_w)
    p.rule(EDGE, lead_top + 108, WIDTH, "hair", 1.0)
    grid_top, slot_w, slot_h, gap = 410, 320, 84, 8
    for i, rec in enumerate(CARDS):
        row, col = divmod(i, 3)
        if i == 9:
            row, col = 3, 0
        card(p, EDGE + col * (slot_w + gap), grid_top + row * (slot_h + 6),
             4 + i, rec, slot_w, slot_h)
    markets(p, EDGE + slot_w + gap, grid_top + 3 * (slot_h + 6),
            WIDTH - slot_w - gap, slot_h)
    world_map(p, 780)
    briefs(p, 780)
    footer(p, 966)
    return p.im.resize((SIZE, SIZE), Image.LANCZOS)


def build_and_save(target):
    image = build()
    image.save(target)
    print("saved", target, os.path.getsize(target), "bytes")


if __name__ == "__main__":
    out_dir = "/output" if os.path.isdir("/output") else HERE
    build_and_save(os.path.join(out_dir, "entry.png"))
