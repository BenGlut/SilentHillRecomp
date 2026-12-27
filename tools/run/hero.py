#!/usr/bin/env python3
"""hero.py <film folder> <out.webp> [first] [fields] [width]: the moving picture at the top of the README, cut from a take of film.py.
One picture in two is kept: the game draws a new one every second field, so it plays at the game's own rate (25 a second).
Needs Pillow (any Python that has it)."""
import sys

from PIL import Image

take, out = sys.argv[1], sys.argv[2]
first, fields, width = (int(sys.argv[n]) if len(sys.argv) > n else d for n, d in ((3, 0), (4, 250), (5, 640)))
pictures = []
for at in range(first, first + fields, 2):
    with Image.open(f'{take}/frames/f{at:04d}.png') as picture:
        pictures.append(picture.convert('RGB').resize((width, width * 3 // 4), Image.LANCZOS))   # shown 4:3, as on a television
pictures[0].save(out, 'WEBP', save_all=True, append_images=pictures[1:], duration=40, loop=0, quality=60, method=4)
print(f'{out}: {len(pictures)} pictures, {width}x{width * 3 // 4}')
