#!/usr/bin/env python3
"""keep.py: what an update must keep. route_save.py (the save on the memory card at the cafe), then a save state in slot 1 and where it was
made (CARD_ROOT/kept.json). kept.py reads both back. Started by player.sh keep."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import route_save  # noqa: E402,F401  (runs the route, ends with "ROUTE SAVE OK")
from steps import call, fail, frames, say, shot, u32  # noqa: E402
from walk import STATE, place  # noqa: E402

x, z, _ = place()
state = u32(STATE)                                        # the route ends on the card's screen, not on the street
r = call('savestate', op='save', slot=1)
if not r.get('ok'):
    fail(f'no save state: {r}')
frames(300)
json.dump([x, z, state], open(os.path.join(os.environ['CARD_ROOT'], 'kept.json'), 'w'))
say(f'save state in slot 1 at x {x:.1f} z {z:.1f}, state {state}')
shot('state-saved')
print('KEEP OK')
