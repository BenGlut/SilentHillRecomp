#!/usr/bin/env python3
"""route_walk.py: from power-on to the title, a new game, and the first steps in the fog. Waits on the game's state word.
  tools/heavy_lock.sh silenthill-walk tools/run/run.sh build-release tools/run/route_walk.py
Prints the video rate, how long each screen took, the disc commands sent (0x11 GetlocP is what a LibCrypt check needs),
the programs' unknown calls, what was interpreted and the sound."""
import collections
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import call, frame, frames, pixels, put, press, reach, recorded, report, same, say, shot, u32  # noqa: E402

STATE = 0x800BC2AC                                     # g_GameWork.gameState, see NOTES.md
MENU, INGAME = 7, 11
commands = {}
STARTED = time.monotonic()


def disc_commands():
    r = recorded('cdrom_command_history', count=2048)
    for e in r['entries'] if r else []:
        commands[e['seq']] = e['cmd']


def state(wanted):
    def there():
        disc_commands()
        return u32(STATE) == wanted
    return there


print('video:', call('vblank_rate'))
reach('menu', state(MENU), keys='START', limit=300, patience=600)
frames(60)
shot('title')
say('title reached; state', u32(STATE))
reach('ingame', state(INGAME), keys='CROSS CROSS START', limit=420, patience=500)
for i in range(8):                                     # the opening may hold the player for a while
    frames(150)
    shot(f'wait{i}')
    disc_commands()
    say('state', u32(STATE))
before = pixels(shot('before'))
for i in range(6):
    put(1, 'UP')
    frames(100)
    shot(f'walk{i}')
    disc_commands()
    say('walking, state', u32(STATE))
put(1)
moved = not same(before, pixels(shot('after')))
disc_commands()
counts = collections.Counter(commands.values())
if commands:
    print('disc commands:', dict(sorted(counts.items())), 'seen', len(commands), 'of', max(commands) + 1)
    print('GetlocP (0x11) sent:', counts.get('0x11', 0))
else:
    print('disc commands: not recorded (player build; GetlocP is counted on build-measure/)')
report()
# A gap count of 0 means something only when the sound device really took the sound.
host = next(t for t in call('audio_stats')['taps'] if t['name'] == 'host')
heard = host['frames'] / host['rate']
print(f"host took {heard:.1f} s of sound ({host['audible']} audible frames) in a run of {time.monotonic() - STARTED:.1f} s")
if not host['frames'] or not host['audible']:
    sys.exit('FAILED: the sound device took nothing audible, the sound figures say nothing')
if u32(STATE) != INGAME:
    sys.exit(f'FAILED: the route ends in state {u32(STATE)}, not in the game')
if not moved:
    sys.exit('FAILED: holding UP changed nothing on the screen')
print(f'ROUTE OK at frame {frame()}: now look at logs/shots')
