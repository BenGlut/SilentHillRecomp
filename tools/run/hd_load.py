#!/usr/bin/env python3
"""hd_load.py: route_save.py (power-on, a new game, the streets, the alley, the cafe, a save) while every second the longest picture and the sound
gaps are read. Run it with and without a pack (GAME_HD=...) and compare.
  SOUND_MUTED=1 GAME_AUDIO=coreaudio tools/run/run.sh build-release tools/run/hd_load.py"""
import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import call, frame, say, u32  # noqa: E402

long_ones, cells, START = [], set(), time.time()


def watch():
    seen = None
    while True:
        try:
            p = call('perf', reset=1)
            gaps = call('audio_stats').get('out', {}).get('underruns')
            state = u32(0x800BC2AC)
            ms = p.get('max_us', 0) // 1000
            if seen is None:
                seen = gaps
            if ms >= 100 or gaps != seen:
                long_ones.append((ms, gaps - seen, state))
                say(f'HD load {time.time() - START:6.1f} s frame {frame()}: longest picture {ms} ms, new sound gaps {gaps - seen}, state {state}')
                seen = gaps
            if state == 11:
                from walk import place
                x, z, _ = place()
                cells.add((int(x // 40), int(z // 40)))
        except (OSError, ValueError, TypeError, ImportError):
            return
        time.sleep(1)


threading.Thread(target=watch, daemon=True).start()
try:
    import route_save  # noqa: E402,F401
finally:
    h = call('hd_textures')
    print('HD textures:', {k: h[k] for k in h if k in ('replacements', 'draw_queries', 'matched_draws', 'applied_draws')})
    print(f'HD load: {len(long_ones)} seconds with a picture over 100 ms or a sound gap, longest {max((v[0] for v in long_ones), default=0)} ms, '
          f'sound gaps {sum(v[1] for v in long_ones)}, map squares of 40 m walked: {len(cells)}')
