# Where the pictures are (read on the disc, 2026-12-27; nothing counted in a running game yet)

1. `TIM/` (254 TIM, 15.9 MB, 221 of them full screen): title, options, save screens, town and building maps, documents, puzzles, endings.
2. `TIM/TIPS_E.., G.., R.., S.., T..` (75): the loading-screen tips, one set per language; other documents have no language copy.
3. `BG/` (694 TIM, 20.8 MB): the town and every building, drawn in 3D through the fog. The biggest share.
4. `CHARA/` (46 TIM) and `ITEM/` (23 TIM): people, creatures, inventory objects (their models in `ITEM/*.TMD`).
5. `1ST/` (10 TIM): the Konami logo, the memory card messages and two fonts, loaded at start.
6. Programs: 1 TIM inside a `1ST/` program; `tools/assets/sh_files.py` unscrambles both of them.
7. `HILL.` (456 MB, XA): movies (video decoded by the console's MDEC) with speech and music. Not textures: an HD pack leaves them as they are.
8. `TEST/` (16 TIM) is not used by the game, as far as the file table says.
9. No compressed picture was found (only `TEST/*.CMP`, unused). Raw pictures without a header, palettes changed by the program and pictures the
   program draws itself are not excluded: they show only in the running game (count of drawn textures without HD, C29).
10. Watch: fog, darkness, film grain and dithering are the look of the game; an HD picture is compared with the original before it is called better.

## First sheet: ten pictures through DualPass (2026-12-28)

`tools/assets/silenthill_hdpack.py --only …` made 46 pictures from ten files (33 s with pass 2 on a Mac mini). Each was looked at once, one
crop of 96 x 96 texels at 4x: original, pass 1, both passes. Nothing was seen in the running game.

| Picture | Both passes against the original |
|---|---|
| `TIM/MOTEL` (object, smooth colours) | clearly better |
| `BG/BG_T101` (shop sign) | letters and frame cleaner; the speckle is smoothed |
| `CHARA/HERO`, `ITEM/PIPE` | smoother; little to gain on the pipe |
| `BG/BG_T001` (wall and ground) | the speckle turns into blobs, a flat area gets faint stripes |
| `TIM/KEYMAP`, `TIM/PAPER1` | cleaner lines; the dithering of the page is gone, small print stays unreadable |
| `TIM/MP_0TOWN` (town map) | **harmed**: the figures of the scale change (25 reads as 15, 100m is broken) |
| `TIM/TIPS_E01` (loading tips) | **harmed**: thin strokes of the small text break |
| `1ST/FONT16` | about the same as pass 1 |

Pass 1 keeps every picture readable and keeps the dithering. So far: pass 1 alone for pictures that carry small text (tips, maps), after the
whole set has been looked at; both passes for objects and signs; the walls and the ground need a look in the game, under the fog.
