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
