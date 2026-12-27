#!/usr/bin/env python3
"""Silent Hill (Europe, SLES-01514): the game's own file table, read from the player's disc.

  python3 -I sh_files.py <disc.cue|track.bin> [outdir] [--only PREFIX]

Without outdir: lists the files. With outdir (an ignored folder): extracts those kept in SILENT., and writes the two
program overlays of 1ST/ descrambled. Extracted files are game data: never committed.

The table layout (2310 entries of three words at offset 0xB8FC of SLES_015.14) and the scrambling of the 1ST/ programs
were learnt from the silent-hill-decomp project (github.com/shdecompilations/silent-hill-decomp, GPL-3.0); this script
is our own code."""
import os
import struct
import sys

TABLE_OFFSET, TABLE_COUNT = 0xB8FC, 2310
DIRS = ['1ST', 'ANIM', 'BG', 'CHARA', 'ITEM', 'MISC', 'SND', 'TEST', 'TIM', 'VIN', 'VIN2', 'VIN3', 'VIN4', 'VIN5', 'XA']
TYPES = ['TIM', 'VAB', 'BIN', 'DMS', 'ANM', 'PLM', 'IPD', 'ILM', 'TMD', 'DAT', 'KDT', 'CMP', 'TXT', 'UU1', 'UU2', '']
RAW, HEADER, DATA = 2352, 24, 2048


class Disc:
    def __init__(self, path):
        if path.lower().endswith('.cue'):
            with open(path, encoding='utf-8', errors='replace') as f:
                name = next(line.split('"')[1] for line in f if line.strip().startswith('FILE'))
            path = os.path.join(os.path.dirname(path), os.path.basename(name))
        self.f = open(path, 'rb')

    def read(self, lba, size):
        out = bytearray()
        for i in range((size + DATA - 1) // DATA):
            self.f.seek((lba + i) * RAW + HEADER)
            out += self.f.read(DATA)
        return bytes(out[:size])

    def root(self):
        """{name: (lba, size)} of the root directory."""
        pvd = self.read(16, DATA)
        lba, size = struct.unpack_from('<I', pvd, 158)[0], struct.unpack_from('<I', pvd, 166)[0]
        data, found, i = self.read(lba, size), {}, 0
        while i < len(data):
            n = data[i]
            if not n:
                i = (i // DATA + 1) * DATA
                continue
            name = data[i + 33:i + 33 + data[i + 32]].decode('latin1').split(';')[0]
            found[name] = (struct.unpack_from('<I', data, i + 2)[0], struct.unpack_from('<I', data, i + 10)[0])
            i += n
        return found


def descramble(data):
    """The 1ST/ programs are XORed, word by word, with a fixed pseudo-random stream."""
    n, seed = len(data) // 4, 0
    words = list(struct.unpack_from(f'<{n}I', data))
    for i in range(n):
        seed = (seed + 0x01309125) * 0x03A452F7 & 0xFFFFFFFF
        words[i] ^= seed
    return struct.pack(f'<{n}I', *words) + data[n * 4:]


def table(disc):
    """[(index, path, lba, size in bytes or None)] in table order."""
    root = disc.root()
    program = disc.read(*root['SLES_015.14'])
    out = []
    for index in range(TABLE_COUNT):
        meta, a, b = struct.unpack_from('<3I', program, TABLE_OFFSET + 12 * index)
        lba, blocks = meta & 0x7FFFF, meta >> 19
        name = ''.join(chr(32 + (a >> s & 63)) for s in range(4, 28, 6))
        name += ''.join(chr(32 + (b >> s & 63)) for s in range(0, 24, 6))
        folder, kind = DIRS[a & 15], TYPES[b >> 24 & 15]
        path = f'{folder}/{name.strip()}' + (f'.{kind}' if kind else '')
        out.append((index, path, lba, blocks * 256 if kind else None))
    return out


def read_file(disc, entry):
    """The bytes of one table entry kept in SILENT., descrambled when the game descrambles it."""
    _, path, lba, size = entry
    data = disc.read(lba, size)
    if path.startswith('1ST/') and path.endswith('.BIN'):
        data = descramble(data)
    return data


def main(argv):
    only = ''
    if '--only' in argv:
        i = argv.index('--only')
        only = argv[i + 1]
        del argv[i:i + 2]
    if not argv:
        raise SystemExit(__doc__)
    disc = Disc(argv[0])
    entries = [e for e in table(disc) if e[1].startswith(only)]
    if len(argv) < 2:
        for index, path, lba, size in entries:
            print(f'{index:5d} {lba:7d} {size if size is not None else "-":>8} {path}')
        return
    out = os.path.realpath(argv[1])
    written = 0
    for entry in entries:
        if entry[1].startswith('XA/'):
            continue
        target = os.path.realpath(os.path.join(out, entry[1]))
        if not target.startswith(out + os.sep):
            raise SystemExit(f'refused: {entry[1]} leaves {out}')
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, 'wb') as f:
            f.write(read_file(disc, entry))
        written += 1
    print(f'{written} files written to {out}')


if __name__ == '__main__':
    main(sys.argv[1:])
