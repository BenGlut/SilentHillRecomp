#!/usr/bin/env python3
"""route_load.py: after route_save.py, a new start of the game: the main menu's "Continue" must bring the player back to the notepad.
  tools/run/run.sh build-release tools/run/route_load.py"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import fail, frames, press, report, say, shot, u32  # noqa: E402
from walk import INGAME, STATE, menu, place  # noqa: E402


def at_the_notepad():
    x, z, _ = place()
    return u32(STATE) == INGAME and math.hypot(x - 4.5, z - 265.9) < 1.0


menu()
press('CROSS', after=60)                               # "Continue" is the line the menu proposes when the card holds a save
end = time.time() + 120
while not at_the_notepad():
    if time.time() > end:
        fail('the save did not come back')
    frames(60)
frames(600)                                            # the loading picture, then the room
if not at_the_notepad():
    fail('the player did not stay at the notepad')
x, z, h = place()
say(f'loaded from the memory card: x {x:.1f} z {z:.1f} facing {h}')
shot('loaded')
report()
print('ROUTE LOAD OK')
