#!/usr/bin/env python3
"""One Image: Rain Starts the Second the Laundry Goes Out.

A single-frame visual joke, drawn procedurally with only the Python
standard library and written as a 1024x1024 PNG.

Composition idea (readable at thumbnail size):
  * The left of the yard is still sunny -- a smilingly indifferent sun.
  * One fat, dark cloud has parked itself *exactly* over the washing
    line and nowhere else, and its first huge raindrops are falling
    only on the fresh laundry.
  * The owner is caught mid-pin, one hand still on the last sock,
    empty basket at her feet, head tipped back, mouth a round "O",
    staring up at the cloud that clearly waited for this moment.
  * The hero white shirt in the middle already has big wet spots;
    everything else is still dry.  That one spotted shirt is the
    concrete detail that says "the very first second".
No text, no panels: the scene itself tells the story.
"""

import math
import os
import struct
import zlib

W = H = 1024


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, colour):
        self.w, self.h = w, h
        self.px = bytearray(colour * (w * h))

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def blend(self, x, y, colour, alpha):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            for k in range(3):
                self.px[i + k] = int(self.px[i + k] * (1 - alpha)
                                     + colour[k] * alpha)

    def rect(self, x0, y0, x1, y1, colour):
        x0, x1 = max(0, int(x0)), min(self.w, int(x1))
        row = bytes(colour) * max(0, x1 - x0)
        for y in range(max(0, int(y0)), min(self.h, int(y1))):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, colour):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.rect(cx - dx, y, cx + dx, y + 1, colour)

    def circle(self, cx, cy, r, colour):
        self.ellipse(cx, cy, r, r, colour)

    def poly(self, pts, colour):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(self.h, int(max(ys)) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(xs[i], y, xs[i + 1], y + 1, colour)

    def line(self, x1, y1, x2, y2, width, colour):
        steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
        r = width / 2
        for s in range(steps + 1):
            t = s / steps
            self.ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, colour)

    def outline_poly(self, pts, width, colour):
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            self.line(x1, y1, x2, y2, width, colour)

    def arc(self, cx, cy, r, a0, a1, width, colour):
        steps = 60
        prev = None
        for s in range(steps + 1):
            a = a0 + (a1 - a0) * s / steps
            p = (cx + r * math.cos(a), cy + r * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], width, colour)
            prev = p


# ---------------------------------------------------------------- palette
INK = (38, 42, 66)
SKY_TOP = (120, 198, 240)
SKY_LOW = (205, 240, 250)
SUN = (255, 205, 55)
SUN_CORE = (255, 228, 120)
CLOUD_DARK = (74, 84, 112)
CLOUD_MID = (96, 108, 140)
CLOUD_LITE = (126, 140, 170)
GRASS = (92, 186, 92)
GRASS_DARK = (62, 150, 74)
FENCE = (196, 150, 104)
FENCE_DARK = (164, 120, 78)
SKIN = (255, 198, 158)
HAIR = (62, 38, 30)
TEAL = (18, 160, 166)
TEAL_DARK = (12, 124, 132)
PANTS = (52, 72, 150)
WHITE = (252, 252, 248)
WET = (168, 205, 235)
RAIN = (70, 150, 235)
RAIN_LITE = (150, 205, 255)
RED = (235, 72, 72)
YELLOW = (255, 196, 64)
PINK = (250, 140, 180)
PURPLE = (150, 104, 210)


