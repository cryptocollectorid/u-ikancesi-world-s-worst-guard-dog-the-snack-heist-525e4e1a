#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""World's Worst Guard Dog: The Snack Heist.

A single wordless comedy illustration drawn with a tiny pure-stdlib
rasterizer (zlib + struct PNG writer, no PIL). A proud, dopey guard dog
happily helps a smug raccoon raid the kitchen cookie jar.
"""
import math
import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def _set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        x0, x1 = max(0, int(x0)), min(self.w - 1, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h - 1, int(y1))
        row = bytes(c) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.rect(cx - dx, y, cx + dx, y, c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def rrect(self, x0, y0, x1, y1, r, c):
        self.rect(x0 + r, y0, x1 - r, y1, c)
        self.rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, c)

    def polygon(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(nodes[i], y, nodes[i + 1], y, c)

    def line(self, x1, y1, x2, y2, width, c):
        r = width / 2
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
        for s in range(steps + 1):
            t = s / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, c)

    def arc(self, cx, cy, r, a0, a1, width, c):
        steps = max(8, int(abs(a1 - a0) * r / 4))
        prev = None
        for s in range(steps + 1):
            a = a0 + (a1 - a0) * s / steps
            p = (cx + r * math.cos(a), cy + r * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], width, c)
            prev = p

    def curve(self, pts, width, c):
        for i in range(len(pts) - 1):
            self.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], width, c)

    def heart(self, cx, cy, s, c):
        self.circle(cx - s * 0.45, cy - s * 0.25, s * 0.5, c)
        self.circle(cx + s * 0.45, cy - s * 0.25, s * 0.5, c)
        self.polygon([(cx - s * 0.92, cy - s * 0.05), (cx + s * 0.92, cy - s * 0.05),
                      (cx, cy + s * 1.05)], c)

    def save_png(self, path):
        raw = b"".join(b"\x00" + bytes(self.px[y * self.w * 3:(y + 1) * self.w * 3])
                       for y in range(self.h))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9))
               + chunk(b"IEND", b""))
        parent = os.path.dirname(os.path.abspath(path))
        os.makedirs(parent, exist_ok=True)
        with open(path, "wb") as f:
            f.write(png)
        return len(png)


# palette
WALL = (250, 232, 196)
WALL2 = (244, 214, 168)
FLOOR = (196, 138, 92)
FLOOR2 = (178, 120, 76)
CAB = (108, 160, 158)
CAB_D = (84, 134, 132)
COUNTER = (250, 246, 235)
COUNTER_E = (222, 205, 180)
BROWN = (176, 112, 62)
BROWN_D = (128, 76, 40)
TAN = (238, 196, 148)
CREAM = (252, 238, 214)
PINK = (244, 130, 150)
RED = (214, 64, 64)
NAVY = (52, 74, 120)
GOLD = (246, 196, 64)
GRAY = (140, 146, 156)
GRAY_D = (74, 80, 92)
GRAY_L = (214, 218, 224)
COOKIE = (222, 170, 102)
CHIP = (96, 58, 34)
GLASS = (196, 228, 238)
SACK = (168, 128, 84)
SACK_D = (138, 102, 62)
BLACK = (38, 32, 30)
WHITE = (255, 255, 255)


def cookie(cv, cx, cy, r):
    cv.circle(cx, cy, r, COOKIE)
    cv.circle(cx, cy, r, COOKIE)
    for dx, dy in ((-0.4, -0.3), (0.35, -0.45), (0.1, 0.25), (-0.45, 0.4), (0.5, 0.35)):
        cv.circle(cx + dx * r, cy + dy * r, max(3, r * 0.14), CHIP)


def draw():
    cv = Canvas(W, H, WALL)
    # wall tiles hint
    for x in range(0, W, 128):
        cv.rect(x, 0, x + 3, 700, WALL2)
    for y in range(0, 700, 128):
        cv.rect(0, y, W, y + 3, WALL2)
    # floor
    cv.rect(0, 820, W, H, FLOOR)
    for x in range(-200, W, 170):
        cv.line(x, 820, x - 90, H, 5, FLOOR2)
    cv.rect(0, 814, W, 824, FLOOR2)

    # upper cabinets (left) with one door held wide open
    cv.rrect(36, 56, 430, 300, 14, CAB)
    cv.rrect(56, 76, 220, 280, 10, CAB_D)
    cv.rrect(66, 86, 210, 270, 8, CAB)
    cv.circle(196, 178, 10, GOLD)
    # open cabinet interior (right upper)
    cv.rrect(240, 76, 410, 280, 10, (70, 96, 96))
    cookie(cv, 300, 150, 34)
    cookie(cv, 360, 210, 30)
    cv.rrect(262, 226, 392, 244, 6, COUNTER_E)  # shelf
    # open door swung toward viewer-right
    cv.polygon([(410, 76), (540, 130), (540, 330), (410, 280)], CAB)
    cv.polygon([(428, 104), (518, 144), (518, 300), (428, 256)], CAB_D)
    cv.circle(500, 228, 11, GOLD)

    # window right
    cv.rrect(700, 60, 976, 300, 16, WHITE)
    cv.rrect(722, 82, 954, 278, 10, (174, 220, 244))
    cv.circle(888, 140, 36, (252, 214, 90))  # sun
    cv.ellipse(800, 150, 62, 26, WHITE)
    cv.ellipse(850, 132, 46, 22, WHITE)
    cv.rect(830, 82, 846, 278, WHITE)
    cv.rect(722, 172, 954, 188, WHITE)

    # counter: top slab + cabinet front (right 2/3)
    cv.rect(330, 560, W, 1024, CAB)
    for x in (520, 720, 900):
        cv.rect(x, 620, x + 6, 1000, CAB_D)
    for x0 in (356, 546, 746):
        cv.rrect(x0, 640, x0 + 150, 800, 10, CAB_D)
        cv.rrect(x0 + 12, 652, x0 + 138, 788, 8, CAB)
        cv.circle(x0 + 75, 668, 9, GOLD)
    cv.rect(300, 528, W, 566, COUNTER)
    cv.rect(300, 558, W, 572, COUNTER_E)
    # rug
    cv.ellipse(300, 958, 270, 52, (232, 150, 130))
    cv.ellipse(300, 958, 200, 36, (244, 184, 158))

    # ---- cookie jar on counter (right) ----
    cv.rrect(806, 356, 962, 532, 26, GLASS)
    cookie(cv, 858, 470, 42)
    cookie(cv, 918, 492, 38)
    cookie(cv, 888, 420, 36)
    cv.rrect(806, 356, 962, 532, 26, GLASS)  # glass sheen overlay redrawn thin below
    # re-draw cookies faintly through glass + rim
    cookie(cv, 858, 470, 40)
    cookie(cv, 918, 492, 36)
    cv.rect(796, 338, 972, 366, (150, 200, 218))
    cv.rrect(796, 338, 972, 366, 12, (150, 200, 218))
    cv.line(832, 386, 832, 500, 12, WHITE)  # shine
    # lid flipped open, leaning
    cv.ellipse(978, 468, 20, 58, RED)
    cv.ellipse(972, 468, 16, 52, (232, 92, 92))
    cv.circle(978, 468, 11, GOLD)
    cookie(cv, 884, 344, 34)  # cookie poking out of open jar

    # crumbs + spilled cookies on counter
    for cx, cy, r in ((560, 520, 7), (620, 512, 6), (700, 522, 8), (760, 514, 6), (520, 512, 5)):
        cv.circle(cx, cy, r, COOKIE)
    cookie(cv, 742, 512, 24)

    # ---- raccoon on counter, stuffing sack ----
    # striped tail curling up behind
    tail = [(596, 500), (592, 576), (606, 646), (640, 682)]
    cv.curve(tail, 48, GRAY)
    for i, (tx, ty) in enumerate([(592, 576), (606, 646)]):
        cv.circle(tx, ty, 23, GRAY_D if i % 2 == 0 else GRAY_L)
    cv.circle(640, 682, 24, GRAY_D)
    # body
    cv.ellipse(620, 452, 92, 86, GRAY)
    cv.ellipse(632, 478, 58, 58, GRAY_L)  # belly
    # feet on counter
    cv.ellipse(566, 530, 34, 15, GRAY_D)
    cv.ellipse(676, 530, 34, 15, GRAY_D)
    # sack in front of raccoon, cookies poking out
    cv.ellipse(722, 492, 82, 46, SACK)
    cv.polygon([(676, 462), (768, 462), (744, 428), (700, 428)], SACK)
    cv.ellipse(722, 452, 48, 16, SACK_D)
    cookie(cv, 696, 434, 28)
    cookie(cv, 744, 428, 30)
    cookie(cv, 722, 448, 26)
    cv.line(664, 500, 782, 500, 6, SACK_D)
    # arm reaching into jar direction holding a cookie over sack
    cv.line(676, 430, 742, 388, 34, GRAY)
    cv.circle(748, 384, 20, GRAY_D)
    cookie(cv, 762, 366, 30)
    # other arm hugging sack
    cv.line(576, 452, 650, 486, 32, GRAY)
    cv.circle(656, 488, 18, GRAY_D)
    # head
    cv.polygon([(560, 268), (592, 332), (528, 330)], GRAY)   # ear L
    cv.polygon([(680, 268), (712, 330), (648, 332)], GRAY)   # ear R
    cv.polygon([(566, 292), (584, 326), (548, 324)], PINK)
    cv.polygon([(674, 292), (692, 324), (656, 326)], PINK)
    cv.circle(620, 356, 82, GRAY)
    # bulging cheek (full of cookie)
    cv.circle(556, 402, 40, GRAY_L)
    cv.ellipse(620, 402, 62, 46, GRAY_L)  # muzzle area
    # bandit mask
    cv.ellipse(620, 348, 80, 34, GRAY_D)
    cv.polygon([(542, 348), (500, 366), (548, 378)], GRAY_D)
    cv.polygon([(698, 348), (740, 366), (692, 378)], GRAY_D)
    # sly eyes (half-lidded, looking at jar)
    for ex in (588, 652):
        cv.ellipse(ex, 348, 20, 17, WHITE)
        cv.circle(ex + 8, 350, 9, BLACK)
        cv.circle(ex + 11, 346, 3, WHITE)
        cv.line(ex - 20, 334, ex + 20, 330, 9, GRAY_D)  # heavy lid
    # raised smug brows
    cv.line(566, 316, 606, 306, 8, GRAY_D)
    cv.line(634, 306, 674, 316, 8, GRAY_D)
    # nose + smirk with crumb
    cv.ellipse(620, 392, 17, 12, BLACK)
    cv.arc(620, 396, 30, math.radians(15), math.radians(130), 7, BLACK)
    cv.circle(652, 424, 6, COOKIE)
    cv.circle(588, 430, 5, COOKIE)

    # ---- DOG: big, proud, centre-left, welcoming paw raised ----
    # wagging tail + motion arcs (behind body, left)
    cv.curve([(168, 820), (84, 790), (62, 700)], 52, BROWN)
    cv.circle(62, 692, 28, TAN)
    for r in (86, 124):
        cv.arc(168, 780, r, math.radians(160), math.radians(240), 10, BROWN_D)
    # body sitting
    cv.ellipse(330, 742, 168, 196, BROWN)
    cv.ellipse(348, 786, 104, 138, CREAM)  # chest/belly
    # hind paw
    cv.ellipse(196, 922, 66, 34, BROWN)
    cv.ellipse(472, 922, 66, 34, BROWN)
    for px in (168, 200, 444, 476):
        cv.line(px, 902, px, 928, 7, BROWN_D)
    # front leg down (left)
    cv.line(258, 800, 248, 916, 56, BROWN)
    cv.ellipse(248, 926, 44, 26, TAN)
    # raised welcoming paw toward raccoon/counter (right) — "after you!"
    cv.line(430, 700, 540, 596, 58, BROWN)
    cv.circle(556, 584, 42, TAN)
    for dx, dy in ((-26, -22), (0, -34), (26, -22)):
        cv.circle(556 + dx, 584 + dy, 15, TAN)
    cv.ellipse(556, 592, 20, 15, PINK)  # paw pad
    # head
    cv.ellipse(196, 470, 52, 118, BROWN_D)   # floppy ear L
    cv.ellipse(452, 470, 52, 118, BROWN_D)   # floppy ear R
    cv.circle(324, 468, 142, BROWN)
    cv.ellipse(324, 404, 96, 74, (196, 134, 80))  # forehead light
    # guard cap
    cv.ellipse(324, 352, 104, 52, NAVY)
    cv.rect(220, 336, 428, 364, NAVY)
    cv.ellipse(324, 372, 128, 24, (40, 58, 98))    # brim
    cv.circle(324, 330, 20, GOLD)                  # cap badge (no letter)
    cv.circle(324, 330, 11, (252, 222, 120))
    # snout
    cv.ellipse(324, 536, 88, 62, TAN)
    cv.ellipse(324, 506, 34, 24, BLACK)            # nose
    cv.ellipse(312, 498, 12, 8, (110, 100, 100))
    # huge happy open mouth + tongue lolling
    cv.ellipse(324, 566, 52, 34, (120, 52, 52))
    cv.ellipse(356, 606, 30, 46, PINK)             # tongue
    cv.line(356, 578, 356, 636, 6, (222, 96, 122))
    cv.arc(324, 540, 58, math.radians(20), math.radians(160), 9, BLACK)
    # rosy cheeks
    cv.circle(222, 536, 26, (244, 170, 150))
    cv.circle(426, 536, 26, (244, 170, 150))
    # sparkling proud eyes looking up at raccoon
    for ex in (262, 386):
        cv.ellipse(ex, 452, 30, 36, WHITE)
        cv.circle(ex + 10, 442, 16, BLACK)
        cv.circle(ex + 16, 434, 6, WHITE)
        cv.circle(ex + 4, 452, 3, WHITE)
    # raised delighted brows
    cv.arc(262, 420, 34, math.radians(200), math.radians(320), 10, BROWN_D)
    cv.arc(386, 420, 34, math.radians(220), math.radians(340), 10, BROWN_D)
    # collar + gold tag
    cv.arc(324, 586, 118, math.radians(35), math.radians(145), 30, RED)
    cv.circle(324, 706, 24, GOLD)
    cv.circle(324, 706, 14, (252, 222, 120))

    # hearts floating from dog toward raccoon
    cv.heart(520, 430, 30, RED)
    cv.heart(470, 340, 22, PINK)
    cv.heart(560, 500, 18, PINK)
    # sparkles near jar
    for sx, sy in ((790, 280), (972, 300), (760, 470)):
        cv.line(sx - 18, sy, sx + 18, sy, 7, GOLD)
        cv.line(sx, sy - 18, sx, sy + 18, 7, GOLD)
    # fallen cookie + crumbs on floor
    cookie(cv, 92, 962, 30)
    cookie(cv, 560, 972, 24)
    for cx, cy in ((150, 920), (520, 940), (610, 936)):
        cv.circle(cx, cy, 7, COOKIE)
    return cv


def main():
    out = os.environ.get("ENTRY_OUTPUT_PATH", "/output/entry.png")
    size = draw().save_png(out)
    assert size <= 1024 * 1024, f"entry too large: {size} bytes"
    print(f"wrote {out} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
