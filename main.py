#!/usr/bin/env python3
"""Saturday 5 December 2026 - The World in One Day.

Draws a one-page newspaper front page (1024x1024 PNG) summing up the
world news of Saturday 5 December 2026. 28 stories, every one first
reported on that day. Python 3.13 standard library only: no Pillow,
no network, no fonts from disk. The typeface is a hand-built
single-stroke vector font; the PNG encoder is pure Python (zlib).
Deterministic: the same input always produces the same bytes.

Writes exactly one file: $MAKEFUN_OUTPUT_DIR/entry.png
"""
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
CREAM = (247, 241, 222)
PAPER = (252, 249, 238)
NAVY = (18, 28, 52)
INK = (28, 30, 34)
RED = (172, 32, 28)
BLUE = (38, 84, 138)
GOLD = (176, 132, 40)
GREY = (112, 108, 96)
LIGHT = (226, 218, 196)
GREEN = (46, 110, 68)
SKY = (158, 196, 222)
SUN = (232, 178, 44)

# ------------------------------------------------------- hand-built font
# Glyphs live on a 6 x 8 cell (x 0..5, y 0..7, y grows down). Each glyph
# is a list of strokes; a stroke is (x0, y0, x1, y1). Half units allowed.
# Only capitals are drawn (all copy is set in caps); lowercase maps up.
FONT = {
    "A": [(0, 7, 2.5, 0), (2.5, 0, 5, 7), (1.2, 4.5, 3.8, 4.5)],
    "B": [(0, 0, 0, 7), (0, 0, 3, 0), (3, 0, 4, 1), (4, 1, 3, 2.5),
          (3, 2.5, 0, 2.5), (0, 2.5, 3.5, 2.5), (3.5, 2.5, 4.5, 4),
          (4.5, 4, 4, 6), (4, 6, 3, 7), (3, 7, 0, 7)],
    "C": [(4, 1, 3, 0), (3, 0, 1, 0), (1, 0, 0, 1), (0, 1, 0, 6),
          (0, 6, 1, 7), (1, 7, 3, 7), (3, 7, 4, 6)],
    "D": [(0, 0, 0, 7), (0, 0, 3, 0), (3, 0, 4.5, 1.5), (4.5, 1.5, 4.5, 5.5),
          (4.5, 5.5, 3, 7), (3, 7, 0, 7)],
    "E": [(0, 0, 0, 7), (0, 0, 4, 0), (0, 3.5, 3.5, 3.5), (0, 7, 4, 7)],
    "F": [(0, 0, 0, 7), (0, 0, 4, 0), (0, 3.5, 3.5, 3.5)],
    "G": [(4, 1, 3, 0), (3, 0, 1, 0), (1, 0, 0, 1), (0, 1, 0, 6),
          (0, 6, 1, 7), (1, 7, 3, 7), (3, 7, 4, 6), (4, 6, 4, 4), (4, 4, 2, 4)],
    "H": [(0, 0, 0, 7), (5, 0, 5, 7), (0, 3.5, 5, 3.5)],
    "I": [(1, 0, 4, 0), (2.5, 0, 2.5, 7), (1, 7, 4, 7)],
    "J": [(1, 0, 4, 0), (3, 0, 3, 6), (3, 6, 2, 7), (2, 7, 0.5, 7), (0.5, 7, 0, 6)],
    "K": [(0, 0, 0, 7), (4.5, 0, 0.5, 3.5), (1.8, 4.2, 4.5, 7)],
    "L": [(0, 0, 0, 7), (0, 7, 4.5, 7)],
    "M": [(0, 7, 0, 0), (0, 0, 2.5, 4), (2.5, 4, 5, 0), (5, 0, 5, 7)],
    "N": [(0, 7, 0, 0), (0, 0, 5, 7), (5, 7, 5, 0)],
    "O": [(1, 0, 4, 0), (4, 0, 5, 1), (5, 1, 5, 6), (5, 6, 4, 7),
          (4, 7, 1, 7), (1, 7, 0, 6), (0, 6, 0, 1), (0, 1, 1, 0)],
    "P": [(0, 0, 0, 7), (0, 0, 3.5, 0), (3.5, 0, 4.5, 1), (4.5, 1, 4, 2.5),
          (4, 2.5, 3, 3.5), (3, 3.5, 0, 3.5)],
    "Q": [(1, 0, 4, 0), (4, 0, 5, 1), (5, 1, 5, 6), (5, 6, 4, 7),
          (4, 7, 1, 7), (1, 7, 0, 6), (0, 6, 0, 1), (0, 1, 1, 0),
          (3, 5, 5, 7)],
    "R": [(0, 0, 0, 7), (0, 0, 3.5, 0), (3.5, 0, 4.5, 1), (4.5, 1, 4, 2.5),
          (4, 2.5, 3, 3.5), (3, 3.5, 0, 3.5), (2, 3.5, 4.5, 7)],
    "S": [(4, 1, 3, 0), (3, 0, 1, 0), (1, 0, 0, 1), (0, 1, 0, 2.5),
          (0, 2.5, 1, 3.5), (1, 3.5, 3, 3.5), (3, 3.5, 4, 4.5),
          (4, 4.5, 4, 6), (4, 6, 3, 7), (3, 7, 1, 7), (1, 7, 0, 6)],
    "T": [(0, 0, 5, 0), (2.5, 0, 2.5, 7)],
    "U": [(0, 0, 0, 6), (0, 6, 1, 7), (1, 7, 4, 7), (4, 7, 5, 6), (5, 6, 5, 0)],
    "V": [(0, 0, 2.5, 7), (2.5, 7, 5, 0)],
    "W": [(0, 0, 1, 7), (1, 7, 2.5, 2.5), (2.5, 2.5, 4, 7), (4, 7, 5, 0)],
    "X": [(0, 0, 5, 7), (5, 0, 0, 7)],
    "Y": [(0, 0, 2.5, 3.5), (2.5, 3.5, 5, 0), (2.5, 3.5, 2.5, 7)],
    "Z": [(0, 0, 5, 0), (5, 0, 0, 7), (0, 7, 5, 7)],
    "0": [(1, 0, 4, 0), (4, 0, 5, 1), (5, 1, 5, 6), (5, 6, 4, 7),
          (4, 7, 1, 7), (1, 7, 0, 6), (0, 6, 0, 1), (0, 1, 1, 0),
          (1, 2, 4, 5)],
    "1": [(1, 1, 2.5, 0), (2.5, 0, 2.5, 7), (0.5, 7, 4, 7)],
    "2": [(0, 1, 1, 0), (1, 0, 3, 0), (3, 0, 4, 1), (4, 1, 4, 3),
          (4, 3, 0, 7), (0, 7, 5, 7)],
    "3": [(0, 1, 1, 0), (1, 0, 3.5, 0), (3.5, 0, 4.5, 1.5), (4.5, 1.5, 4.5, 3),
          (4.5, 3, 3, 3.5), (3, 3.5, 4.5, 4), (4.5, 4, 4.5, 6),
          (4.5, 6, 3.5, 7), (3.5, 7, 1, 7), (1, 7, 0, 6)],
    "4": [(0, 0, 0, 3.5), (0, 3.5, 4.5, 3.5), (3, 0, 3, 7)],
    "5": [(4.5, 0, 0, 0), (0, 0, 0, 3.5), (0, 3.5, 3, 3.5),
          (3, 3.5, 4.5, 4.5), (4.5, 4.5, 4.5, 6), (4.5, 6, 3, 7),
          (3, 7, 1, 7), (1, 7, 0, 6)],
    "6": [(4, 1, 3, 0), (3, 0, 1, 0), (1, 0, 0, 1), (0, 1, 0, 7),
          (0, 7, 1, 7), (1, 7, 3.5, 7), (3.5, 7, 4.5, 6), (4.5, 6, 4.5, 4),
          (4.5, 4, 3, 3.5), (3, 3.5, 1, 3.5), (1, 3.5, 0, 4.5)],
    "7": [(0, 0, 5, 0), (5, 0, 2, 7)],
    "8": [(1, 0, 4, 0), (4, 0, 5, 1), (5, 1, 5, 6), (5, 6, 4, 7),
          (4, 7, 1, 7), (1, 7, 0, 6), (0, 6, 0, 1), (0, 1, 1, 0),
          (0, 3.5, 5, 3.5)],
    "9": [(1, 7, 2, 8), (2, 8, 4, 8), (4, 8, 5, 7), (5, 7, 5, 0),
          (5, 0, 4, 0), (4, 0, 1, 0), (1, 0, 0, 1), (0, 1, 0, 3.5),
          (0, 3.5, 1, 4), (1, 4, 3, 4), (3, 4, 4, 3.5)],
    ".": [(2, 6.2, 3, 6.2), (2, 6.2, 2, 7), (2, 7, 3, 7), (3, 7, 3, 6.2)],
    ",": [(2, 6, 3, 6), (2, 6, 2, 7), (2, 7, 1.2, 8)],
    ":": [(2, 2, 3, 2), (2, 2, 2, 3), (2, 3, 3, 3), (3, 3, 3, 2),
          (2, 5.5, 3, 5.5), (2, 5.5, 2, 6.5), (2, 6.5, 3, 6.5), (3, 6.5, 3, 5.5)],
    ";": [(2, 2, 3, 2), (2, 2, 2, 3), (2, 3, 3, 3), (3, 3, 3, 2),
          (2, 5.5, 3, 5.5), (2, 5.5, 2, 6.5), (2, 6.5, 1.2, 8)],
    "-": [(0.5, 3.5, 4.5, 3.5)],
    "'": [(2, 0, 2.5, 0), (2, 0, 2, 2), (2, 2, 2.5, 2), (2.5, 2, 2.5, 0)],
    '"': [(1, 0, 1.5, 0), (1, 0, 1, 2), (1, 2, 1.5, 2), (1.5, 2, 1.5, 0),
          (3.5, 0, 4, 0), (3.5, 0, 3.5, 2), (3.5, 2, 4, 2), (4, 2, 4, 0)],
    "(": [(3, 0, 1.5, 2), (1.5, 2, 1.5, 5), (1.5, 5, 3, 7)],
    ")": [(2, 0, 3.5, 2), (3.5, 2, 3.5, 5), (3.5, 5, 2, 7)],
    "/": [(4, 7, 1, 0)],
    "&": [(4, 1, 3, 0), (3, 0, 1.5, 0.5), (1.5, 0.5, 1, 2), (1, 2, 2.5, 3.5),
          (2.5, 3.5, 4, 5), (4, 5, 4.5, 6.5), (4.5, 6.5, 3, 7), (3, 7, 1, 7),
          (1, 7, 0, 6), (0, 6, 1, 5), (1, 5, 2.5, 3.5)],
    "%": [(4, 0, 1, 7), (0.5, 0.5, 2, 0.5), (2, 0.5, 2, 2), (2, 2, 0.5, 2),
          (0.5, 2, 0.5, 0.5), (3, 5, 4.5, 5), (4.5, 5, 4.5, 6.5),
          (4.5, 6.5, 3, 6.5), (3, 6.5, 3, 5)],
    "°": [(1.5, 0, 3.5, 0), (3.5, 0, 3.5, 2), (3.5, 2, 1.5, 2), (1.5, 2, 1.5, 0)],
    "+": [(2.5, 1, 2.5, 6), (0, 3.5, 5, 3.5)],
    "=": [(0, 2.5, 5, 2.5), (0, 4.5, 5, 4.5)],
    "?": [(1, 1, 2, 0), (2, 0, 4, 0), (4, 0, 4.5, 1), (4.5, 1, 4, 2),
          (4, 2, 3, 3.5), (3, 3.5, 2.5, 4.5), (2.5, 4.5, 2.5, 5.2),
          (2, 6.2, 3, 6.2), (2, 6.2, 2, 7), (2, 7, 3, 7), (3, 7, 3, 6.2)],
    "!": [(2.5, 0, 2.5, 5), (2, 6.2, 3, 6.2), (2, 6.2, 2, 7),
          (2, 7, 3, 7), (3, 7, 3, 6.2)],
    "$": [(4, 1, 3, 0), (3, 0, 1, 0), (1, 0, 0, 1), (0, 1, 0, 2.5),
          (0, 2.5, 1, 3.5), (1, 3.5, 3, 3.5), (3, 3.5, 4, 4.5),
          (4, 4.5, 4, 6), (4, 6, 3, 7), (3, 7, 1, 7), (1, 7, 0, 6),
          (2.5, -0.5, 2.5, 7.5)],
    "*": [(2.5, 0.5, 2.5, 6.5), (0.5, 2, 4.5, 5), (4.5, 2, 0.5, 5)],
    "#": [(1.5, 0, 1.5, 7), (3.5, 0, 3.5, 7), (0, 2.5, 5, 2.5), (0, 4.5, 5, 4.5)],
    " ": [],
}
# advance width in cell units (6 = normal, 3 = narrow punctuation)
ADV = {c: 3 for c in ".,:;!'\"()"}
ADV.update({c: 6 for c in FONT if c not in ADV})
ADV[" "] = 4
ADV["-"] = 4


