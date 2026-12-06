#!/usr/bin/env python3
"""Original artwork generator for the 6 December 2026 news-image entry.

Draws a one-page newspaper front page summing up the verified world news of
Sunday 6 December 2026, using only Pillow drawing primitives and the Noto
Sans fonts installed on this machine. No downloaded art, no network.

The page is drawn on a canvas twice the final size and then reduced, which
keeps edges and letterforms smooth. Run at build time:

    python3 generate_image.py

It writes entry.png (1024 x 1024) beside this file. The shipped program,
main.py, copies that finished picture to /output/entry.png.
"""
from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor
W = H = 1024

PAPER = (248, 244, 231)
INK = (22, 22, 24)
RED = (168, 30, 26)
BLUE = (30, 64, 128)
TEAL = (14, 104, 104)
GOLD = (178, 122, 20)
GREY = (94, 90, 82)
LIGHT = (236, 228, 204)
SKY = (196, 216, 232)
SAND = (226, 205, 160)

SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS_K = "/usr/share/fonts/truetype/noto/NotoSans-Black.ttf"


def font(path, size):
    return ImageFont.truetype(path, size * S)


def xy(box):
    return [v * S for v in box]


class Page:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), PAPER)
        self.d = ImageDraw.Draw(self.img)

    # -- basic helpers -------------------------------------------------
    def rect(self, box, fill=None, outline=None, width=1):
        self.d.rectangle(xy(box), fill=fill, outline=outline, width=width * S)

    def line(self, pts, fill=INK, width=2):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=width * S)

    def ellipse(self, box, fill=None, outline=None, width=1):
        self.d.ellipse(xy(box), fill=fill, outline=outline, width=width * S)

    def poly(self, pts, fill=None, outline=None):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill, outline=outline)

    def text(self, pos, s, fnt, fill=INK, anchor="la"):
        self.d.text((pos[0] * S, pos[1] * S), s, font=fnt, fill=fill, anchor=anchor)

    def text_c(self, cx, y, s, fnt, fill=INK):
        self.text((cx, y), s, fnt, fill=fill, anchor="ma")

    def width(self, s, fnt):
        return self.d.textlength(s, font=fnt) / S

    def wrap(self, s, fnt, max_w):
        words, lines, cur = s.split(), [], ""
        for w_ in words:
            trial = (cur + " " + w_).strip()
            if self.width(trial, fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w_
        if cur:
            lines.append(cur)
        return lines

    def para(self, pos, s, fnt, max_w, leading, fill=INK):
        x, y = pos
        for ln in self.wrap(s, fnt, max_w):
            self.text((x, y), ln, fnt, fill=fill)
            y += leading
        return y


# -- small flat illustrations ------------------------------------------

def illo_gaza(p, x, y, w, h):
    p.rect((x, y, x + w, y + h), fill=SKY)
    p.ellipse((x + w - 52, y + 10, x + w - 16, y + 46), fill=GOLD)
    # skyline of towers
    base = y + h
    for bx, bw, bh in [(4, 34, 62), (44, 26, 88), (76, 40, 54), (122, 28, 96),
                       (156, 36, 66), (198, 26, 80), (230, 38, 50)]:
        p.rect((x + bx, base - bh, x + bx + bw, base), fill=(88, 96, 110))
        for wy in range(base - bh + 8, base - 10, 14):
            p.rect((x + bx + 6, wy, x + bx + 12, wy + 6), fill=(240, 230, 170))
    # jet silhouette crossing the sky
    jx, jy = x + 26, y + 18
    p.poly([(jx, jy + 10), (jx + 52, jy + 4), (jx + 66, jy + 12), (jx + 52, jy + 16),
            (jx + 30, jy + 15), (jx + 12, jy + 20)], fill=INK)
    # burst over one tower
    cx, cy = x + 88, y + h - 108
    for dx, dy in [(0, -16), (11, -11), (16, 0), (11, 11), (0, 16), (-11, 11), (-16, 0), (-11, -11)]:
        p.line([(cx, cy), (cx + dx, cy + dy)], fill=RED, width=4)
    p.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=RED)


def illo_dam(p, x, y, w, h):
    p.rect((x, y, x + w, y + h), fill=SKY)
    # river
    p.rect((x, y + h - 34, x + w, y + h), fill=BLUE)
    for i in range(4):
        p.line([(x + 10 + i * 30, y + h - 20), (x + 34 + i * 30, y + h - 20)], fill=(170, 200, 235), width=3)
    # dam wall, slightly arched, with a road on top
    p.poly([(x + 8, y + h - 34), (x + 16, y + 34), (x + w - 16, y + 34), (x + w - 8, y + h - 34)], fill=(120, 118, 110))
    p.rect((x + 10, y + 26, x + w - 10, y + 36), fill=INK)
    for gx in range(x + 28, x + w - 20, 26):
        p.line([(gx, y + 40), (gx + 6, y + h - 38)], fill=(90, 88, 82), width=3)
    # missile trails arcing in
    for sx, ex in [(x + 12, x + 60), (x + 70, x + 108), (x + 150, x + 176)]:
        p.line([(sx, y + 4), (ex, y + 30)], fill=RED, width=3)
        p.ellipse((ex - 4, y + 26, ex + 4, y + 34), fill=RED)


