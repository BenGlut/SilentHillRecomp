# Silent Hill (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 634,877,712 bytes, MD5 980eaef02b5d8476964d9d37ffaa01cc, SHA-1 ca67a93e507b999a0040242362162e442f2ba07e, CRC-32 1788aa2e.
- Serial SLES-01514. Program SLES_015.14: load 0x80010000, entry 0x80012F5C, size 0x14000.

## Study (step 3, read on the disc; a running game has not confirmed it yet)

- **Start program** `SLES_015.14` (84 KB): a loader and the PSY-Q libraries. It is the same, byte for byte, as the one the
  silent-hill-decomp project studies (SHA-256 f044da13…a2c).
- **Archive** `SILENT.` (96 MB): 2,280 files, listed by a table of 2,310 entries at offset 0xB8FC of the start program
  (`python3 -I tools/assets/sh_files.py ISO/*.cue`). Folders: 1ST, ANIM, BG, CHARA, ITEM, MISC, SND, TEST, TIM, VIN to VIN5, XA.
- **Programs loaded later**, with their addresses written in the start program (`tools/aot_profile.py` checks them):
  engine `1ST/BODYPROG.BIN` (669 KB) at 0x80025690; 43 map programs per language at 0x800CB370 (`VIN` English, `VIN2` to
  `VIN5` the other four); item texts at 0x800C8B68; options, save, credits and movie screens at 0x801E2600.
- **Scrambling:** only the two programs of `1ST/` are XORed on the disc (seed 0, step 0x01309125, multiplier 0x03A452F7).
  Nothing else is packed. Unscrambled, they match the published checksums, as do 226 of the 238 programs (the other 12 are test maps and two
  unused files that have none published).
- **Disc:** one data track, no CD audio. `HILL.` (456 MB, XA) holds the movies, speech and streamed music; the rest of
  the sound is sequenced (`SND/*.VAB` banks and `*.KDT` scores).
- **Video:** European program; no read of the BIOS region letter (0xBFC7FF52) anywhere, so OpenBIOS cannot push it to 60 Hz.
- **Protection:** none of the usual marks of LibCrypt (no write to the debug registers in any program). Proof still to come
  from the running game: no `GetlocP` command on the route.
- **Pads:** one player, no multitap. **Saves:** memory card. **Game state:** `g_GameWork` 0x800BBD18, state word
  0x800BC2AC (7 main menu, 11 in game, 18 options; the function table is at 0x800A9358).

Pictures on the disc: [docs/hd-places.md](docs/hd-places.md).

## The fog, the grain and the two renderers

The fog of the first street is made of smooth colour steps with the console's grain over them (compared on a Mac mini M4, same route, same
place, native resolution; neither was compared with a real console):

| OpenGL (the reference) | Software |
|---|---|
| ![the street with the grain](docs/pictures/fog-opengl.png) | ![the street with bands of colour](docs/pictures/fog-software.png) |

