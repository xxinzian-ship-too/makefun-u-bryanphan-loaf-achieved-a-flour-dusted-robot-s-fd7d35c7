#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot's first sourdough.

Handwritten dec14 rewrite. Draws one 1024x1024 PNG with the Python
standard library only (small rasteriser + PNG encoder via zlib and
struct) and writes entry.png under $MAKEFUN_OUTPUT_DIR (/output).

Scene: a tiny kitchen robot, apron and face dusted white with flour,
one glowing eye squinting with pride, both arms hoisting a lopsided
sourdough loaf overhead. Warm kitchen, flour everywhere.
"""
import math
import os
import struct
import sys
import zlib

W = H = 1024
WALL = (250, 228, 196)
WALL_D = (240, 205, 165)
WOOD = (166, 110, 66)
WOOD_D = (130, 82, 46)
CREAM = (252, 248, 238)
INK = (38, 34, 44)
METAL = (168, 182, 196)
METAL_D = (110, 126, 144)
TEAL = (64, 160, 158)
RED = (214, 72, 64)
PINK = (248, 168, 188)
CRUST = (196, 128, 62)
CRUST_D = (150, 92, 40)
CRUMB = (244, 214, 160)
GLOW = (255, 214, 110)
GREEN = (96, 168, 96)
SKY = (186, 222, 240)
SACK = (226, 205, 170)
PIN = (222, 184, 130)
WHITE = (255, 255, 255)


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set_px(self, x, y, color, alpha=1.0):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            if alpha >= 1.0:
                self.px[i:i + 3] = bytes(color)
            else:
                for k in range(3):
                    self.px[i + k] = int(self.px[i + k] * (1 - alpha)
                                         + color[k] * alpha)

    def fill(self, color):
        self.px[:] = bytes(color) * (W * H)

    def rect(self, x0, y0, x1, y1, color, alpha=1.0):
        for y in range(int(y0), int(y1)):
            for x in range(int(x0), int(x1)):
                self.set_px(x, y, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set_px(x, y, color, alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def polygon(self, pts, color, alpha=1.0):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) / (y1 - y0) * (x1 - x0))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                for x in range(int(a), int(b) + 1):
                    self.set_px(x, y, color, alpha)

    def line(self, x0, y0, x1, y1, width, color, alpha=1.0):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
        for s in range(steps + 1):
            t = s / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                        width / 2, color, alpha)


def draw(c):
    c.fill(WALL)
    c.rect(0, 0, 1024, 180, WALL_D)
    # Window with morning light, left.
    c.rect(70, 90, 330, 380, CREAM)
    c.rect(90, 110, 310, 360, SKY)
    c.circle(255, 175, 42, GLOW)
    c.line(200, 110, 200, 360, 12, CREAM)
    c.line(90, 235, 310, 235, 12, CREAM)
    # Shelf with jars, right.
    c.rect(700, 300, 970, 322, WOOD)
    for jx, col in ((725, TEAL), (805, RED), (885, GREEN)):
        c.rect(jx, 215, jx + 58, 300, col)
        c.rect(jx - 3, 198, jx + 61, 218, INK)
        c.ellipse(jx + 29, 262, 16, 22, CREAM, alpha=0.55)
    # Hanging pans.
    for px in (430, 540, 650):
        c.line(px, 40, px, 105, 8, INK)
        c.circle(px, 150, 46, METAL_D)
        c.circle(px, 150, 34, METAL)
    # Counter, flour dusting everywhere.
    c.rect(0, 800, 1024, 1024, WOOD)
    c.rect(0, 800, 1024, 832, WOOD_D)
    for fx, fy, fr in ((180, 880, 90), (512, 930, 150), (830, 875, 100),
                       (350, 845, 60), (700, 845, 55)):
        c.ellipse(fx, fy, fr, fr * 0.28, CREAM, alpha=0.75)
    # Tipped flour sack, spilling.
    c.polygon([(95, 800), (215, 800), (240, 660), (120, 640)], SACK)
    c.polygon([(120, 640), (240, 660), (225, 700), (135, 685)], CREAM)
    c.ellipse(255, 795, 70, 20, CREAM)
    c.circle(160, 730, 26, RED)
    c.circle(160, 730, 15, CREAM)
    # Rolling pin and a proud little plant.
    c.line(790, 760, 950, 720, 34, PIN)
    c.line(762, 768, 800, 758, 16, WOOD_D)
    c.line(940, 722, 978, 712, 16, WOOD_D)
    c.polygon([(855, 640), (925, 640), (912, 560), (868, 560)], RED)
    for dx, dy in ((-28, -55), (0, -75), (28, -55)):
        c.line(890, 565, 890 + dx, 565 + dy, 10, GREEN)
        c.ellipse(890 + dx, 560 + dy, 20, 13, GREEN)
    # The robot, centre stage.
    cx = 512
    c.line(cx - 55, 720, cx - 70, 800, 30, METAL_D)
    c.line(cx + 55, 720, cx + 78, 800, 30, METAL_D)
    c.ellipse(cx - 78, 812, 46, 16, INK)
    c.ellipse(cx + 88, 812, 46, 16, INK)
    c.polygon([(cx - 130, 730), (cx + 130, 730),
               (cx + 105, 500), (cx - 105, 500)], TEAL)
    c.polygon([(cx - 92, 725), (cx + 92, 725),
               (cx + 72, 535), (cx - 72, 535)], CREAM)
    c.rect(cx - 72, 535, cx + 72, 560, PINK)
    for fx, fy, fr in ((cx - 40, 620, 34), (cx + 35, 675, 42),
                       (cx + 5, 580, 26), (cx - 60, 700, 24)):
        c.ellipse(fx, fy, fr, fr * 0.6, WHITE, alpha=0.85)
    c.circle(cx, 640, 17, RED)
    # Arms raised, hoisting the board.
    c.line(cx - 105, 540, cx - 215, 330, 34, METAL)
    c.line(cx + 105, 540, cx + 225, 318, 34, METAL)
    c.circle(cx - 105, 540, 30, METAL_D)
    c.circle(cx + 105, 540, 30, METAL_D)
    # Head dome, antenna with a flour puff, ear dials.
    c.ellipse(cx, 425, 125, 105, METAL)
    c.ellipse(cx, 425, 125, 105, CREAM, alpha=0.25)
    c.line(cx, 325, cx + 18, 262, 12, METAL_D)
    c.circle(cx + 20, 255, 20, RED)
    c.ellipse(cx + 20, 248, 26, 14, CREAM, alpha=0.9)
    c.circle(cx - 128, 430, 26, METAL_D)
    c.circle(cx + 128, 430, 26, METAL_D)
    c.circle(cx - 128, 430, 12, GLOW)
    c.circle(cx + 128, 430, 12, GLOW)
    # Face screen, flour-smeared.
    c.ellipse(cx, 435, 92, 72, INK)
    c.ellipse(cx - 38, 398, 40, 20, CREAM, alpha=0.5)
    c.ellipse(cx + 48, 468, 34, 16, CREAM, alpha=0.45)
    # One glowing eye wide with pride, the other squinting happily.
    c.circle(cx - 38, 428, 21, GLOW)
    c.circle(cx - 38, 428, 9, CREAM)
    c.line(cx + 18, 428, cx + 58, 420, 11, GLOW)
    for t in range(21):
        angle = math.pi * (0.15 + 0.7 * t / 20)
        c.circle(cx + 42 * math.cos(angle), 448 + 30 * math.sin(angle),
                 6, GLOW)
    c.ellipse(cx - 68, 462, 17, 10, PINK, alpha=0.8)
    c.ellipse(cx + 68, 462, 17, 10, PINK, alpha=0.8)
    # Lopsided loaf on its board, held overhead.
    c.polygon([(cx - 270, 322), (cx + 285, 292),
               (cx + 290, 319), (cx - 265, 349)], WOOD)
    c.ellipse(cx + 10, 238, 225, 88, CRUST)
    c.ellipse(cx + 150, 268, 100, 58, CRUST)
    c.ellipse(cx - 120, 253, 105, 62, CRUST_D, alpha=0.55)
    c.ellipse(cx + 5, 202, 180, 54, CRUMB, alpha=0.85)
    for sx, sy in ((-130, 208), (-45, 188), (45, 185), (130, 198)):
        c.line(cx + sx - 32, sy + 14, cx + sx + 32, sy - 14, 13, CREAM)
    c.ellipse(cx + 248, 305, 26, 44, CRUMB)
    c.circle(cx + 248, 352, 15, CRUMB)
    for fx, fy in ((cx - 170, 268), (cx + 185, 238)):
        c.ellipse(fx, fy, 30, 20, CREAM, alpha=0.8)
    for fx, fy, fr in ((250, 300, 22), (790, 250, 26), (700, 150, 18),
                       (320, 180, 16), (855, 420, 20)):
        c.circle(fx, fy, fr, CREAM, alpha=0.65)
        c.circle(fx + fr, fy + 8, fr * 0.7, CREAM, alpha=0.55)
    for sx, sy in ((215, 430), (815, 350), (760, 500), (255, 560)):
        c.line(sx - 22, sy, sx + 22, sy, 8, GLOW)
        c.line(sx, sy - 22, sx, sy + 22, 8, GLOW)


def png_bytes(rgb):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    canvas = Canvas()
    draw(canvas)
    data = png_bytes(bytes(canvas.px))
    if len(data) > 1024 * 1024:
        print(f"error: PNG is {len(data)} bytes, over 1 MiB", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    staging = target + ".tmp"
    with open(staging, "wb") as handle:
        handle.write(data)
    os.chmod(staging, 0o644)
    os.replace(staging, target)
    print(f"wrote {target} ({len(data)} bytes, {W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# Revision 2026-12-14: handwritten rewrite, scene unchanged.
