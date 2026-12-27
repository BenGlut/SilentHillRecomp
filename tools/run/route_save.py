#!/usr/bin/env python3
"""route_save.py: one unbroken run from power-on to the first save: the foggy street, the alley, the cafe, the red notepad, the memory card.
  tools/run/run.sh build-release tools/run/route_save.py
Start with empty memory cards (saves-test/card*.mcd removed): a card with a save changes what the main menu proposes.
route_load.py, started after it, is the other half of the proof: quit, start, continue from the card.
The points are those of the map programs (walk.py says where their layout comes from)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import W, call, fail, frames, press, put, report, say, shot, u32  # noqa: E402
from walk import INGAME, STATE, boot, door, face, goto, place, walk_into, walls  # noqa: E402

SAVE_SCREEN = 16                                       # g_GameWork.gameState while the card's files are shown


def at(what, good):
    x, z, _ = place()
    say(f"{what}: x {x:.1f} z {z:.1f}, state {u32(STATE)}, sound gaps so far {call('audio_stats').get('out', {}).get('underruns')}")
    if not good(x, z):
        fail(f'the route lost its way at: {what}')
    shot(what)


def cafe():
    x, z, _ = place()
    return x > -10 and z > 250


def saved():
    root = os.environ.get('CARD_ROOT')                 # an installed kit keeps its cards in saves/ or build-release/saves/
    paths = [f'{root}/saves/card1.mcd', f'{root}/build-release/saves/card1.mcd'] if root else [f'{W}/saves-test/card1.mcd']
    return any(os.path.exists(p) and b'SLES-01514' in open(p, 'rb').read(8192) for p in paths)   # the card's directory


if saved():
    sys.exit('FAILED: the card already holds a save of this game: remove saves-test/card*.mcd first')
boot()
at('street', lambda x, z: -60 < x < 40)
for _ in range(12):                                    # running on, the player meets the daughter; the scenes play by themselves
    put(1, 'UP+SQUARE')
    frames(150)
    put(1)
    frames(4)
frames(400)
at('after-the-chase', lambda x, z: -60 < x < 40)


def walk(*points, near=1.3):
    """Point by point. A point not reached is tried again from the one before, with the learnt walls forgotten. A door met on the way ends it."""
    last = place()[:2]
    for point in points:
        for _ in range(3):
            walls.clear()
            got = goto(*point, budget=1500, near=near)
            if got == 'through':
                return
            if got:
                break
            walls.clear()
            goto(*last, budget=600, near=near)
        last = point


walk((-30, 131), (-56, 130), (-57, 118))
# The pavement along the park: a railing crosses it at z = 106, with the way through at its west end.
walk((-59.2, 109), (-59.3, 100), (-59.2, 86), (-58.5, 82), (-59.2, 67), (-59.2, 56), (-59.2, 48.5), (-58.2, 47.2), near=0.6)


def pass_door(x, z, angle, back, there):
    """A door does not always take the first press (the walk differs a little from one run to the next): stand before it and press, then lean on
    it from several points, three times over."""
    a = angle * math.pi / 2048
    side = (math.cos(a), -math.sin(a))                 # along the door
    into = [(x + math.sin(a) * d + side[0] * s, z + math.cos(a) * d + side[1] * s) for d, s in ((0.6, 0), (0.6, 0.6), (0.6, -0.6), (1.0, 0), (0.3, 0))]
    for _ in range(3):
        if there(*place()[:2]) or door(x, z, angle) or walk_into(into, back, there, angle):
            return True
    return False


if not pass_door(-57, 47, 1024, (-58.5, 47), lambda x, z: x < -80):        # the gate of the alley
    fail('the gate of the alley did not open')
at('alley', lambda x, z: x < -80)
# Between sheds, bins and fences: the points of a walk that got through.
walk((-94.5, 244.2), (-92.8, 244.2), (-91.8, 240), (-91.8, 235.5), (-92.5, 233), (-92.8, 231), (-93.8, 228.6), (-98.3, 228.3), (-101.4, 226.4),
     (-104, 226.6), (-107, 226.6), (-109.5, 225.1), near=0.7)
if not pass_door(-110, 224, 2048, (-110, 226.5), lambda x, z: x < -200):
    fail('the door at the end of the alley did not open')
at('dark-alley', lambda x, z: x < -200)
frames(300)                                            # what is found there holds Harry for a moment
walk((-268.3, 253.3), (-266.9, 247.8), (-265.1, 244.1), (-261.2, 244.1), (-258.3, 235.7), (-256.2, 228.3), (-253.3, 228.3), (-252, 222), near=0.8)
at('end-of-the-alley', lambda x, z: x < -200 or cafe())
for point in ((-252, 216), (-252, 222), (-252, 212), (-252, 222), (-257, 221), (-247, 221)):
    if cafe():
        break
    goto(*point, budget=2000)
frames(600)
at('cafe', lambda x, z: cafe())
# Chairs and tables stand between the door and the notepad, and the walker sometimes stays caught behind one: try several ways, then any point
# of the room (the same ones in every run), until the notepad is reached.
ways = [((1.5, 266.3), (3.0, 266.6)), ((3.2, 268.6), (3.2, 266.9)), ((0.6, 268.6), (0.8, 266.4), (3.0, 266.6)), ((3.8, 269.5), (3.6, 267.2))]
rng = random.Random(1514)
for attempt in range(60):
    walls.clear()
    for x, z in ways[attempt] if attempt < len(ways) else ((rng.uniform(0, 4.5), rng.uniform(266, 270.5)),):
        goto(x, z, budget=900, near=0.6)
    goto(4.2, 265.9, budget=900, near=0.4)
    x, z, _ = place()
    say(f'  way {attempt + 1} to the notepad ends at x {x:.1f} z {z:.1f}')
    if saved() or math.hypot(x - 4.4, z - 265.9) < 0.6:
        break
face(1024)
at('notepad', lambda x, z: cafe())
for n in range(60):                                    # the notepad's words, the card, the slot, the file
    if saved():
        break
    if u32(STATE) == INGAME:                           # a press from 30 cm too far does nothing: stand right at the counter and look at the pad
        goto(4.5, 265.9, budget=200, near=0.15)
        face((1024, 1069, 1120, 960)[n % 4])
    press('CROSS', after=150)
    if n % 4 == 3:
        shot('saving')
if not saved():
    fail('no save on the memory card')
frames(600)
shot('saved')
say('saved on the memory card, state', u32(STATE))
report()
print('ROUTE SAVE OK')
