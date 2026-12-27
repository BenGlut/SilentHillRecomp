#!/usr/bin/env python3
"""seg.py: one stretch of a route, from a save state (or from power-on) to the next save state, with pictures to look at.
  tools/run/run.sh build-release tools/run/seg.py <step>...
Steps, in order:
  menu               from power-on to the main menu
  boot               from power-on to the first street, after the opening has walked by itself
  load:N  save:N     save state slot N (kept in saves-test/)
  UP:100             hold these buttons for 100 frames, then release ('UP+SQUARE:200' = run)
  wait:100           no button for 100 frames
  tap:CROSS          press once; tap:CROSS*5 presses five times, 30 frames apart
  shot:name          a picture in logs/shots
  still:name         a picture at the internal resolution (IR=4x) in logs/shots, for the public pages
  peek:ADDR:N        print N words from ADDR
  muted              check that the game made sound and that none of it reaches the device (volume 0)
  locate             check the player's record by turning and walking once (needs control of Harry and free ground)
  face:A             turn on the spot to look along A
  goto:X,Z[,NEAR]    walk there (metres of the map, as the map program writes them); turns, runs, taps through texts
  door:X,Z,A         walk up to the door at X,Z, look along A (4096 a full turn) and press until the player is moved
Each step prints the frame, the game's state word and the player's place."""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import OUT, call, fail, frames, press, put, ram, report, say, shot, u32  # noqa: E402
from walk import STATE, boot, door, face, goto, locate, menu, place  # noqa: E402


def savestate(op, slot):
    before = call('savestate_status')
    r = call('savestate', op=op, slot=slot)
    if not r.get('ok'):
        fail(f'save state {op} {slot}: {r}')
    frames(30)                                         # applied at the next safe point
    say(f'{op} {slot}:', {k: v for k, v in call('savestate_status').items() if k not in ('id', 'ok')}, '(before:', before.get('generation'), ')')


for step in sys.argv[1:]:
    what, _, arg = step.partition(':')
    if what == 'boot':
        boot()
    elif what == 'menu':
        menu()
    elif what in ('load', 'save'):
        savestate(what, int(arg))
    elif what == 'wait':
        frames(int(arg))
    elif what == 'tap':
        key, _, times = arg.partition('*')
        for _ in range(int(times or 1)):
            press(key, after=24)
    elif what == 'shot':
        shot(arg)
    elif what == 'still':
        r = call('screenshot_hires', path=os.path.abspath(f'{OUT}/{arg}.png'))
        if not r.get('ok'):
            fail(f'no picture {arg}: {r}')
    elif what == 'muted':
        taps = {t['name']: t['audible'] for t in call('audio_stats')['taps']}
        say('audible frames:', taps)
        if not max(taps['spu_out'], taps['cd_in']) or taps['host']:
            fail('the volume is not 0, or the game has made no sound yet')
    elif what == 'locate':
        locate()
    elif what == 'door':
        door(*(float(v) for v in arg.split(',')))
    elif what == 'goto':
        x, z, *near = (float(v) for v in arg.split(','))
        goto(x, z, near=near[0] if near else 1.3)
    elif what == 'face':
        face(int(arg))
    elif what == 'peek':
        address, n = arg.split(':')
        address = int(address, 16)
        words = struct.unpack(f'<{int(n)}i', ram(address, int(n) * 4))
        for i in range(0, len(words), 4):
            print(f'  0x{address + 4 * i:08X}', ' '.join(f'{w:11d}' for w in words[i:i + 4]))
    else:
        put(1, what)
        frames(int(arg))
        put(1)
        frames(4)
    say(step, '-> state', u32(STATE), 'x {:.1f} z {:.1f} facing {}'.format(*place()))
report()                                               # fails on code that nobody translated
print('SEG OK')
