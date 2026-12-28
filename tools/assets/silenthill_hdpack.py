#!/usr/bin/env python3
"""silenthill_hdpack.py - make an HD texture pack for Silent Hill (PS1, Europe) from your own disc. Python 3, standard library only.

  silenthill_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--only 'TIM/MP_*,CHARA/HERO.TIM'] [--jobs N]

Every picture of the disc's own file table is made 4 times larger with its own colours. Keep the pack on your machine: it is made from the
game's artwork. This tool contains no game data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card.

Files read by psxrecomp: Hashes.ini + silent-hill-texture-replacements/TTTTTTTT-PPPPPPPP.png, T = CRC-32 of what the game uploads,
P = CRC-32 of the palette (00000000 for a picture of 16 bits a dot).

State on 2026-12-28: the pictures are read from the disc, ten files tried (docs/hd-places.md). Not yet seen in a running game: whether the game uploads each picture whole, and
which palette it takes when a picture has several. Both are counted in the running game before any release (the family's rule)."""
import fnmatch, os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sh_files as sh, dualpass as d
VERSION = 1      # raise it when the pictures change: the launcher then makes the pack again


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


def read(source, only, say):
    disc = sh.Disc(source)
    if 'SLES_015.14' not in disc.root():
        raise ValueError('this is not Silent Hill (Europe): the disc has no SLES_015.14')
    entries = [e for e in sh.table(disc) if e[1].endswith('.TIM') and not e[1].startswith('TEST/')
               and (not only or any(fnmatch.fnmatchcase(e[1], p) for p in only.split(',')))]
    arts, sheets, seen = [], {}, {}
    for number, entry in enumerate(entries):
        say(.1 + .02 * number / max(len(entries), 1), 'Reading the disc: ' + entry[1])
        found = tim(sh.read_file(disc, entry))
        if not found:
            continue
        mode, w, h, image, palettes = found
        sheet = sheets.setdefault(zlib.crc32(image), dict(w=w, h=h, data=image, put={}))
        dots = texels(mode, image)
        width = w * (4 >> mode)
        if mode == 2:
            if (2, None) not in sheet['put']:
                sheet['put'][2, None] = d.direct(width, h, dots, arts)
            continue
        for palette in palettes:
            if (mode, palette) in sheet['put'] or not any(palette[i] for i in set(dots)):
                continue
            key = width, h, dots, palette
            if key not in seen:
                seen[key] = len(arts)
                arts.append(d.Art(width, h, dots, palette))
            sheet['put'][mode, palette] = {(0, 0, width, h): seen[key]}
    return arts, {crc: s for crc, s in sheets.items() if s['put']}


if __name__ == '__main__':
    d.run(d.Tool('Silent Hill', 'silenthill_hdpack.py', VERSION, 'silent-hill-texture-replacements', read, __doc__,
                 only=('--only', 'a part of the disc, for a test: patterns with commas, such as TIM/MP_*,BG/*'), few=100))
