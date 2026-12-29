#!/usr/bin/env python3
"""silenthill_hdpack.py - make an HD texture pack for Silent Hill (PS1, Europe) from your own disc. Python 3, standard library only.

  silenthill_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--only 'TIM/MP_*,CHARA/HERO.TIM'] [--jobs N]

Every picture of the disc's own file table is made 4 times larger with its own colours. Keep the pack on your machine: it is made from the
game's artwork. This tool contains no game data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card.

Files read by psxrecomp: Hashes.ini + silent-hill-texture-replacements/TTTTTTTT-PPPPPPPP.png, T = CRC-32 of what the game uploads,
P = CRC-32 of the palette (00000000 for a picture of 16 bits a dot).

Of a level's textures, only the palettes that a face takes are made, and with each palette only the parts that its faces cover
(sh_models.py): the rest of that picture keeps square dots. Each picture is made smaller on disk once written (shrink.py):
the walls and the decor (BG/) at twice the game's size, everything else at four times.

State on 2026-12-28: the whole disc is made, both passes; counted in the running game from power-on to the first save (docs/hd-coverage.json).
Nothing beyond the cafe was looked at."""
import fnmatch, os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sh_files as sh, sh_models, shrink, dualpass as d
VERSION = 3      # raise it, and kToolVersion in mods/plugins, when the pictures change: the launcher then makes the pack again
HALF = 'BG/*',           # walls and decor: both passes, saved at twice the game's size instead of four times (docs/hd-places.md)
PASS1 = 'TIM/MP_*', 'TIM/MR_*', 'TIM/TIPS_*'   # town and building maps, loading tips: pass 2 breaks their small figures (docs/hd-places.md)
PIECE = 256      # the width of the console's texture page: a picture too large for an AI page is cut there, where no face of the game crosses
# rows of a picture that the game takes as palettes, beside those of its table: the snow and the other flakes are drawn with 16 colours kept in
# the picture itself, two palettes a row (words 0 to 31)
INSIDE = {'TIM/BG_ETC.TIM': range(96, 112)}
MARGIN = 4       # dots made around the faces' places, for a graphics card that reads beside them
any_of = lambda name, patterns: any(fnmatch.fnmatchcase(name, p) for p in patterns)


def tim(data):
    """-> (mode, width in 16 bit words, height, image bytes, [palettes]) or None when the bytes are not a TIM that this tool reads"""
    if len(data) < 20 or struct.unpack_from('<I', data, 0)[0] != 0x10:
        return None
    flags = struct.unpack_from('<I', data, 4)[0]
    mode, at, palettes = flags & 7, 8, []
    if mode > 2:                                  # 24 bits a dot: film pictures, not textures
        return None
    if flags & 8:
        size, _, _, w, h = struct.unpack_from('<IHHHH', data, at)
        colours = struct.unpack_from('<%dH' % (w * h), data, at + 12)
        n = 16 if mode == 0 else 256
        palettes = [colours[i:i + n] for i in range(0, len(colours) - n + 1, n)]
        at += size
    _, _, _, w, h = struct.unpack_from('<IHHHH', data, at)
    image = data[at + 12:at + 12 + w * h * 2]
    if not w or not h or len(image) != w * h * 2 or (mode < 2 and not palettes):
        return None
    return mode, w, h, image, palettes


