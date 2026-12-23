#!/usr/bin/env python3
"""A cat secretly running a Christmas bakery at midnight.

Procedural flat illustration, Python standard library only.
Drawn on a 2x supersampled canvas, box-downsampled to 1024x1024,
written as a PNG with zlib/struct.
"""

import math
import os
import struct
import zlib

SIZE = 1024
SS = 2                      # supersampling factor
W = SIZE * SS
H = SIZE * SS

# ---- palette -------------------------------------------------------------
INK = (43, 30, 38)
WALL_TOP = (38, 52, 74)
WALL_BOT = (64, 62, 88)
FLOOR = (92, 58, 40)
WOOD_D = (110, 66, 38)
WOOD = (150, 94, 52)
WOOD_L = (196, 138, 84)
CREAM = (252, 240, 214)
WHITE = (255, 252, 244)
CAT = (238, 140, 52)
CAT_D = (196, 96, 34)
CAT_L = (252, 196, 128)
PINK = (244, 130, 140)
RED = (196, 44, 52)
RED_D = (150, 32, 44)
GREEN = (42, 116, 70)
GREEN_D = (28, 84, 52)
GREEN_L = (84, 160, 96)
GOLD = (246, 190, 74)
GINGER = (168, 102, 52)
GINGER_D = (128, 74, 38)
SKY = (22, 34, 66)
SKY_L = (44, 62, 104)
MOON = (250, 238, 196)
BRICK = (150, 74, 58)
BRICK_D = (116, 54, 44)
FIRE = (252, 150, 44)
FIRE_L = (255, 206, 96)
GREY = (150, 150, 162)

FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    " ": ["00000"] * 7,
}


