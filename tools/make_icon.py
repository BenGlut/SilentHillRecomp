#!/usr/bin/env python3
"""make_icon.py: draws this project's own icon (a road and a lone street lamp fading into fog, with snow) into assets/psxrecomp.png
and .ico, the names the build reads. Drawn here, shape by shape: no picture, logo or character of the game is used. Needs nothing but Python."""
import math
import os
import random
import struct
import zlib

N = 1024
img = [bytearray(4 * N) for _ in range(N)]
FOG = (132, 122, 142)


def mix(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def span(y, a, b, colour, cover=1.0):
    """Paint columns a..b of row y; `cover` below 1 lets what is there show through. Only inside the icon's shape."""
    for x in range(max(0, round(a)), min(N, round(b))):
        p = img[y]
        if cover < 1.0:
            if p[4 * x + 3]:
                p[4 * x:4 * x + 3] = bytes(mix(p[4 * x:4 * x + 3], colour, cover))
        else:
            p[4 * x:4 * x + 4] = bytes((*colour, 255))


def fill(points, colour, to=None, inside=True):
    """Fill a polygon; with `to`, shade from colour at its top to `to` at its bottom."""
    top, bottom = min(y for _, y in points), max(y for _, y in points)
    for y in range(max(0, int(top)), min(N, int(bottom))):
        xs = sorted(x0 + (y + 0.5 - y0) * (x1 - x0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1])
                    if (y0 <= y + 0.5) != (y1 <= y + 0.5))
        c = mix(colour, to, (y - top) / (bottom - top)) if to else colour
        for a, b in zip(xs[::2], xs[1::2]):
            if inside:                                  # keep to the rounded square already painted
                row = img[y]
                a, b = max(a, next((x for x in range(N) if row[4 * x + 3]), N)), min(b, next((x + 1 for x in range(N - 1, -1, -1) if row[4 * x + 3]), 0))
            span(y, a, b, c)


def disc(cx, cy, radius, colour, cover, soft=0.0):
    """A round spot; `soft` fades it towards its edge."""
    for y in range(max(0, int(cy - radius)), min(N, int(cy + radius))):
        for x in range(max(0, int(cx - radius)), min(N, int(cx + radius))):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy) / radius
            if d < 1:
                span(y, x, x + 1, colour, cover * (1 - d) ** soft)


def rounded(radius):
    r = radius
    arc = lambda cx, cy, a0: [(cx + r * math.cos(math.radians(a0 + k * 6)), cy + r * math.sin(math.radians(a0 + k * 6))) for k in range(16)]
    return arc(r, r, 180) + arc(N - r, r, 270) + arc(N - r, N - r, 0) + arc(r, N - r, 90)


fill(rounded(200), (62, 56, 76), to=(150, 138, 156), inside=False)                   # the grey-violet sky
fill([(0, 610), (N, 610), (N, N), (0, N)], (112, 104, 118), to=(30, 30, 38))         # the ground
fill([(486, 610), (538, 610), (900, N), (124, N)], (100, 94, 110), to=(16, 17, 23))  # the road
for y0, y1 in ((640, 668), (712, 764), (828, 916), (980, N)):                        # its broken middle line
    w = lambda y: 2 + (y - 610) * 0.055
    fill([(512 - w(y0), y0), (512 + w(y0), y0), (512 + w(y1), y1), (512 - w(y1), y1)], (188, 176, 150))
fill([(736, 236), (766, 236), (778, 850), (746, 850)], (26, 24, 32))                 # the lamp post
fill([(596, 236), (766, 226), (766, 250), (596, 262)], (26, 24, 32))                 # its arm
disc(608, 300, 170, (255, 214, 140), 0.75, soft=1.6)                                 # the light in the fog
fill([(572, 250), (644, 250), (664, 296), (552, 296)], (26, 24, 32))                 # the shade
disc(608, 300, 30, (255, 236, 190), 1.0, soft=0.4)
for y in range(470, 790):                                                            # a bank of fog across the horizon
    k = max(0.0, 1 - abs(y - 610) / (140 if y < 610 else 180))
    span(y, 0, N, FOG, 0.92 * k ** 1.4)
random.seed(1999)
for _ in range(90):                                                                  # snow
    disc(random.uniform(40, N - 40), random.uniform(40, N - 40), random.choice((5, 7, 7, 9, 13)), (236, 236, 244), random.uniform(0.45, 0.95), soft=0.3)


def png(size):
    k = N // size
    rows = []
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            r = g = b = a = 0
            for j in range(k):
                p = img[y * k + j][4 * x * k:4 * (x + 1) * k]
                r += sum(p[0::4]); g += sum(p[1::4]); b += sum(p[2::4]); a += sum(p[3::4])
            row += bytes((r * 255 // a, g * 255 // a, b * 255 // a, a // (k * k))) if a else bytes(4)
        rows.append(bytes(row))
    chunk = lambda kind, data: struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(b''.join(rows), 9)) + chunk(b'IEND', b'')


assets = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
sizes = (16, 32, 64, 128, 256)
parts = [png(s) for s in sizes]
with open(os.path.join(assets, 'psxrecomp.png'), 'wb') as f:
    f.write(parts[-1])
with open(os.path.join(assets, 'psxrecomp.ico'), 'wb') as f:
    f.write(struct.pack('<HHH', 0, 1, len(sizes)))
    at = 6 + 16 * len(sizes)
    for s, p in zip(sizes, parts):
        f.write(struct.pack('<BBBBHHII', s % 256, s % 256, 0, 0, 1, 32, len(p), at))
        at += len(p)
    f.write(b''.join(parts))
print('assets/psxrecomp.png and .ico written')
