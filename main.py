#!/usr/bin/env python3
"""Cutest Dog Picture Showdown - resubmit entry (r2).

A fluffy cream Samoyed puppy sitting in a pastel flower meadow at golden
hour: big glossy eyes, tongue out, a little red bow on one ear and a
butterfly landing on its nose. Drawn from scratch with the Python standard
library only: a tiny software rasteriser (soft ellipses, polygons, thick
lines, gradients) plus a hand-rolled PNG encoder (zlib + struct).

Usage: python3 main.py  -> writes /output/entry.png (or $ENTRY_PNG).
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
rng = random.Random(20261201)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = rgb[0]
            self.px[i + 1] = rgb[1]
            self.px[i + 2] = rgb[2]

    def blend(self, x, y, rgb, a):
        if a <= 0.0:
            return
        if a >= 1.0:
            self.set(x, y, rgb)
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            for k in range(3):
                self.px[i + k] = int(self.px[i + k] * (1.0 - a) + rgb[k] * a + 0.5)

    def vgrad(self, y0, y1, top, bottom):
        """Vertical gradient band between rows y0..y1."""
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            t = (y - y0) / max(1, (y1 - y0))
            row = tuple(int(top[k] + (bottom[k] - top[k]) * t + 0.5) for k in range(3))
            base = y * self.w * 3
            for x in range(self.w):
                i = base + x * 3
                self.px[i] = row[0]
                self.px[i + 1] = row[1]
                self.px[i + 2] = row[2]

    def ellipse(self, cx, cy, rx, ry, rgb, alpha=1.0):
        """Soft-edged filled ellipse (about 1px antialiased rim)."""
        x0 = max(0, int(cx - rx - 2))
        x1 = min(self.w - 1, int(cx + rx + 2))
        y0 = max(0, int(cy - ry - 2))
        y1 = min(self.h - 1, int(cy + ry + 2))
        edge = min(rx, ry)
        for y in range(y0, y1 + 1):
            dy = (y - cy) / ry
            dy2 = dy * dy
            if dy2 > 1.05:
                continue
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                s = math.sqrt(dx * dx + dy2)
                if s >= 1.0:
                    a = (1.0 - s) * edge
                    if a <= 0.0:
                        continue
                    a = a if a < 1.0 else 1.0
                    self.blend(x, y, rgb, a * alpha)
                else:
                    self.blend(x, y, rgb, alpha)

    def circle(self, cx, cy, r, rgb, alpha=1.0):
        self.ellipse(cx, cy, r, r, rgb, alpha)

    def poly(self, pts, rgb, alpha=1.0):
        """Even-odd scanline polygon fill."""
        ys = [p[1] for p in pts]
        y0 = max(0, int(min(ys)))
        y1 = min(self.h - 1, int(max(ys)))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if (y1p <= y < y2p) or (y2p <= y < y1p):
                    xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j])))
                xb = min(self.w - 1, int(math.floor(xs[j + 1])))
                for x in range(xa, xb + 1):
                    self.blend(x, y, rgb, alpha)

    def disc_line(self, x1, y1, x2, y2, r, rgb, alpha=1.0):
        """Thick line drawn as overlapping discs."""
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(dist / max(1.0, r * 0.6)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, rgb, alpha)

    def arc(self, cx, cy, r, a0, a1, rgb, thick=3.0, alpha=1.0):
        steps = max(8, int(abs(a1 - a0) * r / 4))
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            p = (cx + r * math.cos(a), cy + r * math.sin(a))
            if prev is not None:
                self.disc_line(prev[0], prev[1], p[0], p[1], thick, rgb, alpha)
            prev = p


def lerp(a, b, t):
    return tuple(int(a[k] + (b[k] - a[k]) * t + 0.5) for k in range(3))


# ---------------------------------------------------------------- palette
SKY_TOP = (255, 214, 170)
SKY_MID = (255, 240, 214)
SKY_BOT = (255, 250, 238)
SUN = (255, 196, 90)
SUN_GLOW = (255, 222, 140)
CLOUD = (255, 255, 255)
HILL_FAR = (178, 224, 148)
HILL_NEAR = (140, 205, 120)
GRASS_DK = (96, 176, 92)
CREAM = (255, 243, 223)
CREAM_DK = (240, 214, 178)
FUR_SH = (232, 200, 160)
WHITE = (255, 255, 255)
INK = (43, 27, 18)
NOSE = (58, 42, 34)
PINK = (244, 143, 158)
PINK_DK = (232, 110, 130)
TONGUE = (247, 125, 141)
BOW = (232, 74, 95)
BOW_DK = (200, 48, 70)
BUTTERFLY = (255, 179, 71)
BUTTERFLY_DK = (255, 138, 61)
LEAF = (110, 190, 110)


# ---------------------------------------------------------------- scene
def draw_background(c):
    c.vgrad(0, 1023, SKY_TOP, SKY_BOT)
    # sun with glow
    c.circle(185, 165, 150, SUN_GLOW, 0.35)
    c.circle(185, 165, 105, SUN_GLOW, 0.5)
    c.circle(185, 165, 68, SUN, 1.0)
    c.circle(185, 165, 68, (255, 232, 170), 0.35)
    # sun rays
    for k in range(12):
        a = k * math.pi / 6
        x1 = 185 + 82 * math.cos(a)
        y1 = 165 + 82 * math.sin(a)
        x2 = 185 + 108 * math.cos(a)
        y2 = 165 + 108 * math.sin(a)
        c.disc_line(x1, y1, x2, y2, 5, SUN_GLOW, 0.55)
    # clouds
    for cx, cy, s in [(760, 140, 1.0), (330, 95, 0.7), (880, 300, 0.85),
                      (120, 330, 0.6), (560, 70, 0.55)]:
        c.ellipse(cx, cy, 95 * s, 30 * s, CLOUD, 0.95)
        c.ellipse(cx - 55 * s, cy + 10 * s, 55 * s, 22 * s, CLOUD, 0.95)
        c.ellipse(cx + 58 * s, cy + 12 * s, 60 * s, 24 * s, CLOUD, 0.95)
    # rolling hills
    c.ellipse(180, 1180, 780, 420, HILL_FAR)
    c.ellipse(880, 1220, 820, 430, HILL_NEAR)
    c.ellipse(512, 1330, 1000, 420, (122, 196, 108))


def draw_flowers(c):
    petals = [(255, 183, 197), (255, 214, 120), (255, 255, 255),
              (196, 164, 255), (255, 150, 150)]
    for _ in range(46):
        x = rng.uniform(20, 1004)
        y = rng.uniform(760, 1000)
        s = rng.uniform(0.6, 1.3)
        col = rng.choice(petals)
        for k in range(5):
            a = k * 2 * math.pi / 5 - math.pi / 2
            c.ellipse(x + 7 * s * math.cos(a), y + 7 * s * math.sin(a),
                      6.5 * s, 6.5 * s, col)
        c.circle(x, y, 4.5 * s, (255, 196, 60))
    # grass blades
    for _ in range(90):
        x = rng.uniform(10, 1014)
        y = rng.uniform(745, 1015)
        h = rng.uniform(14, 34)
        lean = rng.uniform(-12, 12)
        c.disc_line(x, y, x + lean, y - h, 2.2, GRASS_DK, 0.9)


def fluff(c, cx, cy, rx, ry, n, rmin, rmax, rgb, alpha=1.0):
    """Tufts of fur around an outline."""
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        fx = cx + rx * math.cos(a) * rng.uniform(0.92, 1.02)
        fy = cy + ry * math.sin(a) * rng.uniform(0.92, 1.02)
        c.ellipse(fx, fy, rng.uniform(rmin, rmax), rng.uniform(rmin, rmax),
                  rgb, alpha)


def draw_dog(c):
    # ---- tail (behind body, right side, wagging up)
    c.ellipse(726, 786, 96, 58, CREAM_DK)
    c.ellipse(726, 786, 84, 48, CREAM)
    fluff(c, 726, 786, 88, 50, 14, 7, 13, WHITE, 0.9)
    c.ellipse(748, 748, 46, 30, WHITE, 0.95)

    # ---- haunches + body
    c.ellipse(512, 812, 218, 196, CREAM_DK)
    c.ellipse(512, 806, 206, 186, CREAM)
    c.ellipse(388, 880, 96, 84, CREAM)
    c.ellipse(636, 880, 96, 84, CREAM)
    # belly
    c.ellipse(512, 856, 128, 118, (255, 251, 240))
    fluff(c, 512, 806, 206, 186, 18, 6, 11, WHITE, 0.7)
    fluff(c, 512, 806, 206, 186, 10, 5, 8, CREAM_DK, 0.5)

    # ---- front legs + paws
    c.ellipse(438, 872, 58, 108, CREAM_DK)
    c.ellipse(586, 872, 58, 108, CREAM_DK)
    c.ellipse(438, 868, 50, 100, CREAM)
    c.ellipse(586, 868, 50, 100, CREAM)
    c.ellipse(438, 946, 62, 42, CREAM)
    c.ellipse(586, 946, 62, 42, CREAM)
    for px in (438, 586):
        c.disc_line(px - 16, 928, px - 16, 962, 2.5, FUR_SH, 0.8)
        c.disc_line(px + 16, 928, px + 16, 962, 2.5, FUR_SH, 0.8)

    # ---- ears (floppy, behind head)
    c.ellipse(342, 392, 66, 118, CREAM_DK)
    c.ellipse(682, 392, 66, 118, CREAM_DK)
    c.ellipse(342, 398, 54, 102, CREAM)
    c.ellipse(682, 398, 54, 102, CREAM)
    c.ellipse(344, 420, 28, 62, (248, 205, 180), 0.9)
    c.ellipse(680, 420, 28, 62, (248, 205, 180), 0.9)

    # ---- head
    c.ellipse(512, 470, 190, 178, CREAM_DK)
    c.ellipse(512, 466, 182, 170, CREAM)
    fluff(c, 512, 466, 182, 170, 18, 6, 11, WHITE, 0.7)
    # cheek fluff
    c.ellipse(356, 560, 52, 40, WHITE, 0.95)
    c.ellipse(668, 560, 52, 40, WHITE, 0.95)
    # forehead tuft
    c.ellipse(512, 308, 34, 18, WHITE, 0.95)
    c.ellipse(490, 302, 18, 12, WHITE, 0.95)
    c.ellipse(534, 302, 18, 12, WHITE, 0.95)

    # ---- blush
    c.ellipse(392, 556, 34, 20, PINK, 0.45)
    c.ellipse(632, 556, 34, 20, PINK, 0.45)

    # ---- eyes: big, glossy, looking up at the butterfly
    for ex in (442, 582):
        c.ellipse(ex, 452, 36, 44, INK)
        c.ellipse(ex, 448, 30, 38, (64, 42, 30))
        c.circle(ex - 12, 436, 12, WHITE)
        c.circle(ex + 10, 462, 5, WHITE, 0.9)
    # eyebrows
    c.arc(442, 396, 34, math.pi * 1.15, math.pi * 1.85, FUR_SH, 5, 0.9)
    c.arc(582, 396, 34, math.pi * 1.15, math.pi * 1.85, FUR_SH, 5, 0.9)

    # ---- muzzle, nose, mouth, tongue
    c.ellipse(476, 546, 52, 36, (255, 251, 240))
    c.ellipse(548, 546, 52, 36, (255, 251, 240))
    # nose: rounded triangle
    c.poly([(512, 500), (478, 534), (546, 534)], NOSE)
    c.ellipse(512, 522, 34, 18, NOSE)
    c.ellipse(500, 514, 10, 6, (255, 255, 255), 0.75)
    # mouth lines
    c.disc_line(512, 538, 512, 566, 4, NOSE, 0.95)
    c.arc(482, 556, 30, math.pi * 0.08, math.pi * 0.92, NOSE, 4, 0.95)
    c.arc(542, 556, 30, math.pi * 0.08, math.pi * 0.92, NOSE, 4, 0.95)
    # tongue lolling out
    c.ellipse(512, 622, 36, 56, PINK_DK)
    c.ellipse(512, 618, 30, 50, TONGUE)
    c.disc_line(512, 592, 512, 652, 2.5, PINK_DK, 0.8)
    c.ellipse(512, 664, 22, 10, (250, 160, 172), 0.9)

    # ---- red bow on the left ear
    c.poly([(338, 306), (272, 272), (276, 336)], BOW)
    c.poly([(338, 306), (404, 272), (400, 336)], BOW)
    c.poly([(338, 306), (272, 272), (276, 336)], BOW_DK, 0.25)
    c.circle(338, 306, 16, BOW_DK)
    c.circle(338, 306, 11, BOW)


def draw_butterfly(c):
    bx, by = 668, 388
    # wings (upper bigger, lower smaller), tilted
    c.ellipse(bx - 26, by - 18, 30, 22, BUTTERFLY_DK)
    c.ellipse(bx + 26, by - 18, 30, 22, BUTTERFLY_DK)
    c.ellipse(bx - 24, by - 16, 24, 17, BUTTERFLY)
    c.ellipse(bx + 24, by - 16, 24, 17, BUTTERFLY)
    c.ellipse(bx - 22, by + 14, 18, 13, BUTTERFLY_DK)
    c.ellipse(bx + 22, by + 14, 18, 13, BUTTERFLY_DK)
    c.ellipse(bx - 21, by + 13, 13, 9, (255, 214, 130))
    c.ellipse(bx + 21, by + 13, 13, 9, (255, 214, 130))
    # wing dots
    c.circle(bx - 26, by - 18, 6, WHITE, 0.85)
    c.circle(bx + 26, by - 18, 6, WHITE, 0.85)
    # body + antennae
    c.ellipse(bx, by, 6, 16, INK)
    c.arc(bx - 2, by - 12, 12, math.pi * 1.1, math.pi * 1.6, INK, 2, 0.9)
    c.arc(bx + 2, by - 12, 12, math.pi * 1.4, math.pi * 1.9, INK, 2, 0.9)


def draw_frame(c):
    # soft vignette: darken corners a touch
    for cx, cy in [(0, 0), (1024, 0), (0, 1024), (1024, 1024)]:
        c.ellipse(cx, cy, 420, 420, (120, 80, 40), 0.0)
    # thin warm border
    for t in range(10):
        a = 0.5 * (1 - t / 10)
        c.disc_line(8 + t, 8 + t, 1016 - t, 8 + t, 1.5, (255, 255, 255), a)
        c.disc_line(8 + t, 1016 - t, 1016 - t, 1016 - t, 1.5, (255, 255, 255), a)
        c.disc_line(8 + t, 8 + t, 8 + t, 1016 - t, 1.5, (255, 255, 255), a)
        c.disc_line(1016 - t, 8 + t, 1016 - t, 1016 - t, 1.5, (255, 255, 255), a)


# ---------------------------------------------------------------- PNG
def write_png(c, path):
    raw = bytearray()
    for y in range(c.h):
        raw.append(0)
        raw.extend(c.px[y * c.w * 3:(y + 1) * c.w * 3])
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out = os.environ.get("ENTRY_PNG", "/output/entry.png")
    c = Canvas(W, H)
    draw_background(c)
    draw_flowers(c)
    draw_dog(c)
    draw_butterfly(c)
    draw_frame(c)
    n = write_png(c, out)
    print(f"wrote {out} ({n} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
