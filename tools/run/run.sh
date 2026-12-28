#!/bin/bash
# run.sh <build folder> <script.py> [arguments]: start the game hidden and silent on port 4383 with its own memory cards, run the script, stop the game.
# A game run is heavy: tools/heavy_lock.sh silenthill-first tools/run/run.sh build-release tools/run/first_run.py
# Started over SSH the game may get no window: it is then started again with --headless. The pictures come from the game's video memory, and it runs
# as fast as it can: no speed measured there counts. GAME_WINDOW=--headless asks for that at once.
# GAME_ARGS adds to the game's command line: GAME_ARGS='--renderer software' for a reference picture without the graphics card.
# PSX_VSYNC=0: with the screen of the computer asleep, a picture that waits for the screen never comes and the game stops after a few frames.
# PSX_X_INPUT_INJECT_FULL=1: the script may plug the pads in; without it a computer with no pad gives the game none.
source "$(dirname "$0")/env.sh"; DIR="$1"; SCRIPT="$2"; shift 2; rm -rf "${SHOTS:-logs/shots}" logs/walk; mkdir -p "${SHOTS:-logs/shots}" saves-test
export PSX_VSYNC=0 PSX_X_INPUT_INJECT_FULL=1 SDL_AUDIO_DRIVER="${GAME_AUDIO:-dummy}" SDL_AUDIODRIVER="${GAME_AUDIO:-dummy}" PSX_DEBUG_SERVER=1 PSX_INTERNAL_RESOLUTION="${IR:-native}" PSX_AA_MODE=off
# GAME_AUDIO=coreaudio SOUND_MUTED=1: the real sound device, the game's volume set to 0 in the build's settings.toml (the run stays silent).
[ "${GAME_AUDIO:-dummy}" = dummy ] || [ "$SOUND_MUTED" = 1 ] || { echo "a real sound device needs SOUND_MUTED=1"; exit 2; }
[ "$SOUND_MUTED" = 1 ] && "$PY" tools/run/mute.py "$DIR/settings.toml"
[ -n "${IR:-}" ] || export PSX_SUPERSAMPLE=1.0             # IR=4x: draw at four times the console's resolution (film, stills)
export GAME_PORT="${GAME_PORT:-4383}"                      # another port for a run beside others on the same computer
listening() { lsof -nP -iTCP:$GAME_PORT -sTCP:LISTEN >/dev/null 2>&1; }
listening && { echo "port $GAME_PORT is in use"; exit 1; }
# GAME_HD=<pack folder>: with the option "HD Textures (from your disc)" on, as the launcher sets it, and this pack. Put back at the end.
MODS="$DIR/mods"; PACK="$MODS/texture-packs/SLES-01514-dualpass"
options_off() { [ -n "${GAME_HD:-}" ] || return 0; rm -f "$PACK"; mv -f "$MODS/state.toml.before" "$MODS/state.toml"; }
if [ -n "${GAME_HD:-}" ]; then
  GAME_HD="$(cd "$GAME_HD" && pwd)"; export GAME_HD; [ -f "$GAME_HD/Hashes.ini" ] && [ ! -e "$PACK" ] || { echo "no pack in $GAME_HD, or one is there already"; exit 1; }
  mkdir -p "$MODS/texture-packs"; [ -f "$MODS/state.toml" ] || echo 'format_version = 2' > "$MODS/state.toml"; cp "$MODS/state.toml" "$MODS/state.toml.before"
  ln -s "$GAME_HD" "$PACK"
  printf '\n[[package]]\nid = "silent-hill.hd-textures"\n\n[[feature]]\npackage_id = "silent-hill.hd-textures"\nid = "hd-textures"\nenabled = true\n' >> "$MODS/state.toml"
fi
CUE="$(ls ISO/*.cue | head -1)"; G=""; trap '[ -n "$G" ] && { kill $G 2>/dev/null; wait $G 2>/dev/null; }; options_off' EXIT
start() {                                   # 0 = the game runs and its debug server listens
  echo "window: $1"
  ( cd "$DIR" && exec ./Silent_Hill --no-launcher "$1" --game game.toml --disc "$W/$CUE" --memcard-dir "$W/saves-test" --debug-port $GAME_PORT ${GAME_ARGS:-} ) > logs/game.log 2>&1 &
  G=$!
  for _ in $(seq 120); do listening && return 0; kill -0 $G 2>/dev/null || return 1; sleep 0.5; done
  return 1
}
MODE="${GAME_WINDOW:---hidden-window}"
if ! start "$MODE"; then
  echo "the game did not start:"; tail -5 logs/game.log; cp logs/game.log logs/game-first-try.log
  [ "$MODE" = --headless ] && exit 1
  kill $G 2>/dev/null; wait $G 2>/dev/null; start --headless || { tail -20 logs/game.log; exit 1; }
fi
"$PY" "$SCRIPT" "$@"; RC=$?
tail -20 logs/game.log; exit $RC