def illo_mine(p, x, y, w, h):
    p.rect((x, y, x + w, y + h), fill=(240, 226, 190))
    p.ellipse((x + 12, y + 10, x + 44, y + 42), fill=GOLD)
    # mountains
    p.poly([(x, y + h), (x + 52, y + 38), (x + 104, y + h)], fill=(150, 128, 92))
    p.poly([(x + 70, y + h), (x + 128, y + 30), (x + w, y + h)], fill=(128, 106, 74))
    # headframe tower
    tx = x + w - 58
    p.line([(tx, y + h), (tx + 18, y + 26)], fill=INK, width=4)
    p.line([(tx + 40, y + h), (tx + 22, y + 26)], fill=INK, width=4)
    p.line([(tx + 4, y + h - 30), (tx + 36, y + h - 30)], fill=INK, width=3)
    p.ellipse((tx + 10, y + 18, tx + 30, y + 38), outline=INK, width=3)
    p.line([(tx + 20, y + 38), (tx + 20, y + 62)], fill=INK, width=3)
    p.rect((tx + 12, y + 62, tx + 28, y + 76), fill=RED)


def illo_flag(p, x, y, w, h):
    p.rect((x, y, x + w, y + h), fill=SKY)
    # ground and base sign block
    p.rect((x, y + h - 22, x + w, y + h), fill=(104, 128, 84))
    p.rect((x + w - 64, y + h - 44, x + w - 8, y + h - 22), fill=(120, 96, 60))
    # flagpole and US-style flag
    px = x + 22
    p.line([(px, y + 12), (px, y + h - 20)], fill=INK, width=4)
    fw, fh = 86, 46
    for i in range(7):
        col = RED if i % 2 == 0 else (245, 245, 245)
        p.rect((px + 3, y + 14 + i * (fh // 7 + 1), px + 3 + fw, y + 14 + (i + 1) * (fh // 7 + 1)), fill=col)
    p.rect((px + 3, y + 14, px + 3 + 36, y + 14 + 26), fill=BLUE)
    for r in range(3):
        for c in range(4):
            p.ellipse((px + 8 + c * 8, y + 18 + r * 8, px + 12 + c * 8, y + 22 + r * 8), fill=(245, 245, 245))


def illo_drone(p, x, y, w, h):
    p.rect((x, y, x + w, y + h), fill=(214, 226, 238))
    # city silhouette, kept inside the w-wide box
    base = y + h
    for bx, bw, bh in [(2, 20, 34), (26, 16, 52), (46, 22, 28), (72, 18, 44), (94, 22, 30)]:
        p.rect((x + bx, base - bh, x + bx + bw, base), fill=(96, 108, 128))
    # quadcopter drone
    cx, cy = x + w // 2, y + 34
    p.line([(cx - 30, cy - 12), (cx + 30, cy + 12)], fill=INK, width=4)
    p.line([(cx - 30, cy + 12), (cx + 30, cy - 12)], fill=INK, width=4)
    for dx, dy in [(-32, -14), (32, -14), (-32, 14), (32, 14)]:
        p.ellipse((cx + dx - 10, cy + dy - 4, cx + dx + 10, cy + dy + 4), outline=INK, width=3)
    p.ellipse((cx - 9, cy - 7, cx + 9, cy + 7), fill=INK)
    # intercept burst above the city, kept inside the illustration box
    bx, by = cx + 40, cy + 26
    for dx, dy in [(0, -13), (9, -9), (13, 0), (9, 9), (0, 13), (-9, 9), (-13, 0), (-9, -9)]:
        p.line([(bx, by), (bx + dx, by + dy)], fill=RED, width=3)
    p.ellipse((bx - 4, by - 4, bx + 4, by + 4), fill=GOLD)


def illo_phone(p, x, y, w, h):
    p.rect((x, y, x + w, y + h), fill=(228, 234, 240))
    # phone body
    p.rect((x + 26, y + 10, x + 74, y + h - 10), fill=INK)
    p.rect((x + 31, y + 18, x + 69, y + h - 22), fill=(245, 245, 245))
    for i, col in enumerate([BLUE, TEAL, GOLD]):
        p.rect((x + 37, y + 26 + i * 18, x + 49, y + 38 + i * 18), fill=col)
        p.line([(x + 53, y + 32 + i * 18), (x + 64, y + 32 + i * 18)], fill=GREY, width=3)
    # prohibition sign
    cx, cy, r = x + w - 34, y + h // 2, 24
    p.ellipse((cx - r, cy - r, cx + r, cy + r), outline=RED, width=6)
    p.line([(cx - 17, cy + 17), (cx + 17, cy - 17)], fill=RED, width=6)


# -- page assembly -------------------------------------------------------

def story_cell(p, x, y, w, kicker, color, headline, sub, illo):
    illo(p, x, y + 4, 118, 96)
    tx = x + 132
    p.text((tx, y), kicker, font(SANS_B, 15), fill=color)
    yy = p.para((tx, y + 24), headline, font(SANS_K, 21), w - 132, 26)
    p.para((tx, yy + 2), sub, font(SANS, 15.5), w - 132, 20, fill=(40, 40, 44))


def build():
    p = Page()
    M = 36  # margin
    R = W - M  # right edge

    # masthead
    p.text_c(W // 2, 18, "THE WORLD TODAY", font(SANS_K, 54))
    p.text_c(W // 2, 82, "ONE DAY · ONE IMAGE · NEWS FROM EVERY CONTINENT", font(SANS_B, 14), fill=GREY)
    p.line([(M, 108), (R, 108)], fill=INK, width=3)

    # date band
    p.rect((M, 118, R, 192), fill=INK)
    p.text_c(W // 2, 132, "SUNDAY · 6 DECEMBER 2026", font(SANS_K, 47), fill=(255, 255, 255))

    # lead story: Gaza
    ly = 210
    p.text((M, ly), "GAZA CITY — MIDDLE EAST", font(SANS_B, 17), fill=RED)
    yy = p.para((M, ly + 28), "Israel kills Hamas military chief in Gaza strike",
                font(SANS_K, 37), 600, 44)
    p.para((M, yy + 6),
           "An overnight strike on a Gaza City apartment killed Nafez Sbeih, head of "
           "Hamas's armed wing. Hamas confirmed his death: the fifth man to lead the "
           "wing since the war began. Six died in all, during a ceasefire.",
           font(SANS, 18), 600, 24, fill=(40, 40, 44))
    illo_gaza(p, 668, ly + 4, 320, 196)
    p.line([(M, 424), (R, 424)], fill=INK, width=2)

    # grid rows
    story_cell(p, M, 440, 464, "UKRAINE — EUROPE", BLUE,
               "Russian barrage kills 12; Kyiv and Kaniv dam hit",
               "Ukraine counted 25 cruise missiles and 123 drones in the assault. "
               "Ballistic missiles struck the capital and the Kaniv hydro dam on "
               "the Dnipro; the dam's road crossing is closed.",
               illo_dam)
    story_cell(p, 524, 440, 464, "PAKISTAN — ASIA", TEAL,
               "8 hostages killed at Reko Diq mine; Barrick halts work",
               "Separatist gunmen seized the Balochistan copper-gold camp. Troops "
               "killed all seven attackers and moved 1,300 staff to safety; the "
               "dead include an Australian and two South Africans.",
               illo_mine)
    p.line([(M, 640), (R, 640)], fill=GREY, width=1)
    story_cell(p, M, 656, 464, "UNITED STATES", RED,
               "Fort Hood shooter executed by firing squad",
               "Nidal Hasan, who killed 13 at the Texas base in 2009, was put to "
               "death there: the first US military execution since 1961, and the "
               "first by firing squad since 1945.",
               illo_flag)
    story_cell(p, 524, 656, 464, "SAUDI ARABIA — YEMEN", GOLD,
               "Saudi downs Houthi drone aimed at Riyadh",
               "The coalition said on Sunday it destroyed a drone bound for the "
               "capital region, and struck Houthi missile launchers in Sanaa "
               "and Dhamar as cross-border attacks grow.",
               illo_drone)
    p.line([(M, 856), (R, 856)], fill=INK, width=2)

    # Australia band
    ay = 870
    illo_phone(p, M, ay, 118, 84)
    p.text((M + 132, ay), "AUSTRALIA — TECHNOLOGY", font(SANS_B, 15), fill=BLUE)
    p.para((M + 132, ay + 24),
           "Meta says teen social-media ban removed 1.5 million accounts",
           font(SANS_K, 22), R - (M + 132), 27)
    p.para((M + 132, ay + 54),
           "A year into the world-first under-16 ban, Meta counts 1.5m Australian "
           "teen accounts removed, over 1m of them on Instagram.",
           font(SANS, 15.5), R - (M + 132), 20, fill=(40, 40, 44))

    # also-today strip
    sy = 968
    p.rect((M, sy, R, 1006), fill=LIGHT)
    p.text((M + 10, sy + 8), "ALSO TODAY", font(SANS_K, 14), fill=RED)
    items = [
        ("JAPAN", "BOJ to lift rates to 1.5%, highest since 1995"),
        ("HORMUZ", "Iran says 5 tankers ablaze in strait; unverified"),
        ("GAMBIA", "Vote count under way; Barrow seeks third term"),
        ("CHINA", "State Council probes Fujian tunnel fire, 26 dead"),
    ]
    col_x = [M + 108, 556]
    for i, (place, txt) in enumerate(items):
        cx = col_x[i % 2]
        cy = sy + 7 + (i // 2) * 20
        p.text((cx, cy), place, font(SANS_B, 12), fill=INK)
        p.text((cx + p.width(place, font(SANS_B, 12)) + 6, cy), txt, font(SANS, 12), fill=(40, 40, 44))

    out = p.img.resize((W, H), Image.LANCZOS)
    out.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    build()
