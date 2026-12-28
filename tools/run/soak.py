#!/usr/bin/env python3
"""soak.py <minutes>: route_save.py (power-on to the save at the cafe), then stay in the same run until <minutes> are done, walking in the cafe
and opening the item screen and the map. Once a minute: the speed, the sound gaps, unknown code and what the interpreter ran.
SOUND_MUTED=1 (a real sound device at volume 0): nothing can be audible, so the count is real only if the device itself took the sound.
Started by player.sh gate on the program a new player built."""
import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import call, fail, frame, frames, press, put, shot, say, u32  # noqa: E402

LENGTH = 60 * float(sys.argv[1] if len(sys.argv) > 1 else 30)
START = time.time()
sys.argv = sys.argv[:1]


def numbers():
    a = call('audio_stats')
    host = next(t for t in a['taps'] if t['name'] == 'host')
    return dict(frame=frame(), clock=time.monotonic(), underruns=a.get('out', {}).get('underruns'), host=host['frames'] / (host['rate'] or 44100),
                audible=host['audible'], mode=a.get('out', {}).get('mode'), active=a.get('out', {}).get('active'), miss=call('dispatch_stats').get('miss_total'), interp=call('dirty_ram_stats').get('insns_run'))


def pictures(seconds=10):
    """Fields passed and how often the game changed the picture it shows, while Harry turns."""
    put(1, 'RIGHT')
    f0, t0 = frame(), time.monotonic()
    shown, swaps = None, 0
    while time.monotonic() - t0 < seconds:
        g = call('gpu_state')
        at = (g['display_x'], g['display_y'])
        swaps += shown is not None and at != shown
        shown = at
    f1, t1 = frame(), time.monotonic()
    put(1)
    return (f1 - f0) / (t1 - t0), swaps / (t1 - t0)


def watch_gaps():
    """Say when each sound gap happens, and on which screen: the count at the end does not."""
    seen = zero['underruns']
    while True:
        time.sleep(0.5)
        try:
            now = call('audio_stats').get('out', {}).get('underruns')
            if now != seen:
                say(f"gap at {time.strftime('%Y-%m-%d %H:%M:%S')}: {now} so far (+{now - seen}), state {u32(STATE)}")
                seen = now
        except (OSError, ValueError, TypeError):
            return                                     # the game is gone


zero = numbers()                                       # the sound device is counted from here, the route included
say(f"before the route: sound gaps {zero['underruns']}")
from walk import INGAME, STATE, goto, place  # noqa: E402
threading.Thread(target=watch_gaps, daemon=True).start()
import route_save                                      # noqa: E402,F401  (runs the route, ends with "ROUTE SAVE OK")

first = last = numbers()
minute, slowest = 0, 1000.0
round_of = 0
while time.time() - START < LENGTH:
    end = time.time() + 60
    speed, new = pictures()
    while time.time() < min(end, START + LENGTH):
        x, z, _ = place()
        if u32(STATE) != INGAME:                       # a screen or a text is open: close it
            press('CIRCLE', after=60)
            if u32(STATE) != INGAME:
                press('CROSS', after=60)
            continue
        goto(*((1.5, 266.3) if round_of % 2 else (4.0, 266.0)), budget=600, near=0.7)
        round_of += 1
        if round_of % 6 == 3:
            press('SELECT', after=150)                 # the item screen
            shot('items')
            press('SELECT', after=150)
        elif round_of % 6 == 0:
            press('TRIANGLE', after=150)               # the map
            shot('map')
            press('TRIANGLE', after=150)
    now = numbers()
    minute += 1
    rate = (now['frame'] - last['frame']) / (now['clock'] - last['clock'])
    slowest = min(slowest, rate)
    x, z, _ = place()
    say(f"minute {minute}: {rate:.2f} fields/s over the minute, {speed:.2f} while turning with {new:.1f} new pictures/s, underruns {now['underruns']}, "
        f"unknown {now['miss']}, interpreted {now['interp'] - last['interp']}, state {u32(STATE)}, x {x:.1f} z {z:.1f}")
    last = now
    if now['miss']:
        fail('code was called that nobody translated')
total = last['clock'] - first['clock']
if minute:
    say(f"after the route: {total / 60:.1f} minutes, {(last['frame'] - first['frame']) / total:.2f} fields/s, slowest minute {slowest:.2f}")
last = numbers()
took, lasted = last['host'] - zero['host'], last['clock'] - zero['clock']
say(f"whole run {(time.time() - START) / 60:.1f} minutes, {(last['frame'] - zero['frame']) / lasted:.2f} fields/s; sound device took {took:.0f} s in "
    f"{lasted:.0f} s ({took / lasted:.3f}, {last['mode']}, active {last['active']}, {last['audible']} audible frames), "
    f"underruns {last['underruns']}, unknown {last['miss']}, interpreted {last['interp']}")
shot('end')
if last['underruns'] != 0:
    fail('the sound had gaps')
muted = os.environ.get('SOUND_MUTED') == '1'
if last['mode'] != 'bridge-pull' or last['active'] != 1 or took < (0.97 if muted else 0.93) * lasted:
    fail('the sound device did not take the sound at its speed: the count of gaps says nothing')
if not muted and not last['audible']:
    fail('no sound was heard by the device: the run says nothing about sound')
print('SOAK OK')
