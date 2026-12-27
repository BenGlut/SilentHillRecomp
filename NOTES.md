# Silent Hill (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 634,877,712 bytes, MD5 980eaef02b5d8476964d9d37ffaa01cc, SHA-1 ca67a93e507b999a0040242362162e442f2ba07e, CRC-32 1788aa2e.
- Serial SLES-01514, volume . Program SLES_015.14: load 0x80010000, entry 0x80012F5C, size 0x14000.

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x80024000, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4383. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh silenthill-gen tools/run/generate.sh
tools/heavy_lock.sh silenthill-build tools/run/build.sh
tools/heavy_lock.sh silenthill-first tools/run/run.sh build-release tools/run/first_run.py
```
