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

## First look in the game (2026-12-28)

`tools/run/hd_sheet.sh` on a Mac mini (M6), engine 63ee6e9c: the unbroken route from power-on to the first save, run once to note what the game
draws, then once without HD, once with pass 1 and once with both passes.

| Measured | |
|---|---|
| Pictures the game drew on the route (sheet and colour table) | 362, of which 322 found on the disc, in 38 files; 40 not found |
| Pack for those 38 files | 344 pictures: pass 1 37.6 MB; both passes 548.5 MB, made in 168 s |
| Draws replaced with the switch on | 88 to 92 in 100 |
| Route with each pack | to the save, no failure |

- The game loads a picture whole, so the pictures made from the disc are found while it plays.
- The fog and the fine grain of the screen are the same in the three runs: the game draws them, they are not in the textures.
- With both passes the counter of the cafe and the poster behind it are clearly cleaner, and the mottled grain of the counter is smoothed away.
  On the street, the walls and the roofs the difference is very small.
- **Not yet right for a release:** the whole disc is about 400 million texels of pictures against 20 million here. At the same rate that is about
  0.7 GB in pass 1 and 10 GB in both passes, and near an hour of pass 2 on this computer (estimates, not measured). The town map and the loading
  tips are harmed by pass 2 (first sheet) and must keep pass 1.
- Switching the pack on or off in a running game (the debug command only) makes the engine forget which textures are loaded: compare separate
  runs. A player chooses before Play.
- Not looked at: indoor places beyond the cafe, enemies, menus, the maps in the game.

## A smaller pack (2026-12-28)

Asked for: both passes for every picture, and a pack of at most 1.5 GB. Tried in this order on the same 344 pictures of the route:

| Step | Pack of the 344 pictures | Time |
|---|---|---|
| Full colour, 4x | 548.5 MB | 168 s with both passes |
| 1. Palette PNG, at most 256 colours a picture, alpha classes kept, no dithering | 159.1 MB | 189 s more on one core |
| 2. The same, and streets, walls and roofs (`BG/THR*`, `BG/RS*`) saved at 2x | 85.0 MB (192 pictures at 2x) | |
| All of `BG/` at 2x, interiors too (not asked, tried) | 66.0 MB | |

3. Only the palettes a face of some level takes are made (`tools/assets/sh_models.py` reads the level models): the whole disc goes from 6269
   picture and palette pairs (379 million texels) to 5085 distinct ones in `BG/`, plus the rest; identical results are stored once. All 322
   pictures the route drew and that are on the disc are still made.

- Looked at, 4x full colour against the small version, on sheets and in the game (Mac mini M6): the colours cannot be told apart, and the
  darkest walls show no bands (mean difference 0.2 to 2.4 on 255). Signs on the street are slightly softer at 2x on a sheet, not in the game.
- Interiors at 2x were not distinguished from 4x at the cafe, poster included. No other interior was looked at.
- Five bits a colour would cut about a third more; it shows slight patches on dark walls when the picture is brightened. Not taken.
- Pass 1 for the whole disc: 5831 pictures, 347.6 MB, 403 s on a Mac mini (M6), pass 1 and the shrinking included.
- Both passes for the whole disc were **not made yet**. Estimate from the 344 pictures: about 2.1 GB with interiors at 4x, about 0.9 GB with
  all of `BG/` at 2x (people, objects and documents stay at 4x), about 1.5 GB with interiors at 4x and five bits a colour.

## Long pictures with the whole disc (2026-12-28)

`tools/run/hd_load.py`: the route to the first save (streets included), one second at a time, on a Mac mini (M6) alone on the machine, muted
real sound device. The pack is the pass 1 one of the whole disc (same picture sizes as with both passes, so the same memory to decode).

| Run | Seconds with a picture over 100 ms or a sound gap | Longest picture | Sound gaps |
|---|---|---|---|
| Without HD | 8 | 929 ms (start-up) | 0 |
| With HD | 5 | 527 ms (start-up) | 0 |
| With HD, again | 5 | 539 ms (in play, once) | 0 |

- No stall of the size of seconds at a place change, and no sound gap, with or without HD.
- One picture of 539 ms came in play in one of the two HD runs; at the same place the other HD run had 161 ms and the run without HD 140 ms.
  Its cause was not looked for.
- Two HD runs are few, and the route covers about ten squares of 40 m of the town.

## The whole disc, both passes (2026-12-28)

Of a level's textures, only the palettes a face takes are made, and with each palette only the parts its faces cover (`tools/assets/sh_models.py`).
That brings the AI's pages from 5005 to 874. Measured on a Mac mini (M4), as the launcher runs it (commit 2173b3e):

| | |
|---|---|
| Time, from the switch to the pack | 1127 s (19 minutes); Real-ESRGAN already there |
| Of which | pass 1 126 s, the AI 517 s, its pages back into textures 302 s, writing the pictures 157 s |
| Pictures | 5831, 448 MB on disk |
| Disk while it is made, at most | 3.0 GB |
| Memory of the largest process, at most | 7.5 GB (not tried on a computer with 8 GB) |

- Stopped while the pictures were being written, as the launcher's Cancel does, then started again: the AI was asked no page a second time
  (873 of 873 were there), the second run took 611 s, and the pack is the same as the one made without a stop, byte for byte. The stopped run
  took at most 4.0 GB of disk and 8.3 GB of memory.
- Checked without the game: the 362 textures the game drew on the route. Every background one found on the disc is covered by the parts made,
  251 of them by the whole texture.
- Counted in the running game (engine 042dc5e4, macOS, Mac mini M4, `tools/run/hd_count.py`, counts in [hd-coverage.json](hd-coverage.json)):
  from power-on to the first save, 92 in 100 textured draws are in HD (from 76 in the menu to 99 in the map and the save screens), 1.2 GB of
  memory at most. Most of the rest are walls and floors that the game loads again as one block of 160x240 words: their dots are in `BG/`, the
  engine cannot name the block.
- The estimates above (0.9 GB, 2.1 GB) were for whole textures, before this cut.