def texels(mode, image):
    """the dots of an image block, row after row: palette indices, or colours when there is no palette"""
    if mode == 0:
        return bytes(v for b in image for v in (b & 15, b >> 4))
    if mode == 1:
        return image
    return struct.unpack('<%dH' % (len(image) // 2), image)


def boxes(cells, width, h):
    """the rectangles (x, y, w, h) that hold the squares of sh_models.py, none over another; None when a square lies outside the texture: its
    places are then not understood, and the whole of it is made"""
    size = sh_models.CELL
    if any(x * size >= width or y * size >= h for x, y in cells):
        return None
    left, out = set(cells), []
    while left:                                   # the squares that touch each other, as one rectangle
        todo = [left.pop()]
        x0, y0 = x1, y1 = todo[0]
        while todo:
            x, y = todo.pop()
            x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x), max(y1, y)
            near = [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (x + i, y + j) in left]
            left.difference_update(near)
            todo += near
        new = [max(x0 * size - MARGIN, 0), max(y0 * size - MARGIN, 0), min((x1 + 1) * size + MARGIN, width), min((y1 + 1) * size + MARGIN, h)]
        while True:                               # two rectangles that meet become one
            other = next((b for b in out if b[0] < new[2] and new[0] < b[2] and b[1] < new[3] and new[1] < b[3]), None)
            if not other:
                break
            out.remove(other)
            new = [min(new[0], other[0]), min(new[1], other[1]), max(new[2], other[2]), max(new[3], other[3])]
        out.append(new)
    return sorted((a, b, c - a, e - b) for a, b, c, e in out)


def cut(width, h, dots, palette, small, arts, seen, parts=None):
    """the drawings of one picture with one palette -> {(x, y, w, h): number of the art}. The whole picture, or its parts (see boxes()); what is
    too large for an AI page with its border (dualpass.py, PAGE) is cut again. A part sees the dots beside it, so that both passes go on over
    its edge. seen: the drawings made so far, to make none twice"""
    put, clamp = {}, lambda v, n: min(max(v, 0), n - 1)
    for x0, y0, w0, h0 in parts or [(0, 0, width, h)]:
        if small or max(w0, h0) <= d.PAGE // 2 - 2 * d.REACH:
            pieces, joined = [(x0, y0, w0, h0)], False
        else:
            pieces = [(x, y, min(PIECE, x0 + w0 - x), min(PIECE, y0 + h0 - y)) for y in range(y0, y0 + h0, PIECE) for x in range(x0, x0 + w0, PIECE)]
            joined = True
        for x, y, w, t in pieces:
            if (w, t) == (width, h):
                px, beside, more = dots, None, dict(small=small)
            else:
                px = b''.join(dots[r * width + x:r * width + x + w] for r in range(y, y + t))
                beside = tuple(palette[dots[clamp(r, h) * width + clamp(c, width)]]
                               for r in range(y - d.REACH, y + t + d.REACH) for c in range(x - d.REACH, x + w + d.REACH))
                more = dict(around=list(beside), m=d.REACH, small=small, flat=not joined)
            key = w, t, px, palette, beside, small
            if key not in seen:
                seen[key] = len(arts)
                arts.append(d.Art(w, t, px, palette, **more))
            put[x, y, w, t] = seen[key]
    return put


def drawn(data, mode, palettes, rows):
    """[(palette, squares)] of a background texture: the palettes that a face of some level takes and the squares its faces cover (rows: what
    sh_models.used() says of this texture). All of them, with None for the whole, when no level file names the texture: what the program draws by
    itself cannot be known from the level files"""
    if rows is None:
        return [(p, None) for p in palettes]
    wide = struct.unpack_from('<H', data, 16)[0] // (16 if mode == 0 else 256) or 1      # palettes side by side in one row of the table
    out = []
    for i, p in enumerate(palettes):
        key = (i % wide, i // wide) if mode == 0 else (0, i)
        if key in rows:
            out.append((p, rows[key]))
    return out


def read(source, only, say):
    disc = sh.Disc(source)
    if 'SLES_015.14' not in disc.root():
        raise ValueError('this is not Silent Hill (Europe): the disc has no SLES_015.14')
    table = sh.table(disc)
    used = sh_models.used(disc, table)
    entries = [e for e in table if e[1].endswith('.TIM') and not e[1].startswith('TEST/')
               and (not only or any(fnmatch.fnmatchcase(e[1], p) for p in only.split(',')))]
    arts, sheets, seen, wanted = [], {}, {}, {}
    for number, entry in enumerate(entries):
        say(.1 + .02 * number / max(len(entries), 1), 'Reading the disc: ' + entry[1])
        data = sh.read_file(disc, entry)
        found = tim(data)
        if not found:
            continue
        mode, w, h, image, palettes = found
        sheet = sheets.setdefault(zlib.crc32(image), dict(w=w, h=h, data=image, put={}, file=entry[1], finish=shrink.halved))
        if not any_of(entry[1], HALF):
            sheet['finish'] = shrink.full       # the same dots in a picture kept at four times: that wins
        dots = texels(mode, image)
        width = w * (4 >> mode)
        if mode == 2:
            if (2, None) not in sheet['put']:
                sheet['put'][2, None] = d.direct(width, h, dots, arts)
            continue
        level = entry[1].startswith('BG/')
        if mode == 0 and entry[1] in INSIDE:
            palettes = list(palettes) + [struct.unpack_from('<16H', image, row * w * 2 + at) for row in INSIDE[entry[1]] for at in (0, 32)]
        for palette, cells in drawn(data, mode, palettes, used.get(entry[1][3:-4]) if level else None):
            if not any(palette[i] for i in set(dots)):
                continue
            # the same dots and palette under two names: the squares of both, and the whole if one of them asks for it
            want = wanted.setdefault((zlib.crc32(image), mode, palette), [width, h, dots, any_of(entry[1], PASS1), set()])
            want[4] = None if cells is None or want[4] is None else want[4] | cells
    for (crc, mode, palette), (width, h, dots, small, cells) in wanted.items():
        parts = None if cells is None else boxes(cells, width, h)
        sheets[crc]['put'][mode, palette] = cut(width, h, dots, palette, small, arts, seen, parts)
    return arts, {crc: s for crc, s in sheets.items() if s['put']}


def build(tool, a, say, tmp, pool, passes_of=d.build):
    """dualpass.py makes the pictures in tmp/new; identical ones are kept once, before it installs them as the pack"""
    result = passes_of(tool, a, say, tmp, pool)
    if result[0]:
        shrink.same(os.path.join(tmp, 'new'))
    return result


if __name__ == '__main__':
    d.build = build
    d.run(d.Tool('Silent Hill', 'silenthill_hdpack.py', VERSION, 'silent-hill-texture-replacements', read, __doc__,
                 only=('--only', 'a part of the disc, for a test: patterns with commas, such as TIM/MP_*,BG/*'), few=100))
