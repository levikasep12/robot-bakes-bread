"""Draw a friendly flour-dusted robot holding a lopsided sourdough loaf.

Deterministic, standard library only: a tiny rasteriser (shapes painted
into a pixel buffer) plus a hand-rolled PNG encoder (zlib + struct).
Writes /output/entry.png, 1024x1024, independent of the working directory.
"""

import math
import struct
import zlib
from pathlib import Path

W = H = 1024
buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            buf[i + k] = int(buf[i + k] * (1 - a) + c[k] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        seg = bytes(c) * (min(W, x1) - max(0, x0))
        buf[row + max(0, x0) * 3: row + max(0, x0) * 3 + len(seg)] = seg


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, c)


def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                if a >= 1.0:
                    px(x, y, c)
                else:
                    blend(x, y, c, a)
            elif d <= 1.04:  # one soft edge step
                blend(x, y, c, a * 0.45)


def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)


def line(x0, y0, x1, y1, w, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        t = s / steps
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), w // 2, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        for i in range(len(points)):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % len(points)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, c)


def star(cx, cy, r, c):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((int(cx + rad * math.cos(ang)),
                    int(cy + rad * math.sin(ang))))
    poly(pts, c)


def heart(cx, cy, s, c):
    circle(cx - s // 2, cy - s // 3, s // 2, c)
    circle(cx + s // 2, cy - s // 3, s // 2, c)
    poly([(cx - s, cy - s // 4), (cx + s, cy - s // 4), (cx, cy + s)], c)


# palette
CREAM = (255, 243, 219)
WALL = (250, 222, 178)
WALL2 = (244, 199, 148)
WOOD = (176, 113, 66)
WOOD_D = (140, 84, 46)
TEAL = (64, 178, 178)
TEAL_D = (38, 128, 140)
MINT = (190, 238, 226)
CORAL = (245, 110, 92)
PINK = (252, 176, 168)
NAVY = (38, 48, 74)
CRUST = (214, 144, 70)
CRUST_D = (176, 104, 44)
CRUMB = (252, 228, 178)
WHITE = (255, 253, 248)
GOLD = (252, 196, 72)


def scene():
    # warm kitchen wall with a soft vertical gradient + tile lines
    for y in range(H):
        t = y / H
        c = tuple(int(WALL[k] * (1 - t) + WALL2[k] * t) for k in range(3))
        rect(0, y, W, y + 1, c)
    for x in range(0, W, 128):
        rect(x, 0, x + 3, 760, (238, 196, 150))
    for y in range(0, 760, 128):
        rect(0, y, W, y + 3, (238, 196, 150))

    # round window with morning sky, top left
    circle(185, 190, 128, WOOD_D)
    circle(185, 190, 112, (168, 220, 240))
    circle(140, 150, 34, GOLD)
    ellipse(225, 215, 62, 24, WHITE)
    ellipse(150, 245, 52, 20, WHITE)
    rect(180, 78, 190, 302, WOOD_D)
    rect(73, 185, 297, 195, WOOD_D)

    # hanging lamp, top right
    rect(838, 0, 846, 110, NAVY)
    poly([(760, 210), (924, 210), (872, 105), (812, 105)], CORAL)
    circle(842, 222, 26, (255, 226, 140))
    ellipse(842, 300, 150, 70, (255, 230, 160), 0.28)

    # shelf with jars, right
    rect(700, 392, 985, 410, WOOD)
    for jx, jc in ((735, TEAL), (812, CORAL), (888, GOLD)):
        rrect(jx, 318, jx + 58, 392, 10, jc)
        rect(jx + 6, 306, jx + 52, 320, WOOD_D)
        ellipse(jx + 29, 360, 16, 22, WHITE, 0.35)

    # bunting across the top
    line(0, 40, 512, 96, 5, NAVY)
    line(512, 96, 1024, 30, 5, NAVY)
    cols = [CORAL, GOLD, TEAL, PINK]
    for i in range(9):
        x = 60 + i * 112
        y = 52 + int(38 * math.sin(i / 8 * math.pi))
        poly([(x, y), (x + 52, y + 4), (x + 26, y + 58)], cols[i % 4])

    # floor + counter the robot stands behind
    rect(0, 880, W, H, (222, 170, 120))
    rrect(70, 742, 954, 800, 18, WOOD)
    rect(70, 742, 954, 758, (198, 134, 82))
    rect(105, 800, 919, 1024, WOOD_D)
    for x in (300, 512, 724):
        rect(x, 800, x + 6, 1024, (118, 70, 38))

    # flour sack (left) and mixing bowl (right) on the counter
    poly([(150, 745), (168, 640), (262, 640), (282, 745)], (238, 222, 196))
    rrect(160, 622, 272, 652, 12, (222, 200, 168))
    ellipse(216, 700, 34, 26, CRUST)
    line(196, 692, 236, 692, 7, CRUMB)
    ellipse(800, 735, 88, 34, TEAL_D)
    ellipse(800, 722, 88, 26, TEAL)
    ellipse(800, 718, 70, 18, CRUMB)
    line(838, 718, 902, 648, 13, WOOD)
    circle(906, 644, 15, WOOD)

    # ---- the robot ----
    # little legs + shoes peeking under the counter edge is hidden;
    # body rises behind the counter
    rrect(338, 505, 686, 790, 80, TEAL)
    ellipse(512, 680, 105, 100, MINT)        # belly panel
    circle(512, 545, 27, GOLD)               # chest dial above loaf
    circle(512, 545, 17, CREAM)
    line(512, 545, 526, 533, 7, CORAL)
    for bx in (408, 616):                    # shoulder bolts
        circle(bx, 548, 12, GOLD)

    # arms reaching forward to hold the loaf up proudly
    line(362, 585, 292, 672, 54, TEAL_D)
    line(662, 585, 732, 652, 54, TEAL_D)

    # head: rounded dome, ear caps, antenna
    rrect(382, 268, 642, 545, 95, TEAL)
    rrect(404, 292, 620, 520, 80, CREAM)     # face screen
    circle(372, 410, 34, CORAL)
    circle(652, 410, 34, CORAL)
    circle(372, 410, 16, GOLD)
    circle(652, 410, 16, GOLD)
    line(512, 272, 512, 205, 12, TEAL_D)
    star(512, 182, 34, GOLD)

    # tilted chef hat
    ellipse(452, 262, 105, 58, WHITE)
    circle(395, 228, 52, WHITE)
    circle(462, 205, 62, WHITE)
    circle(525, 232, 48, WHITE)
    rrect(368, 252, 545, 300, 16, (240, 238, 232))

    # face: big shiny eyes looking up at the loaf, proud open smile
    for ex in (462, 562):
        ellipse(ex, 398, 34, 44, NAVY)
        circle(ex + 11, 382, 12, WHITE)
        circle(ex - 10, 414, 6, WHITE)
    ellipse(420, 462, 30, 17, PINK)          # cheeks
    ellipse(604, 462, 30, 17, PINK)
    ellipse(512, 468, 34, 26, NAVY)          # open smile
    ellipse(512, 452, 36, 18, CREAM)         # carve top -> crescent grin
    ellipse(512, 484, 18, 9, CORAL)          # tongue

    # ---- the hilariously lopsided loaf, held high ----
    # asymmetric blob: fat left cheek, droopy right end, tall bump
    ellipse(512, 668, 198, 92, CRUST_D)      # shadowed base
    ellipse(452, 640, 152, 92, CRUST)
    ellipse(602, 660, 112, 70, CRUST)
    ellipse(512, 588, 88, 58, CRUST)         # proud tall bump
    ellipse(678, 692, 54, 40, CRUST)         # droopy end
    ellipse(465, 618, 108, 50, (228, 164, 92))   # top highlight
    ellipse(518, 574, 50, 27, (238, 182, 108))
    # scoring slashes: short curved cuts, not chopsticks
    for sx, sy in ((425, 622), (512, 592), (592, 632)):
        for t in range(-30, 31, 3):
            circle(sx + t, sy - t // 3 + (t * t) // 90, 8, CRUMB)
            circle(sx + t, sy - t // 3 + (t * t) // 90, 3, (240, 205, 140))
    # a crack with steam curls
    for sx in (425, 540, 635):
        for t in range(38):
            x = sx + int(14 * math.sin(t / 9))
            blend(x, 522 - t * 2, WHITE, 0.5)
            blend(x + 3, 522 - t * 2, WHITE, 0.3)
    heart(512, 752, 22, CORAL)               # belly heart under loaf

    # oven mitts gripping the loaf ends
    circle(292, 682, 44, CORAL)
    circle(730, 660, 44, CORAL)
    circle(264, 652, 22, CORAL)
    circle(758, 632, 22, CORAL)
    ellipse(292, 672, 28, 18, PINK)
    ellipse(730, 650, 28, 18, PINK)

    # flour dust: on hat, face, body, counter (fixed pseudo-random spots)
    spots = [(430, 215), (500, 240), (455, 330), (585, 345), (415, 500),
             (620, 505), (450, 585), (590, 735), (480, 745), (360, 720),
             (665, 720), (512, 300), (395, 430), (635, 445)]
    for i, (x, y) in enumerate(spots):
        circle(x, y, 6 + (i * 5) % 8, WHITE, 0.55)
        circle(x + 18, y + 10, 3 + (i * 3) % 5, WHITE, 0.45)
    for x in range(120, 920, 47):            # dusting along the counter
        ellipse(x, 752 + (x * 13) % 26, 26, 7, WHITE, 0.5)
    # flour handprint on the belly
    circle(452, 690, 17, WHITE, 0.8)
    for dx in (-18, -6, 6, 18):
        circle(452 + dx, 662, 7, WHITE, 0.8)

    # sparkles + hearts of pride
    for x, y, r in ((300, 300, 22), (740, 300, 26), (820, 470, 20),
                    (215, 480, 18), (700, 150, 18)):
        star(x, y, r, GOLD)
    heart(318, 395, 24, CORAL)
    heart(712, 415, 20, PINK)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    if len(png) > 1024 * 1024:
        raise ValueError("PNG over the 1 MiB gate")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def main() -> None:
    scene()
    write_png(Path("/output/entry.png"))


if __name__ == "__main__":
    main()
