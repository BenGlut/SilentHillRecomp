<h1 align="center">Silent Hill Recompiled</h1>

<p align="center">
  <b>The 1999 PlayStation horror game, running as a native program on your computer.</b><br>
  No BIOS to find. Built from <i>your own</i> disc.
</p>

<p align="center">
  <img src="docs/readme/hero.webp" alt="Harry walks along a street of the town, in the fog, under falling snow" width="640">
</p>

<p align="center"><sub>Recorded from this port at four times the console's resolution, played by a script.</sub></p>

> [!WARNING]
> **A horror game for adults.** The game itself opens with a warning about violent and disturbing images.

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no game code or data from the disc. The game is built on your
> computer from your disc image.

## Contents

- [What it looks like](#what-it-looks-like)
- [What works](#what-works)
- [Play in four steps](#play-in-four-steps)
- [Controls](#controls)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source) and [framework](#framework)
- [Credits](#credits), [license](#license) and [legal](#legal)

## What it looks like

| | | |
|:---:|:---:|:---:|
| <img src="docs/screenshots/title.jpg" alt="The main menu: Load, Continue, Start, Option"> | <img src="docs/screenshots/street.jpg" alt="Harry runs past a shop sign with a crab, in the fog"> | <img src="docs/screenshots/mailbox.jpg" alt="A mailbox on the pavement of the foggy street"> |
| <img src="docs/screenshots/cafe.jpg" alt="Harry at the counter of the cafe, where the notepad saves the game"> | <img src="docs/screenshots/inventory.jpg" alt="The inventory with the handgun and its description"> | <img src="docs/screenshots/save.jpg" alt="The save screen: the memory card with one save at the cafe"> |

<p align="center"><sub>Pictures from this port, at four times the console's resolution.</sub></p>

## What works

| | |
|---|---|
| **How far** | From power-on to the first save: the foggy street, the alley and the cafe. Past it, a script has shot the first creature, left the cafe and walked a short stretch of street (on an earlier build, before the fog change). The rest of the game is not tested yet |
| **Speed** | The original speed of the European disc in every one of 30 minutes (49.74 to 49.76 fields a second of 49.75 after the route, 0.1.0) and over 20 minutes with HD textures on (49.76, 0.3.0), on a Mac mini M4. The game itself draws 25 new pictures a second in the street |
| **Sound** | 2 short gaps in 30 minutes from a fresh install (0.1.0), each while a place was loading. None in 20 minutes with HD textures on (0.3.0) |
| **Memory** | 250 MB at most without HD textures (0.1.0); 1.3 GB with them, from power-on to the first creature (0.3.0) |
| **HD textures** | A switch in the launcher, off by default, that makes them from your own disc: about 20 minutes on a Mac mini M4, 0.45 GB of disk when done, and up to 4 GB of disk and 8 GB of memory while it is made. From power-on to the first creature, 99.9 in 100 textured draws are in HD, at the normal speed. The fog and the grain stay as they are |
| **Fog** | The console's dithering, which shows as small squares at a higher resolution, is off by default. Display > Dithering turns it back on |
| **Memory card** | Saved at the cafe, quit, started again, loaded with "Continue" |
| **Languages** | The disc has English, French, German, Spanish and Italian. Only English was run |
| **BIOS** | None to find: the free OpenBIOS is built in |

This is an **early version**. A script played it on macOS (Apple Silicon), and the first steps in the foggy street on a Windows 11 PC
(Core i5-6500, Intel HD Graphics 530; speed and sound were not measured there); no person has played it yet, a real controller
is not tested, and the music's level was not compared with a console. [NOTES.md](NOTES.md) says what was measured. On Linux: installed from the kit
on a fresh Ubuntu 24.04 (x86-64) with the packages below; the game starts. Speed, sound and a graphics card were not tested there. Tell us how far you get:
[open an issue](https://github.com/BenGlut/SilentHillRecomp/issues) with your system and the place in the game.

## Play in four steps

### 1. Download the game for your system

| macOS | Windows | Linux |
|:---:|:---:|:---:|
| Apple Silicon (M1 or newer) | Windows 10 / 11, 64-bit | x64 |
| `…-macos-arm64.zip` | `…-windows-x64.zip` | `…-linux-x64.zip` |
| **Played by a script** | Built from the kit on a Windows 11 PC; the first steps in the street played | Starts on Ubuntu 24.04, not yet played |

All three are on the **[latest release page](https://github.com/BenGlut/SilentHillRecomp/releases/latest)**. Unzip yours into a
new folder of its own.

### 2. Have your disc image ready

You need the **European (PAL) disc, SLES-01514** (the one with five languages), as a `.cue` file with its `.bin` file beside
it. To make an image from your own disc, use [redumper](https://github.com/superg/redumper) with a CD drive.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | Install `cmake`, `ninja`, `python3` (3.11 or newer) and `gcc`/`g++` (or `clang`) from your package manager. |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open **`Silent_Hill`** (`Silent_Hill.exe` on Windows).
2. In the setup window, click **Browse Disc** and choose your `.cue` file. Leave the BIOS as it is.
3. Click **Generate & rebuild…** and wait while the game is built.
4. The launcher opens by itself. Click **Confirm BIOS and Disc**, then **▶ PLAY**.

The first time you reach a new area, the computer finishes translating it in the background.

Your saves are the memory card files in the folder you unzipped: in **`saves`**, or in **`build-release/saves`** if you changed
settings in the setup window. Keep a copy of them before you change version.

> [!TIP]
> **macOS says the app "cannot be opened" or "is damaged"?** The download is not signed by Apple. In Terminal, run this once
> on the folder you unzipped (adjust the path), then open the game again:
> ```bash
> xattr -dr com.apple.quarantine ~/Documents/SilentHill
> ```

## Controls

The buttons of the original pad, on the keyboard:

| Pad | Key | In the game (default settings) |
|:---:|:---:|---|
| D-pad | Arrow keys | Walk forward and back, turn |
| Cross | `X` | Examine, act, choose |
| Square | `Z` | Run |
| Circle | `S` | Flashlight |
| Triangle | `A` | Map |
| L1 / R1 | `Q` / `W` | Step sideways |
| L2 | `E` | Look around |
| R2 | `R` | Ready the weapon |
| Select | Right `Shift` | Inventory |
| Start | `Enter` | Pause |

Every key can be changed in the launcher's **Controller** page.

## Troubleshooting

<details>
<summary><b>The build does not accept my disc</b></summary>

Only the European version, SLES-01514, is supported. Choose the `.cue` file, not the `.bin`, and keep both in the same folder.
</details>

<details>
<summary><b>"No module named 'tomllib'", or the setup stops at once</b></summary>

Python is too old: it must be 3.11 or newer, and the one that comes with macOS is not. Install a newer one with
`brew install python`, then open the game from a new Terminal window. `python3 --version` shows which one is used.
</details>

<details>
<summary><b>Still stuck?</b></summary>

[Open an issue](https://github.com/BenGlut/SilentHillRecomp/issues) with your system, the step where it stops and the last
lines shown in the terminal.
</details>

## Build from source

The kit is the simple way to play. To work on the project, with the tools of step 3:

```bash
git clone --recursive https://github.com/BenGlut/SilentHillRecomp
```

```bash
cd SilentHillRecomp
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Silent_Hill
```

## Framework

The game's MIPS code is translated to C ahead of time by [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), then
compiled for your computer. The launcher is [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui).
[NOTES.md](NOTES.md) explains how the disc and the programs of the game work.

## Credits

- **[psxrecomp and recomp-ui](https://github.com/RetroPortingToolKit)**: the recompiler, the runtime and the launcher.
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios)** of the PCSX-Redux project (MIT): the free PlayStation BIOS.
- **[silent-hill-decomp](https://github.com/shdecompilations/silent-hill-decomp)**: the people who studied this game first. Facts
  from their work (where programs are loaded, how the player's record and the map events are laid out) helped the test
  scripts find their way. No code of theirs is copied here.

## License

[PolyForm Noncommercial 1.0.0](LICENSE) for this project's own work. The submodules keep their own licenses.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by Konami. Names and pictures belong to their owners.
No game data is distributed here: use a disc you own, and keep the built game for yourself.