def char_w(ch, s):
    return ADV.get(ch, 6) * s


def text_w(txt, s):
    return sum(char_w(c, s) for c in txt.upper())


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def put(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(col)

    def rect(self, x, y, w, h, col):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(col) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def disc(self, cx, cy, r, col):
        r = int(r)
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r + r:
                    self.put(xx, yy, col)

    def line(self, x0, y0, x1, y1, w, col):
        """Thick line: Bresenham walk stamping discs."""
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        r = max(0, (w - 1) // 2)
        while True:
            self.disc(x0, y0, r, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def poly(self, pts, col, close=True):
        seq = list(pts) + ([pts[0]] if close and len(pts) > 1 else [])
        for a, b in zip(seq, seq[1:]):
            self.line(a[0], a[1], b[0], b[1], 1, col)

    def fill_circle(self, cx, cy, r, col):
        self.disc(cx, cy, r, col)

    def ring(self, cx, cy, r, col, w=1):
        for a in range(0, 360, 2):
            import math
            x = cx + int(r * math.cos(math.radians(a)))
            y = cy + int(r * math.sin(math.radians(a)))
            self.disc(x, y, w, col)

    # ------------------------------------------------------------ text
    def glyph(self, ch, x, y, s, w, col):
        ch = ch.upper()
        for (ax, ay, bx, by) in FONT.get(ch, []):
            self.line(x + ax * s, y + ay * s, x + bx * s, y + by * s, w, col)

    def text(self, txt, x, y, s, w, col, align="l"):
        txt = txt.upper()
        total = text_w(txt, s)
        if align == "c":
            x -= total // 2
        elif align == "r":
            x -= total
        cx = x
        for ch in txt:
            self.glyph(ch, cx, y, s, w, col)
            cx += char_w(ch, s)
        return total

    def wrap(self, txt, s, maxw):
        """Greedy word wrap; returns list of lines (already uppercased)."""
        words = txt.upper().split(" ")
        lines, cur = [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if text_w(trial, s) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, txt, x, y, s, w, col, maxw, leading):
        lines = self.wrap(txt, s, maxw)
        for i, ln in enumerate(lines):
            self.text(ln, x, y + i * leading, s, w, col)
        return y + len(lines) * leading


# -------------------------------------------------------------- PNG writer
def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", comp) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------- map of world
# Coarse land mask, equirectangular: 96 columns (lon -180..180),
# 30 rows (lat 75..-55). Each entry: row -> list of (col0, col1) spans.
LAND = {
    0: [(8, 30), (62, 95)], 1: [(4, 32), (60, 95)], 2: [(3, 33), (58, 95)],
    3: [(5, 33), (46, 58), (58, 94)], 4: [(6, 31), (45, 58), (57, 93)],
    5: [(7, 30), (44, 57), (56, 92)], 6: [(8, 29), (45, 56), (55, 91)],
    7: [(10, 28), (46, 55), (54, 89)], 8: [(11, 27), (47, 54), (55, 87)],
    9: [(12, 25), (48, 53), (56, 85)], 10: [(13, 24), (50, 52), (57, 83)],
    11: [(14, 23), (51, 60), (62, 81)], 12: [(15, 22), (50, 61), (64, 79)],
    13: [(16, 22), (49, 62), (66, 77)], 14: [(18, 23), (48, 62), (68, 76)],
    15: [(20, 25), (28, 34), (47, 61), (70, 75)],
    16: [(27, 35), (46, 60), (71, 74)], 17: [(27, 36), (46, 59)],
    18: [(28, 37), (47, 58)], 19: [(29, 37), (48, 57), (79, 87)],
    20: [(30, 37), (49, 56), (78, 89)], 21: [(31, 36), (50, 55), (78, 89)],
    22: [(31, 35), (51, 54), (79, 88)], 23: [(32, 34), (52, 54), (80, 87)],
    24: [(32, 34), (80, 86)], 25: [(33, 34), (81, 85)],
    26: [(81, 84)], 27: [(82, 83)], 28: [(33, 34)], 29: [(33, 33)],
}

# (name, lon, lat, pin number) for the 13 mapped places
PINS = [
    ("FORT HOOD", -97.8, 31.1, 1), ("BANJUL", -16.6, 13.5, 2),
    ("SYDNEY", 151.2, -33.9, 3), ("DOHA", 51.5, 25.3, 4),
    ("GUANARE", -69.7, 9.0, 5), ("GENEVA", 6.1, 46.2, 6),
    ("KAOHSIUNG", 120.3, 22.6, 7), ("HONG KONG", 114.2, 22.3, 8),
    ("MANILA", 121.0, 14.6, 9), ("SEOUL", 127.0, 37.5, 10),
    ("GULMARG", 74.4, 34.0, 11), ("BANGKOK", 100.5, 13.8, 12),
    ("PARIS", 2.35, 48.85, 13),
]
# hand nudges so the East-Asia cluster does not collide (dx, dy in px)
NUDGE = {7: (0, -8), 8: (-14, 8), 9: (12, 12), 10: (10, -8), 6: (8, 8), 13: (-12, -6)}


def draw_map(cv, x0, y0, x1, y1):
    """Dotted world map inside the box; returns pin pixel positions."""
    cv.rect(x0, y0, x1 - x0, y1 - y0, PAPER)
    cv.rect(x0, y0, x1 - x0, 1, NAVY)
    cv.rect(x0, y1 - 1, x1 - x0, 1, NAVY)
    mw, mh = x1 - x0, y1 - y0
    for row, spans in LAND.items():
        for (c0, c1) in spans:
            for c in range(c0, c1 + 1):
                dx = x0 + int((c + 0.5) / 96 * mw)
                dy = y0 + int((row + 0.5) / 30 * mh)
                cv.rect(dx, dy, 3, 2, (150, 148, 132))
    out = {}
    for (name, lon, lat, num) in PINS:
        px = x0 + int((lon + 180) / 360 * mw)
        py = y0 + int((75 - lat) / 130 * mh)
        dx, dy = NUDGE.get(num, (0, 0))
        px, py = px + dx, py + dy
        out[num] = (px, py)
        cv.fill_circle(px, py, 8, RED)
        cv.ring(px, py, 8, NAVY, 1)
        # pin number in white, centred (digits are 6 units wide)
        s = 1.0
        tw = text_w(str(num), s)
        cv.text(str(num), px - tw // 2, py - 4, s, 1, PAPER)
    return out


# ------------------------------------------------------------------- scenes
# Every scene is drawn inside a box (x, y, w, h) with simple literal
# geometry: wall, rifles and flag; drum and marble; beach and sun; etc.

def scene_fort_hood(cv, x, y, w, h):
    cv.rect(x, y, w, h, (214, 200, 168))
    gy = y + int(h * 0.78)
    cv.rect(x, gy, w, h - int(h * 0.78), (120, 104, 78))   # ground
    cv.rect(x, y, w, 8, NAVY)                             # wall top
    for i in range(5):                                     # five rifles
        rx = x + 22 + i * (w - 96) // 4
        cv.line(rx, y + 12, rx + 5, gy - 6, 3, INK)
        cv.line(rx - 4, y + 20, rx + 9, y + 20, 2, INK)
    fx = x + w - 46
    cv.rect(fx, y + 10, 30, 18, (178, 32, 28))             # flag block
    cv.rect(fx, y + 10, 30, 2, PAPER)
    cv.rect(fx, y + 15, 30, 2, PAPER)
    cv.rect(fx, y + 20, 30, 2, PAPER)
    cv.rect(fx, y + 10, 12, 10, NAVY)
    cv.line(fx, y + 28, fx, gy, 2, INK)


def scene_banjul(cv, x, y, w, h):
    cv.rect(x, y, w, h, (232, 214, 170))
    cv.rect(x, y + h - 22, w, 22, (150, 122, 80))
    for i, col in enumerate([(178, 32, 28), (38, 84, 138), (46, 110, 68)]):
        dx = x + 34 + i * (w - 68) // 2 - 14
        cv.rect(dx, y + 30, 28, h - 52, col)              # drum
        cv.rect(dx - 2, y + 26, 32, 8, (60, 48, 32))      # drum lid
        cv.rect(dx + 12, y + 8, 4, 20, (120, 104, 78))    # pipe
        cv.fill_circle(dx + 14, y + 6, 5, (240, 240, 235))  # marble
        cv.line(dx + 14, y + 14, dx + 14, y + 26, 1, INK)
    cv.fill_circle(x + w - 26, y + 16, 7, SUN)             # sun
    cv.line(x + 10, y + h - 12, x + w - 10, y + h - 12, 1, (90, 70, 44))


def scene_sydney(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.fill_circle(x + w - 34, y + 22, 16, SUN)            # sun
    cv.rect(x, y + h - 34, w, 34, (38, 110, 150))         # sea
    for i in range(4):                                     # waves
        wx = x + 8 + i * (w // 4)
        cv.line(wx, y + h - 22, wx + 18, y + h - 28, 2, PAPER)
        cv.line(wx + 4, y + h - 12, wx + 22, y + h - 18, 2, PAPER)
    cv.rect(x + 14, y + h - 58, w - 28, 8, (232, 214, 170))  # sand
    # thermometer dropping: red column falling
    cv.rect(x + 18, y + 14, 10, h - 78, PAPER)
    cv.rect(x + 20, y + 16, 6, 18, RED)
    cv.fill_circle(x + 23, y + h - 62, 8, RED)
    cv.text("41 TO 27", x + 34, y + 18, 1.4, 2, NAVY)


def scene_doha(cv, x, y, w, h):
    cv.rect(x, y, w, h, (214, 226, 236))
    cv.rect(x + 10, y + 12, 40, 30, PAPER)                 # phone
    cv.rect(x + 10, y + 12, 40, 30, NAVY)
    cv.rect(x + 13, y + 15, 34, 24, PAPER)
    cv.line(x + 20, y + 22, x + 42, y + 32, 2, RED)
    cv.line(x + 20, y + 32, x + 42, y + 22, 2, RED)
    cv.line(x + 60, y + 40, x + w - 14, y + 14, 2, NAVY)   # call arc
    cv.fill_circle(x + w - 16, y + 14, 5, RED)
    for i in range(3):                                     # skyline
        bx = x + 14 + i * 26
        cv.rect(bx, y + h - 34 - i * 8, 18, 34 + i * 8, NAVY)
    cv.rect(x, y + h - 10, w, 10, GOLD)


def scene_guanare(cv, x, y, w, h):
    cv.rect(x, y, w, h, (238, 228, 196))
    # church with dome
    cv.rect(x + w // 2 - 26, y + 26, 52, h - 44, PAPER)
    cv.fill_circle(x + w // 2, y + 26, 16, GOLD)
    cv.line(x + w // 2, y + 6, x + w // 2, y + 12, 2, GOLD)
    cv.line(x + w // 2 - 5, y + 9, x + w // 2 + 5, y + 9, 2, GOLD)
    cv.rect(x + w // 2 - 6, y + h - 34, 12, 16, NAVY)      # door
    for i in range(5):                                     # pilgrims
        px = x + 12 + i * (w - 24) // 4
        cv.fill_circle(px, y + h - 26, 4, INK)
        cv.line(px, y + h - 22, px, y + h - 10, 2, INK)
    cv.rect(x, y + h - 8, w, 8, GREEN)


def scene_geneva(cv, x, y, w, h):
    cv.rect(x, y, w, h, (232, 224, 200))
    for r in range(4):                                     # board
        for c in range(4):
            col = PAPER if (r + c) % 2 == 0 else NAVY
            cv.rect(x + 14 + c * 22, y + 12 + r * 22, 22, 22, col)
    cv.fill_circle(x + 25, y + 23, 7, RED)                 # pieces
    cv.fill_circle(x + 69, y + 67, 7, INK)
    cv.fill_circle(x + 91, y + 45, 7, GOLD)
    cv.text("5.5-3.5", x + w - 92, y + h - 22, 1.4, 2, NAVY)


def scene_kaohsiung(cv, x, y, w, h):
    cv.rect(x, y, w, h, (30, 30, 44))
    cv.fill_circle(x + w // 2, y + 16, 10, GOLD)           # spotlight
    for i in range(3):                                     # stage beams
        bx = x + 20 + i * (w - 40) // 2
        cv.line(bx, y + 10, bx - 8, y + h - 20, 2, (232, 178, 44))
    cv.rect(x + 10, y + h - 22, w - 20, 10, (120, 40, 60))  # stage
    for i in range(3):                                     # performers
        px = x + 30 + i * (w - 60) // 2
        cv.fill_circle(px, y + h - 38, 5, PAPER)
        cv.line(px, y + h - 33, px, y + h - 22, 2, PAPER)


def scene_hongkong(cv, x, y, w, h):
    cv.rect(x, y, w, h, (22, 34, 58))
    cv.rect(x + 8, y + h - 26, w - 16, 26, (120, 40, 60))   # stadium bowl
    for i in range(6):                                     # crowd dots
        cv.fill_circle(x + 16 + i * 16, y + h - 34, 3, PAPER)
    for i in range(3):                                     # light towers
        tx = x + 20 + i * (w - 40) // 2
        cv.line(tx, y + 8, tx, y + h - 30, 2, (200, 200, 190))
        cv.fill_circle(tx, y + 8, 5, SUN)
    cv.line(x + 8, y + h - 26, x + w - 8, y + h - 26, 2, PAPER)


def scene_manila(cv, x, y, w, h):
    cv.rect(x, y, w, h, (240, 214, 228))
    cv.rect(x + 12, y + 14, w - 24, 26, (176, 32, 88))     # banner
    cv.text("FINAL", x + w // 2 - 20, y + 20, 1.4, 2, PAPER)
    for i in range(4):                                     # confetti
        cv.rect(x + 16 + i * 22, y + 48 + (i % 2) * 8, 6, 6,
                (232, 178, 44) if i % 2 else (38, 84, 138))
    for i in range(3):                                     # singers
        px = x + 28 + i * (w - 56) // 2
        cv.fill_circle(px, y + h - 30, 5, INK)
        cv.line(px, y + h - 25, px, y + h - 12, 2, INK)


def scene_seoul(cv, x, y, w, h):
    cv.rect(x, y, w, h, (40, 110, 60))
    cv.rect(x + 10, y + h - 30, w - 20, 30, (30, 90, 50))   # pitch
    for i in range(5):                                     # stripes
        cv.line(x + 10 + i * (w - 20) // 5, y + h - 30,
                x + 10 + i * (w - 20) // 5 + 12, y + h - 6, 1, (70, 150, 90))
    cv.fill_circle(x + w // 2, y + h - 44, 8, PAPER)       # ball
    cv.line(x + w // 2 - 12, y + h - 44, x + w // 2 + 12, y + h - 44, 1, INK)
    cv.line(x + w // 2, y + h - 56, x + w // 2, y + h - 32, 1, INK)
    cv.rect(x + w - 34, y + 10, 26, 18, PAPER)             # scoreboard
    cv.text("VS", x + w - 29, y + 14, 1.0, 1, INK)


def scene_gulmarg(cv, x, y, w, h):
    cv.rect(x, y, w, h, (226, 236, 244))
    cv.poly([(x, y + h - 20), (x + w // 3, y + 16), (x + 2 * w // 3, y + h - 20)],
            (158, 178, 198))
    cv.poly([(x + w // 3, y + h - 20), (x + 2 * w // 3, y + 8),
             (x + w, y + h - 20)], (176, 194, 212))
    cv.rect(x, y + h - 20, w, 20, PAPER)
    for (sx, sy) in [(20, 14), (52, 30), (84, 12), (110, 34), (140, 18)]:
        cv.fill_circle(x + sx % w, y + sy % (h - 30), 3, PAPER)
        cv.line(x + sx % w - 4, y + sy % (h - 30), x + sx % w + 4,
                y + sy % (h - 30), 1, PAPER)
        cv.line(x + sx % w, y + sy % (h - 30) - 4, x + sx % w,
                y + sy % (h - 30) + 4, 1, PAPER)


def scene_bangkok(cv, x, y, w, h):
    cv.rect(x, y, w, h, (24, 28, 52))
    cv.fill_circle(x + w // 2, y + 18, 12, (240, 200, 90))  # moon
    cv.rect(x + 12, y + h - 30, w - 24, 30, (60, 60, 70))   # stage
    for i in range(3):                                     # mic stands
        mx = x + 26 + i * (w - 52) // 2
        cv.line(mx, y + h - 46, mx, y + h - 30, 2, PAPER)
        cv.fill_circle(mx, y + h - 48, 4, PAPER)
    for i in range(5):                                     # crowd hands
        hx = x + 16 + i * 18
        cv.line(hx, y + h - 8, hx, y + h - 20, 2, (232, 178, 44))


def scene_paris(cv, x, y, w, h):
    cv.rect(x, y, w, h, (238, 226, 200))
    cv.rect(x + 10, y + h - 24, w - 20, 24, (150, 120, 80))  # floor
    # dancer: head, torso, one leg up
    cx, cy = x + w // 2, y + h // 2 + 4
    cv.fill_circle(cx, cy - 26, 7, INK)
    cv.line(cx, cy - 19, cx, cy + 2, 3, INK)
    cv.line(cx, cy - 14, cx - 18, cy - 26, 3, INK)
    cv.line(cx, cy - 14, cx + 18, cy - 22, 3, INK)
    cv.line(cx, cy + 2, cx - 16, cy + 18, 3, INK)
    cv.line(cx, cy + 2, cx + 16, cy + 18, 3, INK)
    cv.fill_circle(x + 16, y + 14, 6, GOLD)
    cv.fill_circle(x + w - 16, y + 14, 6, RED)


# ------------------------------------------------------------------- content
PANELS = [
    dict(city="FORT HOOD, TEXAS", scene=scene_fort_hood,
         head="FIRING SQUAD AT 1 P.M. TODAY",
         deck=("First U.S. military execution in 65 years. Ex-Army Maj. "
               "Nidal Hasan, who killed 13 in the 2009 Fort Hood attack, "
               "faces a firing squad after the Supreme Court cleared "
               "the way Friday."),
         src="REUTERS / AP"),
    dict(city="BANJUL, THE GAMBIA", scene=scene_banjul,
         head="GAMBIA VOTES: BARROW SEEKS 3RD TERM",
         deck=("Polls open 8 a.m. to 5 p.m. today for 1.15 million voters. "
               "The president faces Darboe and Bensouda in a tight race "
               "decided by marble and drum."),
         src="REUTERS / IEC"),
    dict(city="SYDNEY, AUSTRALIA", scene=scene_sydney,
         head="SYDNEY COOLS AFTER 41C HEAT",
         deck=("A southerly change ends the first big heatwave of summer. "
               "The city eases to 27C today after 41.1C Friday; coastal "
               "fire bans lift."),
         src="BUREAU OF METEOROLOGY"),
]

CARDS = [
    ("DOHA", "EMIR CALLS TRUMP ON MIDEAST TALKS", scene_doha),
    ("GUANARE", "GONZALEZ AT COROMOTO PILGRIMAGE", scene_guanare),
    ("GENEVA", "CHESS REST DAY: SINDAROV LEADS 5.5-3.5", scene_geneva),
    ("KAOHSIUNG", "ASIA ARTIST AWARDS OPEN TODAY", scene_kaohsiung),
    ("HONG KONG", "STRAY KIDS PLAY KAI TAK TONIGHT", scene_hongkong),
    ("MANILA", "LE SSERAFIM OPEN TOUR FINALE", scene_manila),
    ("SEOUL", "K LEAGUE 2 PLAYOFF FINAL TODAY", scene_seoul),
    ("GULMARG", "SNOW FALLS ON GULMARG PASSES", scene_gulmarg),
    ("BANGKOK", "BTS PLAY RAJAMANGALA TONIGHT", scene_bangkok),
    ("PARIS", "BREAKING WORLD FINALS TODAY", scene_paris),
]

BRIEFS = [
    "NAGOYA - BIGBANG BRING XX:COSMOS TOUR TO VANTELIN DOME",
    "WORLD - TODAY: WORLD SOIL DAY AND VOLUNTEER DAY",
    "DELHI - LIGHT RAIN LIKELY IN DELHI-NCR TODAY",
    "SAPPORO - FIRST FULL SNOWFALL OF THE SEASON",
    "TOKYO - J1: KASHIMA VS TOKYO VERDY AT 15:00",
    "NAGPUR - BARODA FACE ANDHRA IN SUNDAY SMAT FINAL",
    "OKINAWA - US FORCES IN JAPAN SET CURFEW FROM MONDAY",
    "PRAYAGRAJ - UPPSC ASPIRANTS HOLD CANDLE MARCH",
    "AMARAVATI - NAIDU HAILS WOMEN'S QUOTA BILL",
    "LONDON - CHANCELLOR CONFIRMS 1.2BN MINERS PENSION",
    "SEOUL - RAIN'S 'THE SMOKE' CONCERTS OPEN TONIGHT",
    "INCHEON - YUURI PLAYS TWO NIGHTS AT INSPIRE ARENA",
    "LOME - TOGO BREAKING FESTIVAL BATTLE TODAY 16:00",
    "CEBU - CEBU PACIFIC OPENS CEBU-NAGOYA FLIGHTS",
    "KINSHASA - FESTIVAL 100% BREAKDANCE, DAY 2 TODAY",
]

REGIONS = [("ASIA", 17, (38, 84, 138)), ("EUROPE", 3, (46, 110, 68)),
           ("AFRICA", 3, (176, 132, 40)), ("N. AMERICA", 1, (172, 32, 28)),
           ("OCEANIA", 1, (120, 90, 160)), ("S. AMERICA", 1, (200, 110, 40)),
           ("M. EAST", 1, (60, 130, 130)), ("WORLD", 1, (112, 108, 96))]

WEATHER = [("FORT HOOD", "27C"), ("BANJUL", "32C"), ("SYDNEY", "27C"),
           ("GENEVA", "6C"), ("GULMARG", "2C SNOW")]

DATE_CHECK = [
    "HAVANA LEAFLET FLIGHT - BITCOIN UNDER $50,000 - BEIRUT GRENADE ATTACK -",
    "AMARINDER RETURNS TO CONGRESS - MAMATA APOLOGY - UN HORN APPEAL - VATICAN REPORT",
]


def rule(cv, x, y, w, col=NAVY, h=1):
    cv.rect(x, y, w, h, col)


def draw(cv):
    cv.rect(0, 0, W, H, CREAM)
    # outer frame
    cv.rect(0, 0, W, 4, NAVY)
    cv.rect(0, H - 4, W, 4, NAVY)
    cv.rect(0, 0, 4, H, NAVY)
    cv.rect(W - 4, 0, 4, H, NAVY)

    # masthead
    cv.text("THE WORLD IN ONE DAY", W // 2, 14, 4.5, 4, NAVY, align="c")
    rule(cv, 24, 58, W - 48, NAVY, 2)
    # giant date
    cv.text("SATURDAY 5 DECEMBER 2026", W // 2, 66, 6.0, 5, NAVY, align="c")
    rule(cv, 24, 120, W - 48, NAVY, 1)
    cv.text("28 STORIES FROM SIX CONTINENTS - EVERY ONE FIRST REPORTED TODAY",
            W // 2, 126, 1.4, 2, RED, align="c")

    # stat strip
    cv.rect(8, 146, W - 16, 22, NAVY)
    cv.text("28 STORIES  |  8 REGIONS  |  13 PLACES MAPPED  |  ALL VERIFIED TODAY",
            W // 2, 151, 1.5, 2, PAPER, align="c")

    # region bar
    cv.text("STORIES BY REGION", 8, 176, 1.2, 1, GREY)
    bx, bw, bh = 8, W - 16, 10
    x = bx
    for (name, n, col) in REGIONS:
        seg = int(bw * n / 28)
        cv.rect(x, 190, max(seg - 1, 2), bh, col)
        x += seg
    lx = 8
    for (name, n, col) in REGIONS:
        lab = "%s %d" % (name, n)
        cv.text(lab, lx, 204, 1.0, 1, INK)
        lx += text_w(lab, 1.0) + 22

    # weather strip
    cv.rect(8, 220, W - 16, 20, LIGHT)
    cv.text("WEATHER TODAY", 16, 225, 1.2, 1, NAVY)
    wx = 190
    for (city, tmp) in WEATHER:
        cv.text(city, wx, 225, 1.2, 1, INK)
        wx += text_w(city, 1.2) + 8
        cv.text(tmp, wx, 225, 1.2, 2, RED)
        wx += text_w(tmp, 1.2) + 34

    # three big panels
    py, ph = 246, 206
    for i, p in enumerate(PANELS):
        px = 8 + i * 336
        pw = 328
        cv.rect(px, py, pw, ph, PAPER)
        cv.rect(px, py, pw, 2, RED)
        cv.rect(px, py + ph - 2, pw, 2, NAVY)
        cv.text(p["city"], px + 10, py + 8, 1.5, 2, RED)
        y = cv.para(p["head"], px + 10, py + 28, 2.0, 3, NAVY, pw - 20, 18)
        y = cv.para(p["deck"], px + 10, y + 6, 1.25, 1, INK, pw - 20, 11)
        p["scene"](cv, px + 10, py + 128, pw - 20, 56)
        cv.text(p["src"], px + 10, py + ph - 16, 1.0, 1, GREY)

    # ten cards, two rows of five
    for row in range(2):
        for col in range(5):
            idx = row * 5 + col
            city, head, fn = CARDS[idx]
            cx = 8 + col * 200
            cy = 460 + row * 102
            cw, ch = 196, 98
            cv.rect(cx, cy, cw, ch, PAPER)
            cv.rect(cx, cy, cw, 2, NAVY)
            cv.text(city, cx + 6, cy + 6, 1.3, 2, RED)
            cv.para(head, cx + 6, cy + 22, 1.35, 2, NAVY, cw - 12, 12)
            fn(cv, cx + 6, cy + 56, cw - 12, 36)

    # map
    cv.text("WHERE TODAY HAPPENED - 13 PLACES", 8, 668, 1.3, 2, NAVY)
    draw_map(cv, 8, 684, W - 8, 856)

    # briefs, two columns
    cv.text("IN BRIEF - 15 MORE STORIES", 8, 864, 1.3, 2, NAVY)
    for i, b in enumerate(BRIEFS):
        col = 0 if i < 8 else 1
        row = i if i < 8 else i - 8
        cv.text(b, 8 + col * 512, 884 + row * 11, 1.15, 1, INK)

    # date check
    cv.rect(8, 972, W - 16, 32, PAPER)
    cv.rect(8, 972, W - 16, 1, RED)
    cv.rect(8, 1003, W - 16, 1, RED)
    cv.text("DATE CHECK - LEFT OUT ON PURPOSE (FIRST REPORTED 4 DEC OR EARLIER):",
            16, 976, 1.0, 1, RED)
    cv.text(DATE_CHECK[0], 16, 987, 0.95, 1, INK)
    cv.text(DATE_CHECK[1], 16, 996, 0.95, 1, INK)

    # footer
    cv.text("SOURCES: REUTERS, AP, FIDE, BUREAU OF METEOROLOGY, QNA, IEC, MET, "
            "WEATHER.COM, K LEAGUE, WDSF, LIVE NATION",
            W // 2, 1011, 0.9, 1, GREY, align="c")
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/tmp/out")
    os.makedirs(outdir, exist_ok=True)
    cv = Canvas(W, H, CREAM)
    draw(cv)
    path = os.path.join(outdir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
