#!/usr/bin/env python3
"""film.py <folder> [take to replay]: 16 seconds (FILM_SECONDS) in the foggy street with their sound. Every guest picture (frames/f0000.png
and up), sound.wav, inputs.txt, take.txt. Needs the program with the recorders (they give the sound) and a game that can be stepped:
  tools/run/build.sh measure
  IR=4x PSX_X_DEBUG_PAUSE=1 GAME_HD=<pack> tools/run/run.sh build-measure tools/run/film.py <folder>
The scene is found once by the walker, then replayed from the same save state picture by picture, and once more at a stretch for the sound.
With a second folder, no walker: that take's save state (slot 4, still in saves-test/) and its inputs.txt are played again, so the same
moment can be filmed with and without the HD textures. Both runs must end at the same place (end.json).
The game draws a new picture every second field in play: 25 a second, its own rate. Start with no memory card."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dbg  # noqa: E402
from steps import BIT, call, fail, frames, press, put, say, u32  # noqa: E402
from walk import INGAME, STATE, boot, goto, place  # noqa: E402

OUT = os.path.abspath(sys.argv[1]); FRAMES = f'{OUT}/frames'; os.makedirs(FRAMES, exist_ok=True)
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
NEED = int(float(os.environ.get('FILM_SECONDS', 16)) * 50)
FROM = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else None


def state(op):
    r = call('savestate', slot=4, op=op)
    if not r.get('ok'):
        fail(f'state {op}: {r}')
    if dbg.STEPPED:
        call('step', frames=2, wait=True)              # a state is written or read at a VBlank; not part of a trace
    else:
        frames(30)


def pause():
    r = call('pause')
    if not r.get('ok'):
        fail(f'{r} (PSX_X_DEBUG_PAUSE=1 is missing)')
    dbg.STEPPED = True
    state('load'); frames(20); state('load'); frames(60)   # the first load of a run does not always replay the same


def walk_the_scene():
    """The walker's way through the street from the saved state: the buttons held, field by field."""
    for _ in range(12):                                    # the chase and its scenes, as route_save.py plays them
        put(1, 'UP+SQUARE')
        frames(150)
        put(1)
        frames(4)
    frames(400)
    goto(-30, 131)
    frames(100)
    state('save')
    frames(60)
    pause()
    dbg.trace = []
    start = place()
    for x, z in ((-56, 130), (-57, 118), (-57, 108), (-58, 92)):
        if sum(n for _, n in dbg.trace) >= NEED:
            break
        goto(x, z)
    left = NEED - sum(n for _, n in dbg.trace)
    if left > 0:
        put(1)
        frames(left)
    runs, total = [], 0
    for buttons, n in dbg.trace:
        n = min(n, NEED - total)
        if n <= 0:
            break
        total += n
        if runs and runs[-1][0] == buttons:
            runs[-1][1] += n
        else:
            runs.append([buttons, n])
    dbg.trace = None
    say('scene found:', total, 'fields, from x {:.1f} z {:.1f}'.format(*start[:2]))
    return runs


def read_the_scene():
    runs = []
    for line in open(f'{FROM}/inputs.txt'):
        n, keys = line.split()
        buttons = 0xFFFF
        for k in keys.split('+') if keys != '-' else []:
            buttons &= ~(1 << BIT[k])
        runs.append([buttons, int(n)])
    pause()
    return runs


boot()
runs = read_the_scene() if FROM else walk_the_scene()
total = sum(n for _, n in runs)


def tap():
    r = call('audio_wav', path=f'{W}/logs/one.wav', tap=0, start=-1, count=1)
    if not r.get('ok'):
        fail(f'no sound tap: {r}')
    return r['tap_total']


def play(picture_each):
    """The scene from its save state: where it ends, and the sound samples from its first field to its last."""
    state('load'); frames(60)
    at, a = 0, tap()
    for buttons, n in runs:
        call('set_input', port=1, buttons=hex(buttons), connected=1)
        if not picture_each:
            frames(n)
            continue
        for _ in range(n):
            frames(1)
            if not call('screenshot_hires', path=f'{FRAMES}/f{at:04d}.png').get('ok'):
                fail('no picture')
            at += 1
    b, end = tap(), (u32(STATE), place())
    put(1)
    return end, a, b


def hd():
    c = call('hd_textures')
    return c.get('applied_draws', 0), c.get('draw_queries', 0)


before = hd()
seen, _, _ = play(True)
drawn = [b - a for a, b in zip(before, hd())]
say(f'textured draws in HD while filming: {drawn[0]} of {drawn[1]}')
if os.environ.get('GAME_HD') and not drawn[0]:
    fail('the pack is on but nothing was drawn in HD')
again, a, b = play(False)
same = seen == again
say('filmed', seen, 'played again', again, 'the same' if same else 'NOT THE SAME', 'samples', b - a)
r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(a), count=str(b - a))
if not r.get('ok'):
    fail(f'no sound: {r}')
end = [seen[0], round(seen[1][0], 3), round(seen[1][1], 3), seen[1][2]]
json.dump(end, open(f'{OUT}/end.json', 'w'))
if FROM and end != json.load(open(f'{FROM}/end.json')):
    fail(f'the replay ends elsewhere than the take it repeats: {end}')
with open(f'{OUT}/inputs.txt', 'w') as f:
    for buttons, n in runs:
        f.write(f"{n} {'+'.join(k for k, i in BIT.items() if not buttons >> i & 1) or '-'}\n")
miss = call('dispatch_stats').get('miss_total')
open(f'{OUT}/take.txt', 'w').write(f'''Silent Hill (Europe), build of this project on macOS with the engine's recorders: the foggy street
pictures: frames/f0000.png to f{total - 1:04d}.png, {total}, one a field (50 a second); the game itself draws a new one every second field
internal resolution {os.environ.get('IR', 'native')}, dithering {('off', 'on', 'fine')[call('dithering')['mode']]}
HD textures: {'on, ' + str(drawn[0]) + ' of ' + str(drawn[1]) + ' textured draws' if drawn[0] else 'off (the original textures)'}
sound: sound.wav, 44100 Hz stereo, {b - a} samples, the same inputs played again from the same save state
how it was played: by a script, not a person
played again for the sound: {'the same end' if same else 'NOT the same end'}
unknown dispatches: {miss}
''')
if miss != 0:
    fail('code was called that nobody translated')
if not same:
    fail('the sound is not of the same play')
print('FILM OK')
