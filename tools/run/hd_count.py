#!/usr/bin/env python3
"""hd_count.py: the HD draw counter and the memory, place by place: route_save.py (main menu, streets, alley, cafe, save), then out of the
card's screen to a free spot of the cafe: the inventory, and the map button (at this point Harry has no map: a line of text); then the pause
(a picture, not counted), then route_far.py (the first creature, out of the cafe, the town). With the argument "options": the options screen
only.
  GAME_HD=work/hd/full tools/run/run.sh build-release tools/run/hd_count.py [options]          (start with no memory card)
Writes logs/hd-count.json (hd-count-options.json): for each place [draws made in HD, draws asked about] (docs/hd-coverage.json wants these) and the most memory the game
held. Without GAME_HD the counts are 0: run it that way for the memory without the pack. HD_SHOTS / HD_PLACES work as in any route."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import steps  # noqa: E402
from steps import W, call, frames, press, reach, say, u32  # noqa: E402

scenes, last, memory = {}, [0, 0], [0]
game = subprocess.check_output(['lsof', '-nP', '-tiTCP:%s' % os.environ.get('GAME_PORT', '4383'), '-sTCP:LISTEN'], text=True).split()[0]
taken = steps.shot


def shot(name):
    """every named picture of a route ends a place: what was drawn since the one before belongs to it"""
    path = taken(name)
    if name != 'look':
        c = call('hd_textures')
        now = [c.get('applied_draws', 0), c.get('draw_queries', 0)]
        part = scenes.setdefault(name, [0, 0])
        part[0] += now[0] - last[0]
        part[1] += now[1] - last[1]
        last[:] = now
        memory[0] = max(memory[0], int(subprocess.check_output(['ps', '-o', 'rss=', '-p', game], text=True)) // 1024)
        say(f'  place {name}: {part[0]} of {part[1]} draws in HD, memory {memory[0]} MB at most')
        with open(f'{W}/logs/hd-count{"-options" if sys.argv[1:] else ""}.json', 'w') as f:
            json.dump({'scenes': scenes, 'memory_mb': memory[0]}, f, indent=1)
    return path


steps.shot = shot                                      # before walk.py and route_save.py take their own name of it
from walk import menu  # noqa: E402

say(f"dithering mode {call('dithering').get('mode')} (0 off, 1 on, 2 fine)")

if sys.argv[1:] == ['options']:                        # a run of its own: the way back to "Start" is not needed
    menu()
    frames(200)
    press('DOWN', after=40)                            # Load, Continue, Start, Option: with no save the mark is on Start
    press('CROSS', after=200)
    shot('options')
    for n in range(10):                                # down the list, to see what the screen offers (a language?)
        press('DOWN', after=30)
    shot('options-end')
else:
    import route_save  # noqa: E402,F401
    from walk import goto  # noqa: E402

    def in_play():
        return u32(0x800BC2AC) == 11

    reach('ingame', in_play, keys='TRIANGLE CIRCLE', limit=60)          # out of the card's screen
    goto(3.0, 266.6, budget=900, near=0.6)
    for name, key in (('inventory', 'SELECT'), ('no-map', 'TRIANGLE')):
        press(key, after=250)
        shot(name)
        reach(f'ingame-after-{name}', in_play, keys=f'{key} CIRCLE TRIANGLE', limit=60)
        frames(100)
    from walk import place                             # the pause, with the dithering setting of this run: RIGHT must not turn
    for attempt in range(3):                           # a line still on the screen takes the first START to close: press again
        press('START', after=100)
        before = place()[2]
        taken('pause')
        press('RIGHT', hold=40, after=20)
        held = place()[2]
        if held == before:
            break
    press('START', after=100)
    press('RIGHT', hold=40, after=20)
    say(f'pause: facing {before}, {held} after RIGHT in the pause, {place()[2]} after RIGHT out of it (START no. {attempt + 1})')
    if held != before or place()[2] == held:
        steps.fail('the pause does not hold, or does not let go')
    import route_far  # noqa: E402,F401              # on past the first save: the first creature, then the town
print('HD COUNT:', json.dumps({'scenes': scenes, 'memory_mb': memory[0]}))
