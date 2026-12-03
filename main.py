#!/usr/bin/env python3
"""Draw a 1000x1000 news poster for Thursday 3 December 2026.

Stdlib only, no network, deterministic. Writes entry.png into
MAKEFUN_OUTPUT_DIR. Text uses a small 5x7 bitmap font defined below.
"""
import os
import struct
import zlib

W, H = 1000, 1000
px = bytearray(W * H * 3)


def setp(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = c


def rect(x, y, w, h, c):
    for j in range(y, y + h):
        for i in range(x, x + w):
            setp(i, j, c)


def disc(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                setp(x, y, c)


def line(x0, y0, x1, y1, c):
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    e, x, y = dx + dy, x0, y0
    while True:
        setp(x, y, c)
        if x == x1 and y == y1:
            return
        e2 = 2 * e
        if e2 >= dy:
            e += dy
            x += sx
        if e2 <= dx:
            e += dx
            y += sy

# 5x7 bitmap font: each glyph is 7 rows, each row a 5-bit number.
F = {
 "A": [14, 17, 17, 31, 17, 17, 17], "B": [30, 17, 17, 30, 17, 17, 30],
 "C": [14, 17, 16, 16, 16, 17, 14], "D": [30, 17, 17, 17, 17, 17, 30],
 "E": [31, 16, 16, 30, 16, 16, 31], "F": [31, 16, 16, 30, 16, 16, 16],
 "G": [14, 17, 16, 23, 17, 17, 15], "H": [17, 17, 17, 31, 17, 17, 17],
 "I": [14, 4, 4, 4, 4, 4, 14], "J": [7, 2, 2, 2, 2, 18, 12],
 "K": [17, 18, 20, 24, 20, 18, 17], "L": [16, 16, 16, 16, 16, 16, 31],
 "M": [17, 27, 21, 21, 17, 17, 17], "N": [17, 25, 21, 19, 17, 17, 17],
 "O": [14, 17, 17, 17, 17, 17, 14], "P": [30, 17, 17, 30, 16, 16, 16],
 "Q": [14, 17, 17, 17, 21, 18, 13], "R": [30, 17, 17, 30, 20, 18, 17],
 "S": [15, 16, 16, 14, 1, 1, 30], "T": [31, 4, 4, 4, 4, 4, 4],
 "U": [17, 17, 17, 17, 17, 17, 14], "V": [17, 17, 17, 17, 17, 10, 4],
}

F.update({
 "W": [17, 17, 17, 21, 21, 27, 17], "X": [17, 17, 10, 4, 10, 17, 17],
 "Y": [17, 17, 10, 4, 4, 4, 4], "Z": [31, 1, 2, 4, 8, 16, 31],
 "0": [14, 17, 19, 21, 25, 17, 14], "1": [4, 12, 4, 4, 4, 4, 14],
 "2": [14, 17, 1, 6, 8, 16, 31], "3": [31, 2, 4, 2, 1, 17, 14],
 "4": [2, 6, 10, 18, 31, 2, 2], "5": [31, 16, 30, 1, 1, 17, 14],
 "6": [6, 8, 16, 30, 17, 17, 14], "7": [31, 1, 2, 4, 8, 8, 8],
 "8": [14, 17, 17, 14, 17, 17, 14], "9": [14, 17, 17, 15, 1, 2, 12],
 " ": [0, 0, 0, 0, 0, 0, 0], ".": [0, 0, 0, 0, 0, 12, 12],
 ",": [0, 0, 0, 0, 12, 4, 8], "-": [0, 0, 0, 14, 0, 0, 0],
 ":": [0, 12, 12, 0, 12, 12, 0], "'": [4, 4, 8, 0, 0, 0, 0],
 "/": [1, 2, 2, 4, 8, 8, 16], "%": [25, 26, 2, 4, 8, 22, 19],
})

F.update({
 "(": [2, 4, 8, 8, 8, 4, 2], ")": [8, 4, 2, 2, 2, 4, 8],
 "!": [4, 4, 4, 4, 4, 0, 4], "?": [14, 17, 1, 6, 4, 0, 4],
 "&": [12, 18, 20, 8, 21, 18, 13], "+": [0, 4, 4, 31, 4, 4, 0],
 "$": [4, 15, 20, 14, 5, 30, 4],
})


def tw(s, sc):
    return len(s) * 6 * sc - sc


def text(s, x, y, sc, c):
    cx = x
    for ch in s:
        g = F.get(ch, F[" "])
        for r in range(7):
            for b in range(5):
                if (g[r] >> (4 - b)) & 1:
                    rect(cx + b * sc, y + r * sc, sc, sc, c)
        cx += 6 * sc
    return cx

def _chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return out


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))

