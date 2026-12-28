"""Silent Hill: which palettes of each background texture the level files draw with, and on which parts of it. Python 3, standard library only. Contains no game data.

A level model (a .PLM file, or the one inside each .IPD map piece) names its textures and, on every face, says which of the texture's palettes
it takes and between which places of the texture it lies. The layout was worked out on the disc's own files; the names of the parts follow the silent-hill-decomp project
(github.com/shdecompilations/silent-hill-decomp, GPL-3.0), and the code is our own."""
import struct
import sh_files as sh


CELL = 8       # the parts of a texture are noted in squares of this many dots


def faces(data, at):
    """(texture name, column of 16 colours, row, [(u, v)] of its corners) of every textured face of the model library that starts at `at`;
    [] when there is none"""
    try:
        if data[at] != 0x30 or data[at + 1] != 6:
            return []
        u = lambda o: struct.unpack_from('<I', data, at + o)[0]
        materials, models = u(4), u(12)
        names = [data[at + materials + 24 * i:at + materials + 24 * i + 8].split(b'\0')[0].decode('latin1') for i in range(data[at + 3])]
        out = []
        for m in range(data[at + 8]):
            count, meshes = data[at + models + 16 * m + 8], u(models + 16 * m + 12)
            for k in range(count):
                faces_, first = data[at + meshes + 24 * k], u(meshes + 24 * k + 4)
                for p in range(faces_):
                    o = at + first + 20 * p
                    u0, v0, clut, u1, v1, flags, u2, v2, u3, v3 = struct.unpack_from('<BBHBBHBBBB', data, o)
                    material = flags >> 8 & 0x7F
                    if material < len(names):
                        corners = [(u0, v0), (u1, v1), (u2, v2)] + ([(u3, v3)] if data[o + 15] != 0xFF else [])   # 0xFF: a triangle
                        out.append((names[material], clut & 63, clut >> 6, corners))
        return out
    except (IndexError, struct.error):
        return []


def used(disc, entries):
    """{texture name: {(column, row): {(x, y) of the squares of CELL dots that a face covers}}} over every level model of the disc. A face
    counts as the rectangle around its corners"""
    out = {}
    for entry in entries:
        kind = entry[1].rsplit('.', 1)[-1]
        if kind not in ('PLM', 'IPD') or entry[1].startswith('TEST/'):
            continue
        data = sh.read_file(disc, entry)
        at = 0 if kind == 'PLM' else struct.unpack_from('<I', data, 4)[0]
        for name, column, row, corners in faces(data, at):
            us, vs = [u for u, _ in corners], [v for _, v in corners]
            out.setdefault(name, {}).setdefault((column, row), set()).update(
                (x, y) for x in range(min(us) // CELL, max(us) // CELL + 1) for y in range(min(vs) // CELL, max(vs) // CELL + 1))
    return out