def draw(c):
    # ---- sky: vertical gradient, sunny on purpose ---------------------
    for y in range(0, 800):
        t = y / 800
        col = tuple(int(SKY_TOP[i] + (SKY_LOW[i] - SKY_TOP[i]) * t)
                    for i in range(3))
        c.rect(0, y, W, y + 1, col)

    # ---- sun, top-left, still shining on its half ---------------------
    for k in range(12):
        a = k * math.pi / 6
        c.line(150 + 92 * math.cos(a), 150 + 92 * math.sin(a),
               150 + 132 * math.cos(a), 150 + 132 * math.sin(a), 13, SUN)
    c.circle(150, 150, 88, SUN)
    c.circle(150, 150, 72, SUN_CORE)
    # blissfully unaware closed eyes + smile
    c.arc(122, 142, 15, 0.15 * math.pi, 0.85 * math.pi, 7, INK)
    c.arc(180, 142, 15, 0.15 * math.pi, 0.85 * math.pi, 7, INK)
    c.arc(151, 158, 26, 0.15 * math.pi, 0.85 * math.pi, 7, INK)
    c.circle(105, 172, 13, (255, 170, 110))
    c.circle(198, 172, 13, (255, 170, 110))

    # a couple of innocent little white clouds on the sunny side
    for (cx, cy, s) in [(360, 120, 1.0), (300, 215, 0.7)]:
        c.ellipse(cx, cy, 78 * s, 34 * s, WHITE)
        c.circle(cx - 38 * s, cy - 14 * s, 34 * s, WHITE)
        c.circle(cx + 30 * s, cy - 22 * s, 42 * s, WHITE)

    # ---- fence ---------------------------------------------------------
    c.rect(0, 640, W, 812, FENCE)
    for x in range(0, W, 86):
        c.rect(x, 640, x + 6, 812, FENCE_DARK)
        c.poly([(x, 640), (x + 43, 606), (x + 86, 640)], FENCE)
    c.rect(0, 686, W, 700, FENCE_DARK)
    c.rect(0, 756, W, 770, FENCE_DARK)

    # ---- grass ---------------------------------------------------------
    c.rect(0, 800, W, H, GRASS)
    c.ellipse(512, 1010, 640, 90, GRASS_DARK)
    for (x, y) in [(90, 900), (210, 960), (880, 930), (950, 870),
                   (700, 975), (60, 980), (330, 905)]:
        for d in (-14, 0, 14):
            c.line(x, y, x + d, y - 34, 7, GRASS_DARK)
    # flowers on the dry, sunny side only
    for (x, y, col) in [(110, 855, PINK), (185, 925, YELLOW),
                        (70, 945, WHITE), (260, 870, RED)]:
        for k in range(5):
            a = k * 2 * math.pi / 5
            c.circle(x + 13 * math.cos(a), y + 13 * math.sin(a), 11, col)
        c.circle(x, y, 9, YELLOW)

    # ---- THE cloud: parked exactly over the line ----------------------
    cloud = [(455, 235), (520, 150), (640, 105), (770, 95), (895, 120),
             (975, 185), (985, 260), (920, 305), (760, 322), (590, 318),
             (480, 295)]
    c.poly(cloud, CLOUD_MID)
    for (cx, cy, r) in [(540, 205, 88), (660, 165, 105), (790, 160, 110),
                        (905, 200, 88), (615, 240, 82), (845, 245, 80)]:
        c.circle(cx, cy, r, CLOUD_MID)
    for (cx, cy, r) in [(585, 180, 62), (725, 140, 72), (860, 175, 58)]:
        c.circle(cx, cy, r, CLOUD_LITE)
    # heavy dark belly, from which the rain is just starting
    c.ellipse(720, 292, 255, 52, CLOUD_DARK)
    c.ellipse(560, 282, 110, 40, CLOUD_DARK)
    c.ellipse(885, 282, 105, 40, CLOUD_DARK)
    # the cloud's smug little face: it waited for this
    c.arc(700, 205, 17, 1.1 * math.pi, 1.9 * math.pi, 8, INK)
    c.arc(772, 205, 17, 1.1 * math.pi, 1.9 * math.pi, 8, INK)
    c.arc(736, 222, 30, 0.12 * math.pi, 0.62 * math.pi, 8, INK)

    # ---- washing-line poles -------------------------------------------
    for px in (120, 945):
        c.rect(px - 11, 330, px + 11, 845, (120, 84, 54))
        c.rect(px - 11, 330, px - 3, 845, (150, 108, 70))
        c.line(px, 405, px - 62, 500, 13, (120, 84, 54))
        c.line(px, 405, px + 62, 500, 13, (120, 84, 54))
    # the line itself, sagging a touch under fresh wet-weight-to-be
    pts = []
    for x in range(120, 946, 8):
        t = (x - 120) / 825
        pts.append((x, 345 + 26 * math.sin(math.pi * t)))
    for i in range(len(pts) - 1):
        c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 6, INK)

    def line_y(x):
        return 345 + 26 * math.sin(math.pi * (x - 120) / 825)

    def pin(x):
        y = line_y(x)
        c.rect(x - 7, y - 16, x + 7, y + 22, YELLOW)
        c.rect(x - 7, y - 16, x + 7, y - 6, RED)

    # ---- laundry --------------------------------------------------------
    # striped towel (sunny side, still dry)
    tx = 185
    ty = line_y(tx + 55)
    c.rect(tx, ty, tx + 110, ty + 165, WHITE)
    for i, col in enumerate([RED, YELLOW, TEAL, PURPLE]):
        c.rect(tx, ty + 18 + i * 38, tx + 110, ty + 36 + i * 38, col)
    c.outline_poly([(tx, ty), (tx + 110, ty), (tx + 110, ty + 165),
                    (tx, ty + 165)], 6, INK)
    pin(tx + 14); pin(tx + 96)

    # red shirt
    sx, sy = 330, line_y(390)
    shirt = [(sx + 32, sy), (sx + 88, sy), (sx + 128, sy + 42),
             (sx + 96, sy + 78), (sx + 96, sy + 168), (sx + 24, sy + 168),
             (sx + 24, sy + 78), (sx - 8, sy + 42)]
    c.poly(shirt, RED)
    c.outline_poly(shirt, 6, INK)
    c.arc(sx + 60, sy + 2, 24, 0, math.pi, 7, INK)
    pin(sx + 34); pin(sx + 86)

    # HERO: big white shirt, centre, first fat drops already spotting it
    hx, hy = 520, line_y(610)
    hero = [(hx + 42, hy), (hx + 138, hy), (hx + 196, hy + 58),
            (hx + 148, hy + 104), (hx + 148, hy + 225), (hx + 32, hy + 225),
            (hx + 32, hy + 104), (hx - 16, hy + 58)]
    c.poly(hero, WHITE)
    c.outline_poly(hero, 7, INK)
    c.arc(hx + 90, hy + 4, 34, 0, math.pi, 8, INK)
    pin(hx + 46); pin(hx + 134)
    # wet spots: big, unmistakable, only just landed
    for (x, y, r) in [(hx + 88, hy + 88, 30), (hx + 52, hy + 150, 21),
                      (hx + 122, hy + 168, 25), (hx + 84, hy + 205, 16)]:
        c.circle(x, y, r, WET)
        c.circle(x - r // 3, y - r // 3, max(5, r // 3), RAIN_LITE)

    # blue trousers
    px0, py0 = 745, line_y(800)
    trousers = [(px0, py0), (px0 + 112, py0), (px0 + 104, py0 + 205),
                (px0 + 64, py0 + 205), (px0 + 56, py0 + 92),
                (px0 + 46, py0 + 205), (px0 + 8, py0 + 205)]
    c.poly(trousers, PANTS)
    c.outline_poly(trousers, 6, INK)
    c.rect(px0, py0, px0 + 112, py0 + 22, (38, 54, 118))
    pin(px0 + 14); pin(px0 + 98)

    # one last sock, still being pinned by the owner (see arm below)
    kx, ky = 452, line_y(470)
    sock = [(kx, ky), (kx + 38, ky), (kx + 38, ky + 44),
            (kx + 62, ky + 66), (kx + 48, ky + 88), (kx, ky + 74)]
    c.poly(sock, PINK)
    c.outline_poly(sock, 6, INK)
    c.rect(kx, ky, kx + 38, ky + 16, WHITE)

    # ---- owner: caught mid-pin, staring up in betrayal ----------------
    # legs: one planted, one already starting the sprint back
    c.line(468, 800, 440, 918, 40, PANTS)
    c.line(512, 800, 585, 885, 40, PANTS)
    c.ellipse(428, 930, 42, 18, RED)          # shoes
    c.ellipse(606, 892, 42, 18, RED)
    # body (teal top), leaning back from the first drop
    body = [(428, 640), (545, 640), (562, 815), (412, 815)]
    c.poly(body, TEAL)
    c.outline_poly(body, 7, INK)
    c.rect(412, 778, 562, 815, TEAL_DARK)
    # other arm flung out in disbelief, toward the rain
    c.line(540, 670, 632, 728, 36, TEAL)
    c.line(632, 728, 678, 688, 28, SKIN)
    c.circle(686, 682, 23, SKIN)
    # head, tipped back toward the cloud
    c.circle(488, 548, 86, SKIN)
    c.ellipse(488, 548, 86, 86, SKIN)
    # hair: bun + sweep, one strand already plastered by a drop
    c.circle(425, 482, 38, HAIR)
    c.arc(488, 540, 84, 1.02 * math.pi, 1.98 * math.pi, 42, HAIR)
    c.line(545, 478, 575, 545, 16, HAIR)
    # wide eyes looking UP at the cloud
    for ex in (462, 522):
        c.ellipse(ex, 535, 20, 25, WHITE)
        c.circle(ex + 5, 520, 10, INK)
        c.circle(ex + 8, 516, 4, WHITE)
    # raised brows
    c.arc(462, 500, 22, 1.15 * math.pi, 1.85 * math.pi, 8, HAIR)
    c.arc(522, 500, 22, 1.15 * math.pi, 1.85 * math.pi, 8, HAIR)
    # the round "O" mouth of realization
    c.ellipse(492, 598, 24, 30, (120, 44, 44))
    c.ellipse(492, 610, 15, 14, (210, 96, 96))
    # cheeks
    c.circle(428, 585, 17, (255, 170, 150))
    c.circle(552, 585, 17, (255, 170, 150))
    # raised arm, drawn last so it reads against sky and shirts:
    # elbow out, hand still on the last sock's pin -- she has not
    # even let go of the laundry yet and it is already raining.
    c.line(438, 662, 362, 548, 38, TEAL)
    c.line(362, 548, 464, 450, 30, SKIN)
    c.circle(470, 442, 24, SKIN)
    pin(470)
    # one fat drop has just landed square on her forehead
    c.ellipse(508, 470, 13, 20, RAIN)
    c.circle(503, 462, 5, RAIN_LITE)

    # empty laundry basket, dropped at her feet: job "done" a second ago
    bx, by = 300, 905
    basket = [(bx, by), (bx + 150, by), (bx + 128, by + 78),
              (bx + 22, by + 78)]
    c.poly(basket, (240, 190, 90))
    c.outline_poly(basket, 7, INK)
    c.rect(bx - 8, by - 14, bx + 158, by + 6, (214, 158, 66))
    for i in range(1, 5):
        c.line(bx + i * 30, by + 4, bx + 18 + i * 24, by + 74, 6,
               (190, 138, 58))

    # ---- rain: ONLY under the cloud, only just starting ---------------
    # fat first drops: streak + teardrop head, slanting slightly
    drops = [(505, 400), (560, 345), (625, 430), (680, 360), (730, 455),
             (790, 380), (845, 470), (900, 395), (950, 480), (585, 520),
             (700, 560), (820, 575), (925, 600), (640, 640), (770, 665),
             (540, 640), (880, 700), (660, 740)]
    for (x, y) in drops:
        c.line(x + 16, y - 58, x, y, 9, RAIN_LITE)
        c.poly([(x, y - 26), (x + 13, y + 8), (x - 13, y + 8)], RAIN)
        c.circle(x, y + 6, 13, RAIN)
        c.circle(x - 4, y + 1, 5, RAIN_LITE)
    # splashes where drops meet shirt, ground and basket rim
    for (x, y) in [(700, 835), (845, 850), (950, 825),
                   (590, 860), (770, 890)]:
        c.ellipse(x, y, 34, 10, RAIN_LITE)
        for d in (-26, -9, 9, 26):
            c.line(x + d, y - 4, x + d * 1.25, y - 26, 6, RAIN)
            c.circle(x + d * 1.25, y - 30, 6, RAIN)
    # first puddle forming under the line, sunny side bone dry
    c.ellipse(790, 945, 150, 26, (140, 195, 235))
    c.ellipse(760, 938, 80, 14, RAIN_LITE)
    c.ellipse(790, 945, 96, 17, (140, 195, 235))
    c.ellipse(790, 945, 88, 13, RAIN_LITE)

    # a cat fleeing the first drops, tail up (the yard's other victim)
    c.ellipse(905, 795, 52, 30, (245, 150, 60))
    c.circle(952, 772, 27, (245, 150, 60))
    c.poly([(934, 752), (940, 722), (954, 748)], (245, 150, 60))
    c.poly([(954, 748), (968, 722), (972, 752)], (245, 150, 60))
    c.circle(960, 770, 5, INK)
    c.line(858, 782, 812, 720, 15, (245, 150, 60))
    c.line(880, 820, 862, 852, 14, (245, 150, 60))
    c.line(925, 820, 945, 850, 14, (245, 150, 60))


def write_png(path, c):
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)
        raw += c.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    canvas = Canvas(W, H, SKY_LOW)
    draw(canvas)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), canvas)


if __name__ == "__main__":
    main()
