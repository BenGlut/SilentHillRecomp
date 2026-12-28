#!/usr/bin/env python3
"""silenthill_hdpack.py - make an HD texture pack for Silent Hill (PS1, Europe) from your own disc. Python 3, standard library only.

  silenthill_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--only 'TIM/MP_*,CHARA/HERO.TIM'] [--jobs N]

Every picture of the disc's own file table is made 4 times larger with its own colours. Keep the pack on your machine: it is made from the
game's artwork. This tool contains no game data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card.

Files read by psxrecomp: Hashes.ini + silent-hill-texture-replacements/TTTTTTTT-PPPPPPPP.png, T = CRC-32 of what the game uploads,
P = CRC-32 of the palette (00000000 for a picture of 16 bits a dot).

Only the palettes that a face of some level takes are made (sh_models.py), and each picture is made smaller on disk once written (shrink.py):
the walls and the decor (BG/) at twice the game's size, everything else at four times.

State on 2026-12-28: seen in the running game from the first street to the cafe, where the pictures made from the disc are found (docs/hd-places.md). The whole disc
was not made yet, and nothing beyond the cafe was looked at."""
import fnmatch, os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sh_files as sh, sh_models, shrink, dualpass as d
VERSION = 2      # raise it when the pictures change: the launcher then makes the pack again
HALF = 'BG/*',           # walls and decor: both passes, saved at twice the game's size instead of four times (docs/hd-places.md)
PASS1 = 'TIM/MP_*', 'TIM/MR_*', 'TIM/TIPS_*'   # town and building maps, loading tips: pass 2 breaks their small figures (docs/hd-places.md)
PIECE = 256      # the width of the console's texture page: a picture too large for an AI page is cut there, where no face of the game crosses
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


def cut(width, h, dots, palette, small, arts):
    """the drawings of one picture with one palette -> {(x, y, w, h): number of the art}. One drawing, unless it is too large for an AI page with
    its border (dualpass.py, PAGE): then pieces, each seeing the dots beside it so that both passes go on over the joint"""
    if small or max(width, h) <= d.PAGE // 2 - 2 * d.REACH:
        arts.append(d.Art(width, h, dots, palette, small=small))
        return {(0, 0, width, h): len(arts) - 1}
    put, clamp = {}, lambda v, n: min(max(v, 0), n - 1)
    for y in range(0, h, PIECE):
        for x in range(0, width, PIECE):
            w, t = min(PIECE, width - x), min(PIECE, h - y)
            seen = [palette[dots[clamp(r, h) * width + clamp(c, width)]] for r in range(y - d.REACH, y + t + d.REACH) for c in range(x - d.REACH, x + w + d.REACH)]
            px = b''.join(dots[r * width + x:r * width + x + w] for r in range(y, y + t))
            put[x, y, w, t] = len(arts)
            arts.append(d.Art(w, t, px, palette, seen, d.REACH, flat=False))
    return put


def drawn(data, mode, palettes, rows):
    """the palettes of a background texture that a face of some level takes (rows: {(column, row)} of 16 colours, from sh_models). All of them
    when no level file names the texture: what the program draws by itself cannot be known from the level files"""
    if rows is None:
        return palettes
    wide = struct.unpack_from('<H', data, 16)[0] // (16 if mode == 0 else 256) or 1      # palettes side by side in one row of the table
    return [p for i, p in enumerate(palettes) if ((i % wide, i // wide) if mode == 0 else (0, i)) in rows]


def read(source, only, say):
    disc = sh.Disc(source)
    if 'SLES_015.14' not in disc.root():
        raise ValueError('this is not Silent Hill (Europe): the disc has no SLES_015.14')
    table = sh.table(disc)
    used = sh_models.used(disc, table)
    entries = [e for e in table if e[1].endswith('.TIM') and not e[1].startswith('TEST/')
               and (not only or any(fnmatch.fnmatchcase(e[1], p) for p in only.split(',')))]
    arts, sheets, seen = [], {}, {}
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
        if entry[1].startswith('BG/') and mode < 2:
            palettes = drawn(data, mode, palettes, used.get(entry[1][3:-4]))
        for palette in palettes:
            if (mode, palette) in sheet['put'] or not any(palette[i] for i in set(dots)):
                continue
            key = width, h, dots, palette
            if key not in seen:
                seen[key] = cut(width, h, dots, palette, any_of(entry[1], PASS1), arts)
            sheet['put'][mode, palette] = seen[key]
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
