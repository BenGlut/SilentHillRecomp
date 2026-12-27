#!/usr/bin/env python3
"""film.py <folder>: 30 seconds in the foggy street with their sound, and stills. Every guest picture (frames/f0000.png and up), sound.wav,
inputs.txt, take.txt. Needs the program with the recorders (they give the sound) and a game that can be stepped:
  tools/run/build.sh measure
  IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/film.py <folder>
The scene is found once by the walker, then replayed from the same save state picture by picture, and once more at a stretch for the sound.
The game draws a new picture every second field in play: 25 a second, its own rate."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dbg  # noqa: E402
from steps import BIT, call, fail, frames, press, put, say, u32  # noqa: E402
from walk import INGAME, STATE, boot, goto, place  # noqa: E402

OUT = os.path.abspath(sys.argv[1]); FRAMES = f'{OUT}/frames'; os.makedirs(FRAMES, exist_ok=True)
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
NEED = 30 * 50                                         # fields: 30 seconds


def state(op):
    r = call('savestate', slot=4, op=op)
    if not r.get('ok'):
        fail(f'state {op}: {r}')
    if dbg.STEPPED:
        call('step', frames=2, wait=True)              # a state is written or read at a VBlank; not part of a trace
    else:
        frames(30)


boot()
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
r = call('pause')
if not r.get('ok'):
    fail(f'{r} (PSX_X_DEBUG_PAUSE=1 is missing)')
dbg.STEPPED = True
state('load'); frames(20); state('load'); frames(60)   # the first load of a run does not always replay the same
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


seen, _, _ = play(True)
again, a, b = play(False)
same = seen == again
say('filmed', seen, 'played again', again, 'the same' if same else 'NOT THE SAME', 'samples', b - a)
r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(a), count=str(b - a))
if not r.get('ok'):
    fail(f'no sound: {r}')
with open(f'{OUT}/inputs.txt', 'w') as f:
    for buttons, n in runs:
        f.write(f"{n} {'+'.join(k for k, i in BIT.items() if not buttons >> i & 1) or '-'}\n")
miss = call('dispatch_stats').get('miss_total')
open(f'{OUT}/take.txt', 'w').write(f'''Silent Hill (Europe), build of this project on macOS with the engine's recorders: the foggy street
pictures: frames/f0000.png to f{total - 1:04d}.png, {total}, one a field (50 a second); the game itself draws a new one every second field
internal resolution {os.environ.get('IR', 'native')}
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
