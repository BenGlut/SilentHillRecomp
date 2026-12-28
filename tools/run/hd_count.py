#!/usr/bin/env python3
"""hd_count.py: the HD draw counter and the memory, place by place: route_save.py (main menu, streets, alley, cafe, save), inventory and map;
with the argument "options", the options screen.
  GAME_HD=work/hd/full tools/run/run.sh build-release tools/run/hd_count.py [options]          (start with no memory card)
Writes logs/hd-count.json (hd-count-options.json): for each place [draws made in HD, draws asked about] (docs/hd-coverage.json wants these) and the most memory the game
held. Without GAME_HD the counts are 0: run it that way for the memory without the pack. HD_SHOTS / HD_PLACES work as in any route."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import steps  # noqa: E402
from steps import W, call, frames, press, say  # noqa: E402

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

    press('SELECT', after=200)
    shot('inventory')
    press('SELECT', after=200)
    press('TRIANGLE', after=200)
    shot('map')
print('HD COUNT:', json.dumps({'scenes': scenes, 'memory_mb': memory[0]}))
