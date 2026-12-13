#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M. -- donut interrogation.

Pure Python standard library. A small scanline rasterizer draws the scene
at 2x and box-downsamples to 1024x1024, then encodes PNG by hand
(zlib + struct). No third-party packages, no network, no input files.
"""
import math
import os
import random
import struct
import zlib

S = 2                 # supersampling factor
W = 1024 * S
H = 1024 * S

rows = [bytearray(W * 3) for _ in range(H)]


def _span(y, x0, x1, col):
    if y < 0 or y >= H:
        return
    if x0 < 0:
        x0 = 0
    if x1 >= W:
        x1 = W - 1
    if x1 < x0:
        return
    r = rows[y]
    a = x0 * 3
    b = (x1 + 1) * 3
    r[a:b] = bytes(col) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, col):
    xa, xb = int(x0 * S), int(x1 * S)
    for y in range(int(y0 * S), int(y1 * S) + 1):
        _span(y, xa, xb, col)


def ellipse(cx, cy, rx, ry, col):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    y0, y1 = int(cy - ry), int(cy + ry)
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry
        if t < -1.0 or t > 1.0:
            continue
        dx = rx * math.sqrt(1.0 - t * t)
        _span(y, int(cx - dx), int(cx + dx), col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def polygon(pts, col):
    p = [(x * S, y * S) for x, y in pts]
    ys = [q[1] for q in p]
    y0, y1 = int(min(ys)), int(max(ys))
    n = len(p)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, y1e = p[i]
            x2, y2e = p[(i + 1) % n]
            if (y1e <= y < y2e) or (y2e <= y < y1e):
                xs.append(x1 + (y - y1e) * (x2 - x1) / (y2e - y1e))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(y, int(xs[i]), int(xs[i + 1]), col)


def line(x1, y1, x2, y2, width, col):
    dx, dy = x2 - x1, y2 - y1
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * width / 2.0, dx / ln * width / 2.0
    polygon([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
             (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], col)
    circle(x1, y1, width / 2.0, col)
    circle(x2, y2, width / 2.0, col)


def ring(cx, cy, rx, ry, thick, col):
    # outline by stamping small circles along the ellipse path
    steps = max(48, int(2 * math.pi * max(rx, ry) / max(2.0, thick * 0.45)))
    for i in range(steps):
        a = 2 * math.pi * i / steps
        circle(cx + rx * math.cos(a), cy + ry * math.sin(a), thick / 2.0, col)


# ---------------------------------------------------------------- palette
BG_TOP = (7, 18, 38)
BG_BOT = (13, 34, 58)
WALL = (10, 26, 48)
CONE = (134, 110, 58)        # warm light, muted against the dark fridge
CONE_IN = (182, 152, 84)
SHELF = (28, 52, 78)
SHELF_TOP = (44, 76, 106)
BOTTLE = (16, 40, 58)
BOTTLE2 = (20, 52, 66)
DARK = (5, 9, 20)          # interrogator silhouettes
DARK_EDGE = (38, 58, 92)
PLATE = (238, 240, 244)
PLATE_IN = (205, 214, 226)
DOUGH = (216, 142, 62)
DOUGH_DK = (166, 98, 38)
CRUMB = (246, 220, 166)
FROST = (244, 92, 158)
FROST_LT = (255, 132, 186)
FROST_DK = (205, 58, 122)
HOLE = (74, 32, 22)
WHITE = (252, 252, 250)
INK = (18, 16, 28)
SWEAT = (140, 216, 255)
BULB = (255, 232, 150)
CLOCK_FACE = (240, 238, 222)


def background():
    for y in range(H):
        t = y / H
        col = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t)
                    for i in range(3))
        _span(y, 0, W - 1, col)
    # fridge side walls
    rect(0, 0, 46, 1024, WALL)
    rect(978, 0, 1024, 1024, WALL)
    rect(46, 0, 54, 1024, (22, 46, 72))
    rect(970, 0, 978, 1024, (22, 46, 72))
    # faint back shelf lines
    rect(54, 268, 970, 278, (18, 40, 64))
    rect(54, 700, 970, 708, (16, 36, 58))


def light_cone():
    polygon([(424, 84), (600, 84), (930, 858), (94, 858)], CONE)
    polygon([(462, 84), (562, 84), (836, 858), (188, 858)], CONE_IN)
    # pool of light on the shelf
    ellipse(512, 856, 380, 34, (204, 172, 100))


def bottles():
    # left: milk bottle silhouette
    rect(84, 560, 150, 826, BOTTLE)
    polygon([(84, 560), (150, 560), (134, 512), (100, 512)], BOTTLE)
    rect(100, 486, 134, 514, BOTTLE2)
    rect(96, 620, 138, 716, (24, 58, 80))
    # left small jar
    rect(162, 690, 226, 826, BOTTLE2)
    rect(158, 668, 230, 692, BOTTLE)
    ellipse(194, 748, 20, 34, (30, 68, 84))
    # right: tall bottle + jar
    rect(872, 540, 940, 826, BOTTLE)
    polygon([(872, 540), (940, 540), (922, 492), (890, 492)], BOTTLE)
    rect(890, 466, 922, 494, BOTTLE2)
    rect(884, 606, 928, 706, (24, 58, 80))
    rect(796, 700, 862, 826, BOTTLE2)
    rect(792, 678, 866, 702, BOTTLE)
    ellipse(829, 758, 19, 30, (34, 72, 88))


def shelf_and_plate():
    # shelf slab the plate sits on
    rect(54, 828, 970, 846, SHELF_TOP)
    rect(54, 846, 970, 884, SHELF)
    rect(54, 884, 970, 892, (16, 34, 54))
    # drawer hint below
    rect(150, 930, 874, 938, (20, 42, 66))
    rect(452, 958, 572, 968, (24, 50, 76))
    # plate shadow + plate
    ellipse(512, 812, 352, 62, (40, 36, 30))
    ellipse(512, 796, 348, 66, PLATE)
    ellipse(512, 792, 286, 50, PLATE_IN)
    ellipse(512, 788, 250, 40, PLATE)


def fork():
    # handle from the left edge, head + tines aimed at the donut
    line(-30, 268, 150, 404, 46, DARK)
    line(-30, 255, 150, 391, 7, DARK_EDGE)
    # neck / head block
    polygon([(128, 352), (192, 388), (184, 486), (118, 452)], DARK)
    # four tines fanning toward the donut's left side
    for i, (tx, ty) in enumerate([(286, 382), (300, 424),
                                  (302, 466), (290, 508)]):
        bx = 180 - i * 3
        by = 392 + i * 30
        line(bx, by, tx, ty, 19, DARK)


def knife():
    # handle from the right edge
    line(1054, 736, 896, 656, 50, DARK)
    line(1054, 721, 896, 641, 7, DARK_EDGE)
    circle(902, 652, 32, DARK)
    # big blade, tip pointing at the donut's lower right
    polygon([(712, 572), (888, 604), (902, 692), (796, 674),
             (738, 622)], (24, 36, 58))
    polygon([(712, 572), (888, 604), (892, 630), (744, 600)], (74, 98, 138))
    line(712, 572, 888, 604, 7, (140, 168, 205))


def donut():
    cx, cy, r = 512, 512, 262
    # drop shadow on plate
    ellipse(cx, 800, 168, 16, (170, 152, 126))
    # body outline + dough
    circle(cx, cy, r + 7, DOUGH_DK)
    circle(cx, cy, r, DOUGH)
    # toasted shading crescent at the bottom
    ellipse(cx, cy + 150, 218, 104, (196, 118, 48))
    ellipse(cx, cy + 128, 222, 106, DOUGH)
    # frosting: main cap shifted up, drips along its lower edge
    circle(cx, cy - 26, r - 18, FROST_DK)
    circle(cx, cy - 34, r - 18, FROST)
    rng = random.Random(300)
    for i in range(9):
        a = math.radians(18 + i * 18)          # lower arc, left to right
        dx = (r - 46) * math.cos(a)
        dy = (r - 46) * math.sin(a)
        drip = 34 + (i % 3) * 16
        ellipse(cx + dx, cy - 30 + dy + drip * 0.35, 40, 34 + drip * 0.5,
                FROST)
    # frosting highlight
    ellipse(cx - 108, cy - 150, 96, 52, FROST_LT)
    ellipse(cx - 108, cy - 150, 70, 36, (255, 158, 202))

    sprinkles(cx, cy, r)
    face(cx, cy)
    sweat(cx, cy)
    crumbs()
    bite(cx, cy, r)


def sprinkles(cx, cy, r):
    rng = random.Random(31337)
    cols = [(255, 224, 64), (64, 224, 255), (120, 255, 140),
            (255, 255, 255), (150, 110, 255), (255, 150, 60)]
    placed = 0
    tries = 0
    while placed < 86 and tries < 900:
        tries += 1
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(96, r - 44)
        x = cx + d * math.cos(a)
        y = cy - 30 + d * math.sin(a)
        if y > cy + 168:                       # stay on the frosting
            continue
        if math.hypot(x - (cx - 96), y - (cy - 78)) < 86:   # left eye
            continue
        if math.hypot(x - (cx + 96), y - (cy - 78)) < 86:   # right eye
            continue
        if math.hypot(x - cx, y - (cy + 42)) < 104:          # mouth hole
            continue
        if math.hypot(x - (cx + 196), y - (cy - 176)) < 118:  # bite
            continue
        ang = rng.uniform(0, math.pi)
        ln = rng.uniform(15, 24)
        line(x - ln / 2 * math.cos(ang), y - ln / 2 * math.sin(ang),
             x + ln / 2 * math.cos(ang), y + ln / 2 * math.sin(ang),
             9, cols[placed % len(cols)])
        placed += 1


backdrop = None


def bite(cx, cy, r):
    # scalloped bite out of the upper-right edge: erase back to the
    # backdrop saved before the donut, then a cream crumb rim inside
    # three tooth scallops along the upper-right rim
    cuts = []
    for ang_deg, rr in [(-72, 54), (-46, 68), (-20, 56)]:
        a = math.radians(ang_deg)
        cuts.append((cx + (r + 14) * math.cos(a),
                     cy + (r + 14) * math.sin(a), rr))
    for x, y, rr in cuts:
        ccx, ccy, crr = x * S, y * S, rr * S
        for yy in range(int(ccy - crr), int(ccy + crr) + 1):
            if yy < 0 or yy >= H:
                continue
            t = (yy - ccy) / crr
            dx = crr * math.sqrt(max(0.0, 1.0 - t * t))
            x0 = max(0, int(ccx - dx))
            x1 = min(W - 1, int(ccx + dx))
            rows[yy][x0 * 3:(x1 + 1) * 3] = backdrop[yy][x0 * 3:(x1 + 1) * 3]
    # crumb rim: dark outline stamps then cream stamps just inside,
    # only where the point lies inside the donut, outside other cuts
    for i, (x, y, rr) in enumerate(cuts):
        for k in range(140):
            a = 2 * math.pi * k / 140
            px, py = x + (rr - 3) * math.cos(a), y + (rr - 3) * math.sin(a)
            if math.hypot(px - cx, py - cy) > r - 4:
                continue
            if any(j != i and math.hypot(px - ox, py - oy) < orr - 3
                   for j, (ox, oy, orr) in enumerate(cuts)):
                continue
            circle(px, py, 12, DOUGH_DK)
    for i, (x, y, rr) in enumerate(cuts):
        for k in range(140):
            a = 2 * math.pi * k / 140
            px, py = x + (rr - 9) * math.cos(a), y + (rr - 9) * math.sin(a)
            if math.hypot(px - cx, py - cy) > r - 4:
                continue
            if any(j != i and math.hypot(px - ox, py - oy) < orr - 3
                   for j, (ox, oy, orr) in enumerate(cuts)):
                continue
            circle(px, py, 9, CRUMB)


def face(cx, cy):
    # worried brows, slanted up toward the middle
    line(cx - 160, cy - 168, cx - 50, cy - 204, 20, INK)
    line(cx + 160, cy - 168, cx + 50, cy - 204, 20, INK)
    # big eyes, pupils glancing up-right at the bite
    for ex in (cx - 96, cx + 96):
        ellipse(ex, cy - 78, 62, 72, INK)
        ellipse(ex, cy - 78, 54, 64, WHITE)
        circle(ex + 24, cy - 106, 27, INK)
        circle(ex + 33, cy - 116, 9, WHITE)
    # the donut hole is the open, gasping mouth
    ellipse(cx, cy + 46, 84, 92, DOUGH_DK)
    ellipse(cx, cy + 46, 74, 82, HOLE)
    ellipse(cx, cy + 96, 46, 30, (232, 110, 130))   # tongue
    ellipse(cx - 22, cy + 8, 30, 20, (110, 54, 36))  # mouth shading


def sweat(cx, cy):
    drops = [(cx - 176, cy - 262, 24), (cx - 262, cy - 196, 26),
             (cx + 238, cy + 6, 26), (cx - 258, cy + 30, 22)]
    for x, y, rr in drops:
        polygon([(x, y - rr * 1.9), (x - rr * 0.82, y + rr * 0.4),
                 (x + rr * 0.82, y + rr * 0.4)], SWEAT)
        circle(x, y + rr * 0.35, rr * 0.85, SWEAT)
        circle(x - rr * 0.3, y + rr * 0.1, rr * 0.28, WHITE)


def crumbs():
    for x, y, rr in [(700, 798, 13), (742, 812, 10), (664, 820, 9),
                     (300, 812, 10), (262, 798, 8)]:
        circle(x, y, rr, CRUMB)
        circle(x + rr * 0.4, y - rr * 0.3, rr * 0.45, DOUGH)


def clock():
    cx, cy, r = 884, 142, 76
    circle(cx, cy, r + 8, DARK)
    circle(cx, cy, r, CLOCK_FACE)
    for i in range(12):
        a = 2 * math.pi * i / 12
        x1, y1 = cx + (r - 16) * math.sin(a), cy - (r - 16) * math.cos(a)
        x2, y2 = cx + (r - 6) * math.sin(a), cy - (r - 6) * math.cos(a)
        line(x1, y1, x2, y2, 6 if i % 3 else 9, INK)
    line(cx, cy, cx, cy - 52, 11, INK)        # minute hand: straight up
    line(cx, cy, cx + 40, cy, 13, INK)        # hour hand: on the 3
    circle(cx, cy, 10, (205, 58, 72))


def bulb():
    rect(478, 0, 546, 34, (30, 34, 48))
    rect(488, 34, 536, 52, (70, 76, 96))
    circle(512, 92, 58, (255, 214, 110))
    circle(512, 92, 44, BULB)
    circle(512, 92, 28, (255, 248, 214))
    # short rays
    for a_deg in (200, 235, 270, 305, 340):
        a = math.radians(a_deg)
        line(512 + 70 * math.cos(a), 92 + 70 * math.sin(a),
             512 + 92 * math.cos(a), 92 + 92 * math.sin(a),
             8, (255, 214, 110))


def render():
    background()
    light_cone()
    bottles()
    shelf_and_plate()
    global backdrop
    backdrop = [bytearray(r) for r in rows]
    donut()
    fork()
    knife()
    clock()
    bulb()


def downsample():
    out = []
    for y in range(1024):
        r0 = rows[2 * y]
        r1 = rows[2 * y + 1]
        line_b = bytearray(1024 * 3)
        for x in range(1024):
            i = x * 6
            j = x * 3
            line_b[j] = (r0[i] + r0[i + 3] + r1[i] + r1[i + 3]) >> 2
            line_b[j + 1] = (r0[i + 1] + r0[i + 4] + r1[i + 1] + r1[i + 4]) >> 2
            line_b[j + 2] = (r0[i + 2] + r0[i + 5] + r1[i + 2] + r1[i + 5]) >> 2
        out.append(bytes(line_b))
    return out


def png_bytes(scanlines):
    raw = b"".join(b"\x00" + ln for ln in scanlines)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def main():
    render()
    data = png_bytes(downsample())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
