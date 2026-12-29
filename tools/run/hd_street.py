#!/usr/bin/env python3
"""hd_street.py: into the game as the menu offers it (Continue when the card has a save, else a new game), then the engine's count of textured draws made in HD and one picture at four times the size.
Started by player.sh hd, after the launcher made the pack."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import OUT, call, fail, frames, say  # noqa: E402
from walk import boot  # noqa: E402

boot()
a = call('hd_textures'); frames(300); b = call('hd_textures')
applied = b['applied_draws'] - a['applied_draws']; queries = b['draw_queries'] - a['draw_queries']
say(f"HD in game: {applied} of {queries} textured draws ({100 * applied / max(queries, 1):.1f} %), pictures in the pack {b.get('replacements')}")
say('HD picture:', call('screenshot_hires', path=f'{OUT}/hd-street.png'))
if applied < queries * .5:
    fail('the pack is made but the game is not drawn in HD')
print('HD SEEN OK')
