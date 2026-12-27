#!/usr/bin/env python3
"""mute.py <settings.toml>: set the game's volume to 0 in the player's settings file, so that a run on a real sound device stays silent."""
import os
import re
import sys

p = sys.argv[1]
s = open(p).read() if os.path.exists(p) else ''
if not re.search(r'(?m)^\[audio\]', s):
    s += '\n[audio]\n'
body = re.search(r'(?ms)^\[audio\]\n(.*?)(?=^\[|\Z)', s)
kept = ''.join(line for line in body[1].splitlines(True) if not line.startswith('volume'))
open(p, 'w').write(s[:body.start(1)] + 'volume = 0\n' + kept + s[body.end(1):])