- The console's graphics chip adds a small 4x4 pattern to shaded polygons before it cuts their colours to 15 bits, when the game asks for it.
- The OpenGL renderer does the same (`[video] dithering`; the engine's default is `on`).
- The software renderer does not (`psxrecomp/runtime/src/gpu_sw_renderer.c`, "no dithering here"), so the road shows bands of colour.
  This is the framework's behaviour, not this game's.

**This game sets `[video] dithering = "off"` since 0.3.0.** At four times the console's resolution the pattern, still drawn on the
320-wide grid, covers the whole picture in 4x4 blocks and hides the fog and the HD textures. The same 100 pictures of the foggy street
were made with `on`, `fine` and `off` (Mac mini M4, 4x, HD textures on): `fine` leaves a fine grain and faint steps in the dark fog,
`off` (true colour) shows the most detail and no bands; the snow and the HD draw count are the same in the three. A player who wants the
console's look picks Display > Dithering in the game's menu.

## The colours of the HD pictures

The pack keeps at most 256 colours a picture. Each of its 5831 pictures (0.2.0's pack, 29 December 2026) was compared with the original from
the disc (`colours_kept.py` of the Resident Evil 2 project): in the ten that differ most in hue, looked at side by side, no coloured thing
loses its colour (red, yellow, blue and cyan stay). The reduction is unchanged.

`TIM/BG_ETC.TIM` (flakes and other small things) keeps palettes of its own inside the picture, beside the eleven of its table: rows 96 to
111, two of 16 colours a row. The falling snow uses them. Since 0.3.0 the pack holds those 32 palettes too; before, the snow was most of the
textured draws left without HD (not the walls, as `docs/hd-coverage.json` of 0.2.0 says).

## Build mode: no diagnostic recorders in the player's program

`CMakeLists.txt` asks for `PSX_BUILD_MODE=release` when nothing else was asked: the engine's diagnostic recorders are left out. A
development build (`tools/run/build.sh measure`, in `build-measure/`) keeps them; a test that reads a recorder needs it.

## Measures

First street, engine f33b5dde, Mac mini M4, 2026-12-27, window hidden, sound to a dummy device; other jobs were running on the machine
(load about 4). Same route (`tools/run/measure.py`), the recorders being the only difference.

| | Player's program | With the recorders |
|---|---|---|
| Speed (49.75 is full speed) | 49.68 fields a second | 49.79 fields a second |
| New pictures a second in the street | 24.9 | 24.9 |
| Resident memory, at most | 190 MB | 800 MB |
| Sound underruns | 0 | 0 |

- The street shows one new picture every second field, with or without the recorders. Not compared with a real console.
- The main menu is an interlaced screen (320x510); the street is progressive (320x255). The engine paces the first at 49.99
  fields a second and the second at 49.75 (from `game.log`; the speed on the menu was not measured).
- The first time a map program is visited it is interpreted until the computer has compiled it in the background: in one run with an
  empty cache, 62 million instructions (3 % of all), at full speed. With the cache filled: about 3,000 to 4,000 instructions.

### The kit, as a new player

macOS kit unzipped in an empty folder on a Mac mini M4, built by its own setup window, played by a script (2026-12-27 and 28).

| | Engine 95c5969d, alone on the machine | Engine 95c5969d, other jobs running |
|---|---|---|
| Length | 30.1 minutes, from power-on | 30.0 minutes, from power-on |
| Speed (49.75 is full speed) | 49.74 fields a second | 49.62 fields a second |
| Resident memory, at most | 247 MB | 241 MB |
| Code the program did not know | 0 | 0 |
| Sound gaps (sound to a dummy device) | 2, both in the first minute | 18, 17 of them in the first 71 seconds |

The release engine, a10dd7b4, the same day on another Mac mini M4, alone, with the real sound device at volume 0:

| | Engine a10dd7b4 |
|---|---|
| Length | 30.0 minutes from a fresh install: nothing compiled, no memory card |
| Speed (49.75 is full speed) | 49.75 fields a second after the route, slowest minute 49.74 |
| Resident memory, at most | 250 MB |
| Code the program did not know | 0 |
| Sound gaps | 2: at the loading screen of the new game, and going into the cafe |
| Two more starts of 2 minutes | first with nothing compiled: 1 gap (loading screen); second: none |

Each of these gaps came with one picture about half a second late, while a place was loading. The route ran from power-on to the save at
the cafe (the script had to try several ways to the notepad), then quit, start and "Continue".

- The setup built the game in 150 to 160 seconds; its one download was already on the machine.
- The route from power-on to the save at the cafe ran in one piece, then the game was quit, started again and loaded with "Continue".
- Not compared: the music's level with a console.
- About 0.3 % of the instructions were interpreted: the code of a new place runs that way until the computer has compiled it.
- The sound gaps at the start were looked at: the engine's known cause on macOS (a freshly compiled file checked when the game loads it)
  was not it. The engine was then moved to a10dd7b4.
- The gap of a first start was not found again with the build of 0.2.0 (29 December 2026, Mac mini M4, real sound device at volume 0): 13
  cold starts from power-on to the first street, no gap in any, whether the game compiled in the background as shipped (4), not at all (3)
  or gently (6). Five more of the 18 planned starts did not start. Going into the cafe was not covered.

0.3.0, measured on a Mac mini M4 (29 and 30 December 2026):

- Update of a 0.2.0 folder: the 7 files of the player (memory card, save state, settings) identical; the old save state loads and "Continue"
  works. With HD on, the first PLAY made the pack again and opened the game after 1203 s; the second opened after 5 s.
- 20 minutes by `tools/run/soak.py` from a new game, HD on, dithering off, real sound device at volume 0: 49.76 fields a second (slowest
  minute 49.76), no sound gap, no unknown code, 1186 MB at most. Harry walked or turned in 9.7 of the 20 minutes.
- HD count from power-on to the first creature in the cafe (`docs/hd-coverage.json`): 27373263 of 27411987 textured draws, 1303 MB at most.
- Past the first save, on an earlier build with dithering on: items taken, the first creature shot dead with 15 rounds, out of the
  cafe, 35 m west until the street is blocked; no sound gap. With dithering off the script reached the creature but fired from the door
  and did not kill it: `tools/run/route_far.py` needs a firing place.
- The door of the cafe keeps Harry in ("Maybe I should check for something useful before leaving") until the things on the counter are taken.

## The words on screen

Main menu, options, pause, inventory, the message about the missing map, the save screens and the subtitles were seen in the running
game, and their sentences found on the disc: nothing was missing. Not compared with a console or an emulator.

- With one item, the inventory's ring shows an empty place to the right of it. Not compared with a console.
- The portrait of the status box has a dark band that moves. The software renderer draws it too: it is the game's own picture.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4383. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh silenthill-gen tools/run/generate.sh
tools/heavy_lock.sh silenthill-build tools/run/build.sh
tools/heavy_lock.sh silenthill-first tools/run/run.sh build-release tools/run/first_run.py
tools/heavy_lock.sh silenthill-measure tools/run/measure.sh build-release build-measure   # speed and memory
tools/heavy_lock.sh silenthill-route-seg tools/run/run.sh build-release tools/run/seg.py boot save:1   # one stretch of a route
```

## The route and its points

`tools/run/walk.py` reads the player's record (0x800B9614: x, height, z in 1/4096 m, then the angles; 4096 is a full turn, 0 looks
toward +z, 1024 toward +x) and walks to points given as the map programs write them. The record's layout and the points of the maps
were read in silent-hill-decomp; the address was found on this disc.

| Step of the route | Where (x, z) | What happens |
|---|---|---|
| Alley gate | -57, 47, facing +x | Cross opens it: the alley, at -96, 247 |
| Dark alley | -270, 255 | "It's getting darker": Cross goes on |
| End of the alley | -252, 216 to 222 | The scene there ends in the cafe |
| Red notepad | 4.2, 266, facing +x | The save screen (state word 16) |

`tools/run/seg.py` plays one stretch from a save state with pictures; `route_save.py` then `route_load.py` are the proof of the
memory card from power-on.

On the software side, a script's walk is not a player's: it bumps into walls and presses Cross when Harry does not move.