INK = (26, 26, 26)
PAPER = (247, 243, 234)
NAVY = (20, 33, 61)
GOLD = (252, 163, 17)
WHITE = (255, 255, 255)
GREY = (110, 110, 105)
RED = (200, 40, 40)
BLUE = (40, 90, 180)
GREEN = (46, 139, 87)
SKY = (135, 206, 235)
SAND = (232, 211, 162)

# (tag, accent, headline lines, sub-line, art id)
PANELS = [
 ("ASIA", (178, 34, 34),
  ["KIM ENDS FIRST STATE", "VISIT TO CHINA IN", "44 YEARS"],
  "XI AND KIM PLEDGE DEEPER TIES", "flags"),
 ("EUROPE", (40, 60, 120),
  ["RUSSIAN STRIKES HIT", "KYIV, GERMAN EMBASSY", "DAMAGED, 24 KILLED"],
  "UKRAINE WAR, 2 DEC", "kyiv"),
 ("AFRICA", (0, 110, 130),
  ["224 DEAD AS MIGRANT", "BOAT CAPSIZES OFF", "MAURITANIA"],
  "171 OF 395 ABOARD SURVIVED", "boat"),
]

PANELS += [
 ("CLIMATE", (190, 90, 20),
  ["NOVEMBER: FIRST MONTH", "EVER PAST 2C ABOVE", "PRE-INDUSTRIAL LEVELS"],
  "2.05C, COPERNICUS DATA", "thermo"),
 ("SPORT", (90, 50, 140),
  ["GUKESH DRAWS GAME 7", "SINDAROV LEADS 4.5-2.5", "GAME 8 TODAY"],
  "WORLD CHESS, GENEVA", "chess"),
 ("NATURE", (46, 139, 87),
  ["WORLD'S BIGGEST", "WILDLIFE BRIDGE OPENS", "OVER LA FREEWAY"],
  "$114M, AGOURA HILLS", "bridge"),
]


