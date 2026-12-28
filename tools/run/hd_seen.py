#!/usr/bin/env python3
"""hd_seen.py <disc.cue> <pack folder> [list file]: which pictures that the game drew have an HD version? The folder's dumps/ holds what the
game drew, one picture for each pair (part of video memory, colour table): HD_DUMP=1. Each one is drawn again from the disc; a pair that the
HD tool does not know is listed with its size. 16-bit pictures (full screens, film) are never in it: they have no colour table.
With a list file: the names of the disc's files that the game drew, one line, commas between (for the tool's --only).
Shared from CrashBashRecomp (tools/run/hd_seen.py), names changed for Silent Hill."""
import collections, glob, os, re, sys
W = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(W, '..', 'assets')); sys.dont_write_bytecode = True
import silenthill_hdpack as tool, dualpass as d
disc, pack = sys.argv[1:3]
arts, sheets = tool.read(disc, None, lambda *a: None); by_size = collections.defaultdict(list); rgb = lambda c: tuple((((c >> 5 * i) & 31) * 255 + 15) // 31 for i in range(3))
for crc, s in sheets.items(): by_size[s['w'], s['h']].append((crc, s))
name = re.compile(r'texupload-(ST)?P([48])-[0-9A-F]{16}-([0-9A-F]{16})-(\d+)x(\d+)-(\d+)-(\d+)-(\d+)x(\d+)-')
have, none, files = [], {}, set()
def same(s, mode, pal, x0, y0, w, h, c, px):
    """the crop of the sheet, in these colours, is the picture that the game drew"""
    b, row, table = s['data'], s['w'] * 2, [rgb(v) for v in pal]
    for y in range(h):
        for x in range(w):
            i = b[(y0 + y) * row + (x0 + x if mode else x0 + x >> 1)]
            if not mode: i = i >> (4 if x0 + x & 1 else 0) & 15
            at = (y * w + x) * c
            if pal[i] and tuple(px[at:at + 3]) != table[i] or c == 4 and (px[at + 3] == 0) != (pal[i] == 0): return False
    return True
dumps = sorted(glob.glob(os.path.join(pack, 'dumps', '**', '*.png'), recursive=True))
for f in dumps:
    m = name.match(os.path.basename(f))
    if not m: none[os.path.basename(f)] = 'another kind of name'; continue
    mode = m[2] == '8'; sw, sh, x0, y0, w, h = map(int, m.groups()[3:]); _, _, c, px = d.read_png(f); hit = None
    for crc, s in by_size[sw, sh]:
        for (k, pal) in s['put']:
            if k != 2 and bool(k) == mode and same(s, k, pal, x0, y0, w, h, c, px): hit = s['file']; break
        if hit: break
    if hit: have.append(f); files.add(hit)
    else: none[os.path.basename(f)] = ('sheet size not on the disc' if not by_size[sw, sh] else 'colours or contents not known') + f': {256 if mode else 16} colours, sheet {sw}x{sh}, place {x0},{y0} size {w}x{h}'
print(f'{len(dumps)} pairs of sheet and colours drawn by the game: {len(have)} found on the disc, {len(none)} not found; {len(files)} files of the disc')
for f, why in list(none.items())[:60]: print('  -', why, '|', f)
if len(sys.argv) > 3: open(sys.argv[3], 'w').write(','.join(sorted(files)))
