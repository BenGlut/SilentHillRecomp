#!/usr/bin/env python3
"""shrink.py: make the pictures of an HD pack smaller on disk. Python 3, standard library only. Contains no game data.

  shrink.py <pack dir> <out dir> --disc <disc.cue> [--full]      (a test; the pack tool calls folder() by itself)

Each picture is written as a PNG with a palette of 256 colours chosen from the picture itself; the three kinds of dot the engine knows (not drawn,
half, drawn) stay exactly as they were, and nothing is dithered. The streets, walls and roofs seen outdoors are saved at half the size on each
side (2 times the game's instead of 4), each dot the mean of four: the list is silenthill_hdpack.HALF."""
import collections, hashlib, os, shutil, struct, sys, time, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dualpass as d

_masks = {}


def mean(a, b):
    """the mean of two byte strings, byte by byte (rounded down), in one addition on two large numbers"""
    n = len(a)
    m = _masks.get(n) or _masks.setdefault(n, int.from_bytes(b'\xfe' * n, 'little'))
    x, y = int.from_bytes(a, 'little'), int.from_bytes(b, 'little')
    return ((x & y) + (((x ^ y) & m) >> 1)).to_bytes(n, 'little')


def mixed(dots):
    """four dots that are not of one kind -> one: not drawn when three or four are not drawn, else the mean of the drawn kind that most have"""
    drawn = [p for p in dots if p[3]]
    if len(drawn) < 2:
        return next(p for p in dots if not p[3])
    alphas = [p[3] for p in drawn]
    kind = max(alphas, key=alphas.count)
    same = [p for p in drawn if p[3] == kind]
    return bytes(sum(p[k] for p in same) // len(same) for k in range(3)) + bytes((kind,))


def half(w, h, rgba):
    """-> (w // 2, h // 2, rgba): each dot the mean of four; where the four are not of one kind, see mixed()"""
    line, out = w * 4, []
    for y in range(0, h - 1, 2):
        top, low = rgba[y * line:(y + 1) * line], rgba[(y + 1) * line:(y + 2) * line]
        v = memoryview(mean(top, low)).cast('I')
        row = mean(v[0::2].tobytes(), v[1::2].tobytes())
        a, b = top[3::4], low[3::4]
        if a != b or a[0::2] != a[1::2]:
            row = bytearray(row)
            for x in range(w // 2):
                if not a[2 * x] == a[2 * x + 1] == b[2 * x] == b[2 * x + 1]:
                    i = 8 * x
                    row[4 * x:4 * x + 4] = mixed((top[i:i + 4], top[i + 4:i + 8], low[i:i + 4], low[i + 4:i + 8]))
        out.append(bytes(row))
    return w // 2, h // 2, b''.join(out)


def cut(colours, wanted):
    """median cut. colours: [r, g, b, count, key] -> lists of them, at most `wanted`"""
    def measure(box):
        spans = [max(c[k] for c in box) - min(c[k] for c in box) for k in range(3)]
        axis = max(range(3), key=lambda k: spans[k] * (3, 4, 2)[k])          # the eye reads green best, then red
        return (spans[axis] * sum(c[3] for c in box) ** .5 if len(box) > 1 else -1, axis, box)
    boxes = [measure(colours)]
    while len(boxes) < wanted:
        i = max(range(len(boxes)), key=lambda n: boxes[n][0])
        score, axis, box = boxes[i]
        if score <= 0:
            break
        box.sort(key=lambda c: c[axis])
        total, run = sum(c[3] for c in box), 0
        for at, c in enumerate(box):
            run += c[3]
            if run * 2 >= total:
                break
        at = min(max(at, 1), len(box) - 1)
        boxes[i] = measure(box[:at])
        boxes.append(measure(box[at:]))
    return [b[2] for b in boxes]


def indexed(rgba):
    """-> (palette as a list of 32-bit RGBA, one byte a dot). The alpha of every dot is kept."""
    dots = memoryview(rgba).cast('I')
    count = collections.Counter(dots)
    if len(count) <= 256:
        palette = sorted(count, key=lambda c: c >> 24)
        where = {c: i for i, c in enumerate(palette)}
    else:
        kinds = collections.defaultdict(dict)
        for c, n in count.items():
            a = c >> 24
            key = c & 0x00FCFCFC if a else 0                                # colours 4 steps apart are one colour for the cut
            e = kinds[a].get(key)
            if e is None:
                e = kinds[a][key] = [0, 0, 0, 0, []]
            e[0] += (c & 255) * n
            e[1] += (c >> 8 & 255) * n
            e[2] += (c >> 16 & 255) * n
            e[3] += n
            e[4].append(c)
        # entries: one for "not drawn", the others shared by the number of colours each kind holds, at least 16 for a kind that is there
        drawn = [a for a in kinds if a]
        free = 256 - (0 in kinds)
        size = {a: len(kinds[a]) for a in drawn}
        share = {a: max(min(16, size[a]), free * size[a] // max(sum(size.values()), 1)) for a in drawn}
        if drawn:
            most = max(drawn, key=size.get)
            share[most] -= max(sum(share.values()) - free, 0)
        palette, where = [], {}
        for a in sorted(kinds):
            if not a:
                for e in kinds[a].values():
                    where.update(dict.fromkeys(e[4], len(palette)))
                palette.append(0)
                continue
            colours = [[e[0] / e[3], e[1] / e[3], e[2] / e[3], e[3], e[4]] for e in kinds[a].values()]
            for box in cut(colours, share[a]):
                n = sum(c[3] for c in box)
                r, g, b = (int(sum(c[k] * c[3] for c in box) / n + .5) for k in range(3))
                for c in box:
                    where.update(dict.fromkeys(c[4], len(palette)))
                palette.append(r | g << 8 | b << 16 | a << 24)
    return palette, bytes(map(where.__getitem__, dots))


def save(path, w, h, rgba):
    palette, dots = indexed(rgba)
    chunk = lambda name, data: struct.pack('>I', len(data)) + name + data + struct.pack('>I', zlib.crc32(name + data))
    colours = b''.join(struct.pack('<I', c)[:3] for c in palette)
    alphas = bytes(c >> 24 for c in palette).rstrip(b'\xff')
    lines = b''.join(b'\0' + dots[y * w:(y + 1) * w] for y in range(h))
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 3, 0, 0, 0)) + chunk(b'PLTE', colours)
                + (chunk(b'tRNS', alphas) if alphas else b'') + chunk(b'IDAT', zlib.compress(lines, 9)) + chunk(b'IEND', b''))


def one(job):
    """rewrite one picture -> (path, hash of the new file)"""
    path, halve = job
    w, h, c, data = d.read_png(path)
    if c == 3:
        data = b''.join(data[i:i + 3] + b'\xff' for i in range(0, len(data), 3))
    if halve:
        w, h, data = half(w, h, data)
    save(path, w, h, data)
    with open(path, 'rb') as f:
        return path, hashlib.sha256(f.read()).digest()


def folder(images, halved, pool=None, say=None):
    """every picture of `images`, in place. halved(name) -> saved at half size. Files that come out the same are kept once on disk (hard
    links, where the drive has them). -> (number of pictures, number that are a link to another)"""
    jobs = [(os.path.join(images, n), halved(n)) for n in sorted(os.listdir(images)) if n.endswith('.png')]
    seen, links = {}, 0
    for n, (path, digest) in enumerate(pool.imap(one, jobs, 4) if pool else map(one, jobs)):
        if say and n % 32 == 0:
            say(.98, 'Making the pictures smaller: %d of %d' % (n, len(jobs)))
        first = seen.setdefault(digest, path)
        if first != path:
            try:
                os.link(first, path + '.link')
                os.replace(path + '.link', path)
                links += 1
            except OSError:
                pass
    return len(jobs), links


def main():
    """the test of the whole step on a pack that was already made"""
    import argparse, multiprocessing, silenthill_hdpack as tool
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('pack'); p.add_argument('out'); p.add_argument('--disc', required=True); p.add_argument('--only', help='the disc files of the pack, commas between (faster)')
    p.add_argument('--full', action='store_true', help='keep every picture at its size'); p.add_argument('--jobs', type=int, default=2)
    a = p.parse_args()
    _, sheets = tool.read(a.disc, a.only, lambda *x: None)
    images = 'silent-hill-texture-replacements'
    if os.path.exists(a.out):
        shutil.rmtree(a.out)
    shutil.copytree(a.pack, a.out, ignore=shutil.ignore_patterns('dumps', 'tools'))
    size = lambda: sum(os.path.getsize(e.path) for e in os.scandir(os.path.join(a.out, images)))
    before, t = size(), time.time()
    halved = (lambda n: False) if a.full else (lambda n: n[:8] in tool.HALF)
    with multiprocessing.Pool(a.jobs) as pool:
        n, links = folder(os.path.join(a.out, images), halved, pool)
    small = sum(halved(x) for x in os.listdir(os.path.join(a.out, images)))
    print(f'{n} pictures, {small} at half size, {links} kept as links: {before / 1e6:.1f} MB -> {size() / 1e6:.1f} MB (counting every link) in {time.time() - t:.0f} s')


if __name__ == '__main__':
    main()
