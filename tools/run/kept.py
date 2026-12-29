#!/usr/bin/env python3
"""kept.py: from the main menu, load the save state that keep.py made (slot 1), check that the same screen is back at the same place, then leave
the card's screen and walk on. The memory card is checked by route_load.py, in a start of its own. Started by player.sh kept."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import call, fail, frames, reach, say, shot, u32  # noqa: E402
from walk import INGAME, STATE, goto, menu, place  # noqa: E402

was = json.load(open(os.path.join(os.environ['CARD_ROOT'], 'kept.json')))
menu()
r = call('savestate', op='load', slot=1)
if not r.get('ok'):
    fail(f'the save state was refused: {r}')
frames(600)
x, z, _ = place()
state = was[2] if len(was) > 2 else 16                 # 16: the card's screen, where route_save.py ends
say(f'after loading slot 1: state {u32(STATE)}, x {x:.1f} z {z:.1f} (saved: state {state}, {was[0]:.1f} {was[1]:.1f})')
shot('state-loaded')
if u32(STATE) != state or math.hypot(x - was[0], z - was[1]) > 0.5:
    fail('the save state did not bring the game back')
reach('ingame', lambda: u32(STATE) == INGAME, keys='TRIANGLE CIRCLE', limit=60)
goto(3.0, 266.6, budget=900, near=0.6)                # a free spot of the cafe, away from the counter (route_save.py's ways)
x2, z2, _ = place()
say(f'walked on from the loaded state: x {x2:.1f} z {z2:.1f}')
shot('state-walked')
if u32(STATE) != INGAME or math.hypot(x2 - x, z2 - z) < 0.5:
    fail('the loaded game does not play on')
print('STATE KEPT OK')
