# Silent Hill Recompiled

Silent Hill for the PlayStation (Europe (PAL), disc SLES-01514), translated to native code for macOS, Windows and Linux with
[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp).

**A horror game for adults:** the game itself opens with a warning about violent and disturbing images.

**Early work: there is nothing to download yet.** A script has started the game on a Mac (Apple M4) as far as the title, a new game, the opening movie
and the first steps in the fog; no person has played it. [NOTES.md](NOTES.md) says what is known.

You need your own copy of the game. No code, picture or sound from the disc is stored here: the game is built on your computer from your
own disc image, a `.cue` file with its `.bin` file.

## Build from source (tried on macOS only)

```bash
git clone --recursive <this repository>
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Silent_Hill
```

It needs a C and C++ compiler, CMake, Ninja and Python 3.11 or newer.

Unofficial fan project. Silent Hill belongs to its owners. Licence: [LICENSE](LICENSE).
