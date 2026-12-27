#!/usr/bin/env python3
"""find_player.py: where the player's position and heading are in this disc's memory, found by walking and turning in the first street.
  tools/run/run.sh build-release tools/run/find_player.py
Prints the words that move when Harry walks and stay still when he stands. Nothing of the memory is written to disk."""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import call, frames, put, ram, reach, say, shot, u32  # noqa: E402

STATE = 0x800BC2AC                                     # g_GameWork.gameState, see NOTES.md
MENU, INGAME = 7, 11
LOW, SIZE = 0x800A0000, 0x60000                        # the engine's variables: its state words are here


def words():
    return struct.unpack(f'<{SIZE // 4}i', ram(LOW, SIZE))


def hold(keys, n):
    put(1, keys)
    frames(n)
    put(1)
    frames(40)                                         # he stops
    return words()


reach('menu', lambda: u32(STATE) == MENU, keys='START', limit=300, patience=600)
reach('ingame', lambda: u32(STATE) == INGAME, keys='CROSS CROSS START', limit=420, patience=500)
frames(1200)                                           # the opening walks by itself, then the player has the street
shot('street')
still0 = words()
frames(60)
still1 = words()
walk1 = hold('UP', 80)
walk2 = hold('UP', 80)
turn1 = hold('RIGHT', 30)
turn2 = hold('RIGHT', 30)
shot('turned')
say('state', u32(STATE))

# A position in 1/4096: it moves by the same kind of step both times, and not while he stands or turns.
moving = []
for i in range(SIZE // 4):
    a, b, c, d, e = still1[i], walk1[i], walk2[i], turn1[i], turn2[i]
    s1, s2 = b - a, c - b
    if still0[i] == a and 0x400 < abs(s1) < 0x40000 and 0x400 < abs(s2) < 0x40000 and s1 * s2 > 0 and d == c and e == d:
        moving.append((LOW + 4 * i, a, b, c))
print(f'{len(moving)} words move with a step forward:')
for at, a, b, c in moving[:80]:
    print(f'  0x{at:08X} {a / 4096:9.3f} {b / 4096:9.3f} {c / 4096:9.3f}')

# A heading: a half word that stays while he walks straight and turns by the same step each time (4096 is a full turn).
halves = lambda w: struct.unpack(f'<{SIZE // 2}h', struct.pack(f'<{SIZE // 4}i', *w))
h0, h1, h2, h3, h4 = (halves(w) for w in (still1, walk1, walk2, turn1, turn2))
heading = []
for i in range(SIZE // 2):
    s1, s2 = (h3[i] - h2[i]) % 4096, (h4[i] - h3[i]) % 4096
    if h0[i] == h1[i] == h2[i] and 100 < min(s1, 4096 - s1) and abs(min(s1, 4096 - s1) - min(s2, 4096 - s2)) < 60:
        heading.append((LOW + 2 * i, h2[i], h3[i], h4[i]))
print(f'{len(heading)} half words turn with him:')
for at, a, b, c in heading[:80]:
    print(f'  0x{at:08X} {a:6d} {b:6d} {c:6d}')
print('FIND DONE')
