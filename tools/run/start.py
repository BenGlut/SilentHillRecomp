#!/usr/bin/env python3
"""start.py [seconds]: a new game from the program's first seconds into the first street, with the clock time of each sound gap and of each
change of screen, to be laid beside what was compiled then and beside the system's own log. Started by player.sh start."""
import datetime
import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import call, frames, put, say, u32  # noqa: E402
from walk import STATE, boot  # noqa: E402

LENGTH = float(sys.argv[1] if len(sys.argv) > 1 else 120)


def clock():
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-5]


def sound():
    a = call('audio_stats')
    host = next(t for t in a['taps'] if t['name'] == 'host')
    return a.get('out', {}).get('underruns'), host['frames'] / (host['rate'] or 44100), a.get('out', {}).get('mode')


def watch():
    seen, screen = None, None
    while True:
        try:
            now, state = sound()[0], u32(STATE)
        except (OSError, ValueError, TypeError):
            return                                     # the game is gone
        if seen is None:
            say(f'{clock()} watching: gaps {now}, screen {state}')
        elif now != seen:
            say(f'{clock()} GAP {now} (+{now - seen}), screen {state}')
        if screen is not None and state != screen:
            say(f'{clock()} screen {screen} -> {state}')
        seen, screen = now, state
        time.sleep(0.25)


began, took0 = time.monotonic(), sound()[1]
threading.Thread(target=watch, daemon=True).start()
boot()
say(f'{clock()} in the street')
while time.monotonic() - began < LENGTH:
    put(1, 'RIGHT')
    frames(100)
    put(1)
    frames(50)
gaps, took, mode = sound()
lasted = time.monotonic() - began
say(f'{clock()} START done: gaps {gaps}, sound device took {took - took0:.1f} s in {lasted:.1f} s ({(took - took0) / lasted:.3f}, {mode})')
