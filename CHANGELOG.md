# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

## 0.3.0 (2026-12-30)

- The fog is no longer covered in small squares at a higher resolution: the console's dithering is off by default. Display > Dithering in
  the game's menu brings it back.
- HD textures: the falling snow is in HD too; the game takes its palettes from inside the picture, and they were not read before. The HD
  textures are made again once after the update.
- Updating from 0.2.0 keeps the memory card, the save states and the settings.
- Known, as before: a short gap in the sound can happen while a place loads. None in 20 minutes of a script's run with HD textures on.

## 0.2.0 (2026-12-29)

- New switch in the launcher, "HD Textures (from your disc)", off by default: the textures are made on your computer from your own disc,
  4 times larger (walls and streets 2 times), OpenGL only. About 19 minutes on a Mac mini M4, 0.45 GB of disk when done, up to 4 GB of disk and
  8 GB of memory while it is made. On a script's way from power-on to the first save, 92 in 100 textured draws are in HD and the game keeps at
  most 1.2 GB in memory. Preparation that was stopped goes on where it was.
- Another pressing of the European disc is accepted by the setup when its game program is the same.
- Engine psxrecomp 042dc5e4.
- Updating from 0.1.0 keeps the memory card, the save states and the settings.
- Known, as in 0.1.0: a short gap in the sound can happen while a place loads. None in 11 minutes with HD textures on.

## 0.1.0 (2026-12-28)

- First version meant for players. The game is built on your computer from your own disc (Europe (PAL), SLES-01514).
- Engine psxrecomp a10dd7b4: interlaced screens run at the console's 49.99 fields a second, the others at 49.75.
- The program is built without the engine's diagnostic recorders: it kept at most 250 MB in memory over 30 minutes (Mac mini M4).

## 0.0.1 - not released

- Project folder and settings.
- The unchanged disc is translated and starts: title, new game, the opening movie, first steps in the fog (macOS, run by a script, not played).
- An icon of our own.
