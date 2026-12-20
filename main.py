#!/usr/bin/env python3
"""Procedural illustration: an innocent cat sitting on a keyboard.
Pure Python standard library, deterministic, no network.
Writes exactly one image: /output/entry.png (1024x1024)."""
import math, os, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

def blend(x, y, color, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            px[i], px[i+1], px[i+2] = color
        else:
            px[i]   = int(px[i]   * (1-a) + color[0] * a)
            px[i+1] = int(px[i+1] * (1-a) + color[1] * a)
            px[i+2] = int(px[i+2] * (1-a) + color[2] * a)

def lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i]-c1[i]) * t) for i in range(3))

def rect(x0, y0, x1, y1, color, a=1.0):
    for y in range(max(0,int(y0)), min(H,int(y1))):
        for x in range(max(0,int(x0)), min(W,int(x1))):
            blend(x, y, color, a)

def ellipse(cx, cy, rx, ry, color, a=1.0, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = int(max(rx, ry)) + 2
    for y in range(int(cy-R), int(cy+R)):
        for x in range(int(cx-R), int(cx+R)):
            dx, dy = x-cx, y-cy
            u = dx*cr + dy*sr
            v = -dx*sr + dy*cr
            if (u/rx)**2 + (v/ry)**2 <= 1.0:
                blend(x, y, color, a)

def polygon(points, color, a=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0,int(min(ys))), min(H,int(max(ys))+1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1,y1 = points[i]; x2,y2 = points[(i+1)%n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y-y1) * (x2-x1) / (y2-y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(max(0,int(nodes[i])), min(W,int(nodes[i+1])+1)):
                blend(x, y, color, a)

def thick_line(x1, y1, x2, y2, w, color, a=1.0):
    steps = int(max(abs(x2-x1), abs(y2-y1))) + 1
    for s in range(steps+1):
        t = s/steps
        ellipse(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, w/2, color, a)

def curve(p0, p1, p2, w, color, a=1.0):
    for s in range(121):
        t = s/120
        x = (1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0]
        y = (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1]
        ellipse(x, y, w/2, w/2, color, a)

def rounded_rect(x0, y0, x1, y1, r, color, a=1.0):
    rect(x0+r, y0, x1-r, y1, color, a)
    rect(x0, y0+r, x1, y1-r, color, a)
    for cx, cy in [(x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)]:
        ellipse(cx, cy, r, r, color, a)

# ---- background: cozy room, warm wall, desk ----
for y in range(H):
    t = y / H
    c = lerp((250, 226, 190), (238, 183, 140), t) if y < 700 else lerp((176, 118, 78), (128, 80, 50), (y-700)/324)
    rect(0, y, W, y+1, c)
# soft window light blob + picture frame shapes (no text)
ellipse(850, 180, 260, 200, (255, 244, 214), 0.55)
rounded_rect(70, 90, 300, 300, 18, (146, 96, 64))
rounded_rect(88, 108, 282, 282, 12, (214, 235, 226))
ellipse(185, 215, 70, 45, (120, 178, 140))
ellipse(150, 170, 34, 34, (250, 205, 92))
# desk edge
rect(0, 700, W, 716, (196, 138, 92))

# ---- keyboard in perspective ----
# shadow
ellipse(512, 905, 430, 62, (90, 52, 34), 0.35)
kb = [(120, 760), (904, 760), (962, 925), (62, 925)]
polygon(kb, (52, 54, 72))
polygon([(120,760),(904,760),(962,925),(62,925)], (52,54,72))
# top face inset
polygon([(140,775),(884,775),(932,908),(92,908)], (74,78,98))
# keys: rows with perspective widening
key_colors = [(232,234,240),(222,226,236),(236,238,244),(216,222,234)]
accent = [(245,166,120),(150,200,220),(170,220,180),(240,200,130)]
for row in range(5):
    y0 = 786 + row*25
    inset = 150 - row*7
    kw = (1024 - 2*inset) / 13
    for col in range(13):
        x0 = inset + col*kw
        c = accent[(row+col) % 4] if (row*13+col) % 9 == 4 else key_colors[(row+col) % 4]
        rounded_rect(x0+3, y0, x0+kw-3, y0+19, 5, c)
        rounded_rect(x0+7, y0+3, x0+kw-7, y0+9, 3, (255,255,255), 0.5)
# spacebar row
rounded_rect(300, 912-24, 724, 912-4, 7, (232,234,240))

# ---- cat body sitting on keyboard ----
fur      = (245, 158, 74)    # ginger
fur_dark = (214, 116, 48)
fur_lite = (255, 196, 128)
cream    = (255, 238, 214)
pink     = (244, 150, 160)

# tail curling around right side onto keys
curve((700,700),(880,760),(845,860), 64, fur)
curve((845,860),(820,905),(745,895), 58, fur)
for t in (0.55, 0.75, 0.92):
    pass
ellipse(760, 892, 34, 26, fur_dark)          # tail tip stripe
ellipse(838, 828, 30, 34, fur_dark, 0.85)    # tail stripe

# body
ellipse(512, 640, 215, 185, fur)
ellipse(512, 685, 140, 130, cream)           # belly
# body stripes
for i, (sx, sy) in enumerate([(360,560),(345,625),(665,560),(680,625)]):
    ellipse(sx, sy, 46, 16, fur_dark, 0.8, rot=0.5 if sx<512 else -0.5)
# haunches / feet on keys
ellipse(330, 790, 95, 55, fur)
ellipse(694, 790, 95, 55, fur)
ellipse(315, 818, 70, 34, cream)
ellipse(709, 818, 70, 34, cream)
for fx in (285, 315, 345, 679, 709, 739):   # toe beans lines
    thick_line(fx, 800, fx, 828, 5, (206,150,120))

# front leg reaching down, paw planted on keys (the crime scene)
thick_line(430, 690, 398, 830, 74, fur)
ellipse(398, 845, 58, 40, cream)             # paw on keys
for fx in (368, 398, 428):
    thick_line(fx, 828, fx, 856, 5, (206,150,120))
ellipse(398, 852, 20, 13, pink)              # paw pad
# other front paw tucked innocently
thick_line(600, 690, 628, 800, 74, fur)
ellipse(632, 812, 54, 36, cream)
for fx in (604, 632, 660):
    thick_line(fx, 796, fx, 822, 5, (206,150,120))

# ---- head: big, round, devastatingly innocent ----
ellipse(512, 400, 205, 178, fur)
# ears
polygon([(360,300),(330,150),(470,225)], fur)
polygon([(664,300),(694,150),(554,225)], fur)
polygon([(368,275),(352,185),(438,232)], pink)
polygon([(656,275),(672,185),(586,232)], pink)
# forehead stripes
for sx in (462, 512, 562):
    thick_line(sx, 240, sx, 292, 15, fur_dark)
thick_line(352, 380, 405, 392, 13, fur_dark)
thick_line(672, 380, 619, 392, 13, fur_dark)
# muzzle
ellipse(512, 478, 108, 72, cream)
# cheeks blush
ellipse(372, 470, 42, 26, pink, 0.55)
ellipse(652, 470, 42, 26, pink, 0.55)
# huge eyes glancing sideways (deny everything)
for ex in (425, 599):
    ellipse(ex, 400, 52, 62, (255,255,255))
    ellipse(ex+18, 404, 34, 46, (66, 140, 90))      # iris shifted right
    ellipse(ex+22, 406, 17, 30, (28, 30, 38))       # pupil
    ellipse(ex+8, 382, 12, 12, (255,255,255))       # sparkle
    ellipse(ex+30, 428, 6, 6, (255,255,255), 0.9)
    curve((ex-52,378),(ex,340),(ex+52,378), 9, fur_dark)  # upper lid line
# raised innocent brows
curve((378,318),(425,298),(472,318), 8, fur_dark)
curve((552,318),(599,298),(646,318), 8, fur_dark)
# nose + tiny 'who, me?' mouth
polygon([(492,455),(532,455),(512,478)], pink)
curve((512,478),(496,498),(472,492), 7, (150,84,70))
curve((512,478),(528,498),(552,492), 7, (150,84,70))
# whiskers
for (x1,y1,x2,y2) in [(400,462,268,438),(402,484,272,492),(404,504,292,540),
                      (624,462,756,438),(622,484,752,492),(620,504,732,540)]:
    thick_line(x1,y1,x2,y2,5,(255,250,240),0.95)
# stray keycap flipped beside paw (evidence, ignored)
polygon([(238,858),(300,846),(312,884),(250,896)], (245,166,120))
polygon([(248,862),(294,854),(302,880),(256,888)], (255,205,170))

# warm key-light glow behind the cat, softens the flat background
for r in range(420, 0, -12):
    ellipse(512, 430, r, int(r * 0.82), (255, 214, 160), a=0.004)

# gentle vignette
for y in range(H):
    for x in range(0, W, 4):
        d = math.hypot(x-512, y-512) / 724
        if d > 0.72:
            a = min(0.28, (d-0.72) * 0.55)
            for dx in range(4):
                blend(x+dx, y, (70, 40, 30), a)

def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y*W*3:(y+1)*W*3]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)

if __name__ == "__main__":
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    write_png(out)
    print(out)
