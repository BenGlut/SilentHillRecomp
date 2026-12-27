#!/usr/bin/env python3
"""route_movie.py: a new game with no press after the difficulty, to watch the opening scenes and movie run by themselves.
  tools/heavy_lock.sh silenthill-route-movie tools/run/run.sh build-release tools/run/route_movie.py
Takes a picture every 100 frames until the game is playable, and prints the game state, the music/speech input of the sound chip and the disc
commands. The pictures must be looked at: a changing picture does not prove the movie is right."""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import call, frames, pixels, press, reach, recorded, report, same, say, shot, u32  # noqa: E402

STATE = 0x800BC2AC                                     # g_GameWork.gameState, see NOTES.md
MENU, INGAME = 7, 11
commands = {}


def disc_commands():
    r = recorded('cdrom_command_history', count=2048)
    for e in r['entries'] if r else []:
        commands[e['seq']] = e['cmd']


def cd_in():
    return next(t for t in call('audio_stats')['taps'] if t['name'] == 'cd_in')['audible']


reach('menu', lambda: u32(STATE) == MENU, keys='START', limit=300, patience=600)
frames(60)
press('CROSS', after=60)                               # START: the difficulty list
press('CROSS', after=0)                                # NORMAL, and no press from here on
old, changed, heard, ingame_for = None, 0, cd_in(), 0
for i in range(120):
    frames(100)
    new = pixels(shot(f'movie{i:03d}'))
    changed += old is not None and not same(old, new)
    old = new
    disc_commands()
    state = u32(STATE)
    say('state', state, 'movie sound input +', cd_in() - heard)
    heard = cd_in()
    ingame_for = ingame_for + 1 if state == INGAME else 0
    if ingame_for >= 25:
        break
counts = collections.Counter(commands.values())
if commands:
    print('disc commands:', dict(sorted(counts.items())))
    print('GetlocP (0x11) sent:', counts.get('0x11', 0))
else:
    print('disc commands: not recorded (player build)')
print('pictures that differ from the one before:', changed, 'of', i)
report()
print('MOVIE RUN DONE: now look at logs/shots')