def header():
    rect(0, 0, W, 150, NAVY)
    rect(0, 148, W, 4, GOLD)
    s = "THURSDAY"
    text(s, (W - tw(s, 3)) // 2, 14, 3, GOLD)
    s = "3 DECEMBER 2026"
    text(s, (W - tw(s, 8)) // 2, 42, 8, WHITE)
    s = "THE WORLD IN ONE DAY"
    text(s, (W - tw(s, 2)) // 2, 116, 2, (200, 205, 220))

def art(kind, x, y):
    # art area is 446 wide, 84 tall, top-left (x, y)
    if kind == "flags":
        rect(x, y + 8, 150, 62, (222, 41, 16))          # China flag
        disc(x + 28, y + 26, 8, GOLD)
        for sx, sy in [(52, 16), (62, 24), (62, 36), (52, 44)]:
            disc(x + sx, y + sy, 3, GOLD)
        rect(x + 170, y + 8, 150, 62, (0, 66, 166))     # Korea flag
        rect(x + 170, y + 28, 150, 22, WHITE)
        disc(x + 245, y + 39, 13, (222, 41, 16))
        rect(x + 340, y + 8, 106, 62, (150, 180, 220))  # train hint
        rect(x + 352, y + 22, 82, 26, NAVY)
        for wx in (362, 392, 422):
            rect(x + wx, y + 28, 16, 14, SKY)
    elif kind == "kyiv":
        for bx, bw, bh in [(0, 60, 60), (70, 44, 78), (124, 70, 52),
                           (204, 50, 70), (264, 60, 46), (334, 46, 62)]:
            rect(x + bx, y + 84 - bh, bw, bh, (70, 80, 105))
            for wy in range(y + 84 - bh + 8, y + 76, 14):
                for wx in range(x + bx + 8, x + bx + bw - 8, 14):
                    rect(wx, wy, 5, 6, GOLD)
        disc(x + 380, y + 26, 14, (255, 140, 0))
        for a in range(8):
            dx = [14, 10, 0, -10, -14, -10, 0, 10][a]
            dy = [0, -10, -14, -10, 0, 10, 14, 10][a]
            line(x + 380, y + 26, x + 380 + dx * 2, y + 26 + dy * 2,
                 (255, 140, 0))

    elif kind == "boat":
        rect(x, y, 446, 84, (150, 200, 230))
        for wy in (50, 60, 70):
            for wx in range(0, 446, 28):
                disc(x + wx, y + wy, 7, (40, 90, 180))
        rect(x + 150, y + 30, 150, 22, (120, 70, 30))
        line(x + 150, y + 52, x + 300, y + 52, (120, 70, 30))
        line(x + 225, y + 30, x + 225, y + 6, (90, 50, 20))
        rect(x + 225, y + 6, 34, 16, WHITE)
        for fx in (170, 200, 240, 270):
            disc(x + fx, y + 22, 5, INK)
    elif kind == "thermo":
        disc(x + 60, y + 34, 22, (255, 90, 60))
        for a in range(8):
            dx = [26, 18, 0, -18, -26, -18, 0, 18][a]
            dy = [0, -18, -26, -18, 0, 18, 26, 18][a]
            line(x + 60, y + 34, x + 60 + dx, y + 34 + dy, (255, 140, 0))
        rect(x + 200, y + 10, 26, 64, WHITE)
        disc(x + 213, y + 74, 16, RED)
        rect(x + 206, y + 42, 14, 32, RED)

        rect(x + 300, y + 12, 120, 60, (255, 240, 200))
        text("2C+", x + 316, y + 26, 5, RED)
        text("NOV 2026", x + 304, y + 58, 2, INK)
    elif kind == "chess":
        for r in range(4):
            for q in range(8):
                c = WHITE if (r + q) % 2 == 0 else INK
                rect(x + 40 + q * 22, y + 4 + r * 20, 22, 20, c)
        disc(x + 300, y + 42, 24, GREY)
        disc(x + 300, y + 42, 20, WHITE)
        rect(x + 292, y + 18, 16, 12, WHITE)
        disc(x + 380, y + 42, 20, INK)
        rect(x + 372, y + 18, 16, 12, INK)

    elif kind == "bridge":
        rect(x, y + 56, 446, 28, (120, 120, 115))
        for wx in range(10, 446, 40):
            rect(x + wx, y + 64, 20, 4, GOLD)
        for dx in range(-110, 111, 3):
            yy = y + 52 - int((110 * 110 - dx * dx) ** 0.5 * 0.28)
            for t in range(3):
                setp(x + 223 + dx, yy + t, (20, 90, 50))
        disc(x + 223, y + 24, 12, (150, 100, 50))
        rect(x + 208, y + 30, 30, 12, (150, 100, 50))
        line(x + 238, y + 32, x + 266, y + 20, (150, 100, 50))

def panel(px0, py, tag, accent, lines, sub, kind):
    rect(px0, py, 470, 250, WHITE)
    rect(px0, py, 470, 4, accent)
    rect(px0, py + 4, 470, 30, accent)
    text(tag, px0 + 12, py + 12, 2, WHITE)
    art(kind, px0 + 12, py + 44)
    yy = py + 140
    for ln in lines:
        text(ln, px0 + 12, yy, 3, INK)
        yy += 26
    text(sub, px0 + 12, py + 224, 2, GREY)

def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if not out:
        raise SystemExit("MAKEFUN_OUTPUT_DIR not set")
    os.makedirs(out, exist_ok=True)
    rect(0, 0, W, H, PAPER)
    header()
    xs = [20, 510]
    ys = [170, 440, 710]
    for i, p in enumerate(PANELS):
        panel(xs[i % 2], ys[i // 2], *p)
    s = "SOURCES: AP / REUTERS / BBC / COPERNICUS / CHESS.COM"
    text(s, (W - tw(s, 2)) // 2, 972, 2, GREY)
    path = os.path.join(out, "entry.png")
    with open(path, "wb") as f:
        f.write(encode_png())


if __name__ == "__main__":
    main()