class Canvas:
    def __init__(self):
        self.buf = bytearray(W * H * 3)

    def span(self, y, x0, x1, c):
        if y < 0 or y >= H:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 < x0:
            return
        row = y * W * 3
        seg = bytes(c) * (x1 - x0 + 1)
        self.buf[row + x0 * 3: row + (x1 + 1) * 3] = seg

    def blend_span(self, y, x0, x1, c, a):
        if y < 0 or y >= H:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        row = y * W * 3
        ia = 1.0 - a
        for x in range(x0, x1 + 1):
            i = row + x * 3
            self.buf[i] = int(self.buf[i] * ia + c[0] * a)
            self.buf[i + 1] = int(self.buf[i + 1] * ia + c[1] * a)
            self.buf[i + 2] = int(self.buf[i + 2] * ia + c[2] * a)

    # logical-coordinate shapes (1024 space)
    def rect(self, x, y, w, h, c):
        for yy in range(int(y * SS), int((y + h) * SS)):
            self.span(yy, int(x * SS), int((x + w) * SS) - 1, c)

    def rrect(self, x, y, w, h, r, c):
        self.rect(x + r, y, w - 2 * r, h, c)
        self.rect(x, y + r, w, h - 2 * r, c)
        for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                       (x + r, y + h - r), (x + w - r, y + h - r)):
            self.circle(cx, cy, r, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
            dy = (yy / SS - cy) / ry
            if abs(dy) > 1:
                continue
            dx = rx * math.sqrt(1 - dy * dy)
            self.span(yy, int((cx - dx) * SS), int((cx + dx) * SS), c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def blend_circle(self, cx, cy, r, c, a):
        for yy in range(int((cy - r) * SS), int((cy + r) * SS) + 1):
            dy = (yy / SS - cy) / r
            if abs(dy) > 1:
                continue
            dx = r * math.sqrt(1 - dy * dy)
            self.blend_span(yy, int((cx - dx) * SS), int((cx + dx) * SS), c, a)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
            y = yy / SS
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(yy, int(xs[i] * SS), int(xs[i + 1] * SS), c)

    def line(self, x0, y0, x1, y1, w, c):
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(dist / max(1.0, w * 0.35)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)

    def arc(self, cx, cy, r, a0, a1, w, c, ry=None):
        ry = r if ry is None else ry
        steps = max(8, int(abs(a1 - a0) * r / 6))
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            p = (cx + r * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], w, c)
            prev = p

    def text(self, cx, y, s, scale, c):
        tw = len(s) * 6 * scale - scale
        x = cx - tw / 2
        for ch in s:
            glyph = FONT[ch]
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        self.rect(x + gx * scale, y + gy * scale, scale, scale, c)
            x += 6 * scale


class Rng:
    def __init__(self, seed):
        self.s = seed

    def next(self, lo, hi):
        self.s = (self.s * 1103515245 + 12345) & 0x7FFFFFFF
        return lo + (self.s % 10000) / 10000.0 * (hi - lo)


def gingerbread(cv, cx, cy, s):
    """Little gingerbread person, s = overall height."""
    u = s / 100.0
    cv.line(cx - 26 * u, cy + 6 * u, cx + 26 * u, cy + 6 * u, 17 * u, GINGER)   # arms
    cv.line(cx, cy + 16 * u, cx - 17 * u, cy + 46 * u, 18 * u, GINGER)          # legs
    cv.line(cx, cy + 16 * u, cx + 17 * u, cy + 46 * u, 18 * u, GINGER)
    cv.ellipse(cx, cy + 8 * u, 17 * u, 24 * u, GINGER)                          # body
    cv.circle(cx, cy - 26 * u, 19 * u, GINGER)                                  # head
    cv.circle(cx - 7 * u, cy - 29 * u, 3 * u, WHITE)
    cv.circle(cx + 7 * u, cy - 29 * u, 3 * u, WHITE)
    cv.arc(cx, cy - 24 * u, 8 * u, 0.3, math.pi - 0.3, 3 * u, WHITE)
    cv.circle(cx, cy - 2 * u, 4.5 * u, RED)
    cv.circle(cx, cy + 12 * u, 4.5 * u, GREEN_L)
    cv.circle(cx - 26 * u, cy + 6 * u, 5 * u, WHITE)
    cv.circle(cx + 26 * u, cy + 6 * u, 5 * u, WHITE)


def pie(cv, cx, cy, r):
    cv.ellipse(cx, cy, r, r * 0.42, (196, 150, 96))
    cv.ellipse(cx, cy - r * 0.12, r * 0.82, r * 0.32, (222, 178, 112))
    cv.line(cx - r * 0.6, cy - r * 0.2, cx + r * 0.6, cy - r * 0.05, 5, GINGER_D)
    cv.line(cx - r * 0.6, cy - r * 0.05, cx + r * 0.6, cy - r * 0.2, 5, GINGER_D)
    cv.circle(cx, cy - r * 0.16, r * 0.14, RED)


def stocking(cv, x, y, c):
    cv.rrect(x, y, 34, 58, 8, c)
    cv.ellipse(x + 24, y + 62, 24, 15, c)
    cv.rrect(x - 3, y - 8, 40, 18, 6, WHITE)
    cv.circle(x + 17, y + 30, 6, GOLD)


def draw():
    cv = Canvas()
    rng = Rng(20261223)

    # ---- room: night wall + floor ---------------------------------------
    for yy in range(H):
        t = yy / H
        if yy < 965 * SS:
            c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                      for i in range(3))
        else:
            c = FLOOR
        cv.span(yy, 0, W - 1, c)
    for _ in range(90):  # faint wallpaper stars
        cv.circle(rng.next(10, 1014), rng.next(90, 760), 2.2, (86, 92, 122))
    for x in range(0, 1025, 128):  # floor boards
        cv.line(x, 968, x - 30, 1024, 4, (70, 42, 28))
    cv.ellipse(512, 1012, 330, 42, RED_D)          # rug
    cv.ellipse(512, 1012, 290, 34, (122, 44, 54))
    cv.ellipse(512, 1012, 240, 26, GREEN_D)

    # warm lamplight pool in the middle of the room (many faint steps,
    # so no visible rings)
    for k in range(10):
        cv.blend_circle(512, 520, 580 - k * 52, (255, 196, 110), 0.035)

    # ---- window with moonlit snow (left) ---------------------------------
    cv.rrect(48, 128, 284, 408, 26, WOOD_D)
    cv.rrect(66, 146, 248, 372, 18, SKY)
    for _ in range(46):
        cv.circle(rng.next(80, 300), rng.next(160, 420), rng.next(1.6, 3.2), MOON)
    cv.circle(248, 222, 40, MOON)                  # crescent moon
    cv.circle(268, 208, 36, SKY)
    cv.ellipse(138, 522, 74, 34, (214, 226, 244))   # snow drifts, inside glass
    cv.ellipse(252, 528, 62, 28, (232, 240, 252))
    for tx, th in ((104, 120), (150, 88), (288, 104)):  # pines outside
        for k in range(3):
            wdt = (46 - k * 11)
            top = 500 - th + k * th * 0.26
            cv.poly([(tx - wdt / 2, top + th * 0.34), (tx + wdt / 2, top + th * 0.34),
                     (tx, top)], (24, 58, 58))
    for _ in range(60):                            # falling snow
        cv.circle(rng.next(76, 306), rng.next(156, 500), rng.next(2, 4), WHITE)
    cv.rect(182, 146, 14, 372, WOOD_D)             # panes
    cv.rect(66, 322, 248, 14, WOOD_D)
    cv.rrect(38, 528, 304, 24, 8, WOOD)            # sill
    # CLOSED sign hanging in the window
    cv.line(140, 336, 158, 396, 3, INK)
    cv.line(240, 336, 222, 396, 3, INK)
    cv.rrect(112, 392, 156, 62, 10, CREAM)
    cv.rrect(120, 400, 140, 46, 8, (250, 232, 196))
    cv.text(190, 412, "CLOSED", 3.4, RED_D)

    # ---- clock striking midnight (upper right of cat) --------------------
    cv.circle(806, 208, 66, WOOD_D)
    cv.circle(806, 208, 54, CREAM)
    for k in range(12):
        a = k * math.pi / 6
        cv.circle(806 + 44 * math.sin(a), 208 - 44 * math.cos(a),
                  4 if k % 3 else 6, INK)
    cv.line(806, 208, 806, 168, 8, INK)            # both hands on twelve
    cv.line(806, 208, 818, 172, 6, RED)
    cv.circle(806, 208, 7, RED)

    # ---- brick oven with fire glow (right) -------------------------------
    cv.rect(890, 214, 52, 172, BRICK_D)            # chimney, clear of the clock
    cv.rrect(880, 200, 72, 24, 6, BRICK)
    for sx, sy, sr in ((918, 168, 18), (940, 134, 25), (968, 100, 32)):
        cv.blend_circle(sx, sy, sr, (200, 204, 220), 0.35)   # smoke puffs
    cv.rrect(692, 380, 282, 408, 30, BRICK)
    for row in range(9):                           # brick courses
        y = 412 + row * 44
        cv.line(700, y, 966, y, 4, BRICK_D)
        for bx in range(730 + (row % 2) * 36, 960, 72):
            cv.line(bx, y, bx, y + 40, 4, BRICK_D)
    cv.rrect(676, 362, 314, 30, 10, WOOD_D)        # mantel shelf
    stocking(cv, 716, 404, RED)
    stocking(cv, 880, 404, GREEN)
    for k in range(6):                             # firelight spill, no rings
        cv.blend_circle(833, 620, 220 - k * 30, FIRE, 0.05)
    # arched oven mouth
    cv.poly([(748, 700), (748, 560), (790, 500), (876, 500), (918, 560),
             (918, 700)], (52, 30, 26))
    cv.ellipse(833, 652, 68, 48, FIRE)             # glow low in the mouth
    cv.ellipse(833, 664, 48, 34, FIRE_L)
    gingerbread(cv, 792, 566, 58)                  # a tray of bakes inside,
    pie(cv, 872, 580, 32)                          # silhouetted over the fire
    cv.line(786, 684, 880, 666, 16, WOOD_D)        # logs
    cv.line(792, 664, 874, 688, 14, (84, 50, 30))
    for fx, fh in ((798, 74), (833, 98), (868, 68)):   # flames
        cv.poly([(fx - 21, 684), (fx + 21, 684), (fx + 4, 684 - fh)], FIRE)
        cv.poly([(fx - 11, 684), (fx + 11, 684), (fx + 3, 684 - fh * 0.62)],
                FIRE_L)
    cv.rect(736, 692, 194, 16, INK)                # hearth ledge

    # ---- garland swags with string lights (top) --------------------------
    bulb_cols = [RED, GOLD, GREEN_L, (110, 180, 255), PINK]
    for gx0, gx1 in ((-30, 350), (330, 690), (670, 1054)):
        pts = []
        for i in range(41):
            t = i / 40
            x = gx0 + (gx1 - gx0) * t
            y = 26 + math.sin(t * math.pi) * 78
            pts.append((x, y))
        for i in range(40):
            cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 17, GREEN_D)
        for i in range(0, 41, 2):
            x, y = pts[i]
            cv.circle(x, y + 6, 11, GREEN)
            cv.circle(x + 8, y - 4, 8, GREEN_L)
        for i in range(2, 40, 4):
            x, y = pts[i]
            c = bulb_cols[(i // 4) % len(bulb_cols)]
            cv.blend_circle(x, y + 20, 20, c, 0.30)
            cv.circle(x, y + 20, 8, c)
            cv.circle(x - 2, y + 17, 2.6, WHITE)
        for i in range(4, 40, 8):                  # holly berries
            x, y = pts[i]
            cv.circle(x + 14, y + 12, 5, RED)
            cv.circle(x + 22, y + 18, 5, RED)

    # ---- the cat ----------------------------------------------------------
    # tail curling round the right side at waist height, striped
    tail = [(630, 748), (712, 752), (754, 692), (742, 618), (698, 584)]
    for i in range(len(tail) - 1):
        cv.line(tail[i][0], tail[i][1], tail[i + 1][0], tail[i + 1][1], 42, CAT)
    cv.circle(698, 584, 21, CAT)
    for tx, ty in ((726, 728), (756, 656), (728, 596)):
        cv.arc(tx - 12, ty, 24, -0.9, 0.9, 10, CAT_D)
    # body + apron
    cv.ellipse(512, 694, 176, 196, CAT)
    cv.poly([(428, 552), (596, 552), (648, 812), (376, 812)], WHITE)
    cv.poly([(428, 552), (596, 552), (648, 812), (376, 812)], WHITE)
    cv.line(428, 552, 596, 552, 10, (226, 214, 192))
    cv.rrect(462, 696, 100, 68, 12, (240, 230, 206))     # apron pocket
    cv.circle(498, 722, 13, RED)                         # heart on the pocket
    cv.circle(526, 722, 13, RED)
    cv.poly([(486, 728), (538, 728), (512, 756)], RED)
    gingerbread(cv, 512, 648, 66)                        # emblem on the bib
    cv.poly([(452, 540), (572, 540), (512, 612)], RED)   # neckerchief
    cv.circle(512, 548, 15, RED_D)
    # left arm holding a tray of gingerbread out to the side
    cv.line(402, 618, 300, 672, 60, CAT)
    cv.arc(352, 644, 30, 2.4, 4.4, 12, CAT_D)
    cv.circle(298, 676, 27, CAT)                         # paw under the tray
    cv.ellipse(238, 648, 128, 24, (176, 182, 196))       # tray
    cv.ellipse(238, 642, 118, 20, (206, 212, 226))
    gingerbread(cv, 186, 586, 92)
    gingerbread(cv, 272, 592, 80)
    # head
    cv.poly([(386, 344), (322, 188), (492, 258)], CAT)   # ears, out past the hat
    cv.poly([(638, 344), (702, 188), (532, 258)], CAT)
    cv.poly([(388, 312), (352, 222), (452, 272)], PINK)
    cv.poly([(636, 312), (672, 222), (572, 272)], PINK)
    cv.circle(512, 392, 158, CAT)
    cv.ellipse(512, 462, 104, 76, CAT_L)                 # muzzle / cheeks
    for sx in (-1, 1):                                   # cheek stripes
        for k in range(3):
            cv.line(512 + sx * 128, 400 + k * 30, 512 + sx * 152, 392 + k * 30,
                     10, CAT_D)
    cv.ellipse(412, 448, 30, 17, PINK)                   # blush
    cv.ellipse(612, 448, 30, 17, PINK)
    # chef hat, slightly too big
    cv.circle(436, 226, 64, WHITE)
    cv.circle(512, 192, 80, WHITE)
    cv.circle(588, 226, 64, WHITE)
    cv.arc(512, 196, 66, 0.5, 2.2, 12, (222, 226, 238))
    cv.rrect(398, 244, 228, 62, 16, WHITE)
    cv.line(398, 292, 626, 292, 8, (222, 226, 238))
    cv.circle(512, 274, 10, RED)                         # holly on the hat band
    cv.circle(530, 266, 8, RED)
    cv.ellipse(494, 262, 15, 8, GREEN)
    # wide caught-in-the-act eyes, glancing at the viewer
    for ex in (452, 572):
        cv.ellipse(ex, 392, 37, 46, WHITE)
        cv.ellipse(ex - 9, 398, 19, 30, INK)
        cv.circle(ex - 15, 384, 8, WHITE)
        cv.circle(ex - 2, 412, 4, WHITE)
    cv.arc(452, 352, 38, math.pi * 1.18, math.pi * 1.82, 9, CAT_D)  # brows up
    cv.arc(572, 352, 38, math.pi * 1.18, math.pi * 1.82, 9, CAT_D)
    cv.poly([(495, 426), (529, 426), (512, 444)], PINK)  # nose, clear of toe
    for sx in (-1, 1):                                   # whiskers
        for k, dy in enumerate((-10, 6, 22)):
            cv.line(512 + sx * 66, 450 + dy, 512 + sx * 172, 438 + dy * 2.2,
                     4, (255, 244, 220))
    # right arm up, one toe pressed to the lips: shhh
    cv.line(630, 634, 556, 530, 58, CAT)
    cv.arc(600, 584, 28, -0.6, 1.4, 12, CAT_D)
    cv.circle(540, 520, 33, CAT)                         # paw at the chin
    cv.line(512, 514, 512, 464, 34, CAT_D)               # shushing toe, outlined
    cv.line(512, 512, 512, 466, 24, CAT_L)
    cv.ellipse(512, 460, 12, 14, CAT_L)
    # speech bubble
    cv.ellipse(700, 322, 86, 46, WHITE)
    cv.poly([(648, 348), (612, 392), (676, 362)], WHITE)
    cv.text(700, 306, "SHH!", 4.6, RED_D)

    # ---- counter ----------------------------------------------------------
    cv.poly([(26, 792), (998, 792), (972, 840), (52, 840)], WOOD_L)
    cv.line(26, 792, 998, 792, 8, (224, 172, 112))
    cv.rect(52, 840, 920, 128, WOOD)
    for x in range(52, 973, 115):
        cv.line(x, 846, x, 962, 5, WOOD_D)
    cv.rrect(330, 862, 364, 66, 12, CREAM)               # painted sign
    cv.text(512, 884, "MIDNIGHT BAKERY", 3.1, RED_D)
    for _ in range(70):                                  # flour dust
        cv.circle(rng.next(60, 964), rng.next(788, 828), rng.next(2, 5), WHITE)

    # bakes on the counter
    cv.line(150, 792, 150, 748, 12, (176, 182, 196))     # cake stand
    cv.ellipse(150, 748, 84, 15, (206, 212, 226))
    cv.rrect(92, 690, 116, 58, 12, (250, 226, 200))      # layer cake
    cv.rrect(104, 648, 92, 46, 12, PINK)
    for dx in range(-36, 40, 18):
        cv.circle(150 + dx, 692, 11, PINK)
    cv.circle(150, 636, 13, RED)                         # cherry
    cv.line(150, 626, 162, 612, 4, GREEN_D)
    gingerbread(cv, 322, 724, 104)                       # standing guard
    cv.ellipse(330, 786, 62, 13, (206, 212, 226))
    cv.ellipse(648, 772, 66, 30, (120, 160, 196))        # mixing bowl
    cv.ellipse(648, 758, 66, 20, (238, 230, 210))
    cv.line(676, 756, 716, 706, 11, WOOD)                 # spoon
    cv.ellipse(720, 700, 15, 21, WOOD_L)
    pie(cv, 786, 778, 52)
    pie(cv, 872, 784, 42)
    cv.line(428, 816, 556, 802, 30, (232, 196, 148))     # rolling pin
    cv.line(402, 819, 432, 816, 16, WOOD_D)
    cv.line(552, 803, 582, 799, 16, WOOD_D)

    # mouse helper on the counter, also shushing
    mx, my = 934, 742
    cv.arc(mx + 26, my + 26, 34, -1.2, 1.8, 7, PINK)     # tail
    cv.ellipse(mx, my + 18, 30, 36, GREY)
    cv.poly([(mx - 20, my - 2), (mx + 20, my - 2), (mx + 26, my + 48),
             (mx - 26, my + 48)], WHITE)                 # mini apron
    cv.circle(mx, my - 26, 27, GREY)
    cv.circle(mx - 22, my - 48, 15, GREY)
    cv.circle(mx + 22, my - 48, 15, GREY)
    cv.circle(mx - 22, my - 48, 8, PINK)
    cv.circle(mx + 22, my - 48, 8, PINK)
    cv.circle(mx - 9, my - 28, 4.5, INK)
    cv.circle(mx + 9, my - 28, 4.5, INK)
    cv.circle(mx, my - 16, 5, PINK)
    cv.line(mx - 26, my + 14, mx - 6, my - 8, 13, GREY)  # paw to lips
    cv.circle(mx - 4, my - 10, 9, GREY)

    # flour sack slumped by the counter + paw prints in spilled flour
    cv.rrect(40, 862, 118, 128, 20, (216, 192, 152))
    cv.rrect(52, 848, 94, 34, 12, (196, 170, 128))
    cv.ellipse(99, 856, 40, 12, WHITE)
    cv.line(99, 910, 99, 962, 6, GINGER_D)                # wheat mark
    for k in range(3):
        cv.line(99, 922 + k * 14, 78, 906 + k * 14, 6, GINGER_D)
        cv.line(99, 922 + k * 14, 120, 906 + k * 14, 6, GINGER_D)
    cv.ellipse(196, 986, 84, 16, WHITE)
    for px, py in ((238, 980), (292, 992), (348, 980)):
        cv.ellipse(px, py, 13, 10, (232, 224, 206))
        for dx in (-12, 0, 12):
            cv.circle(px + dx, py - 13, 5, (232, 224, 206))

    # steam wisps over the warm bakes: thin S-curves
    for sx, sy in ((786, 726), (648, 710)):
        cv.arc(sx, sy, 11, math.pi * 0.2, math.pi * 1.15, 5, (206, 212, 228))
        cv.arc(sx, sy - 24, 11, math.pi * 1.2, math.pi * 2.15, 5,
               (206, 212, 228))

    # dark picture-frame edge
    for i in range(10):
        c = (30, 22, 30)
        cv.rect(0, i, SIZE, 1, c)
        cv.rect(0, SIZE - 1 - i, SIZE, 1, c)
        cv.rect(i, 0, 1, SIZE, c)
        cv.rect(SIZE - 1 - i, 0, 1, SIZE, c)
    return cv


def encode_png(cv):
    raw = bytearray()
    src = cv.buf
    for y in range(SIZE):
        raw.append(0)
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        for x in range(SIZE):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            raw.append((src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) >> 2)
            raw.append((src[i0 + 1] + src[i0 + 4] + src[i1 + 1] + src[i1 + 4]) >> 2)
            raw.append((src[i0 + 2] + src[i0 + 5] + src[i1 + 2] + src[i1 + 5]) >> 2)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(encode_png(draw()))
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass


if __name__ == "__main__":
    main()
