#!/bin/bash
# player.sh <kit.zip> <new folder> <setup|gate|start|steps>: what a new player does with the kit, in a hidden window and silent (after Crash Bash's).
# Heavy: tools/heavy_lock.sh silenthill-kit-setup ... setup; tools/heavy_lock.sh silenthill-gate ... gate. The folder goes under work/.
#  setup   unzip, open the program, click Generate & rebuild (SETUP_CLICK="x,y"; "none" = only a picture of the window), wait until the built
#          game opens by itself. The disc is given on the command line: a script cannot drive the "Browse Disc" file window.
#  gate    open the built program, press PLAY, walk from power-on to the save at the cafe and stay until 30 minutes are done at 4x
#          (soak.py); quit; start again, press PLAY, "Continue" (route_load.py).
#  start   <label>: PLAY, a new game for two minutes, the clock time of each sound gap (start.py)
#  close   [n]: open the built program n times (20), the launcher closed by the script at its 120th frame: does a window ever close by itself?
#  steps   open the built program, press PLAY and run seg.py's steps: player.sh <kit> <folder> steps menu shot:a ... (the folder keeps its cards)
source "$(dirname "$0")/env.sh"; Z="$1"; K="$2"; L="$W/logs/player"; mkdir -p "$L"; CUE="$W/$(ls ISO/*.cue | head -1)"; : "${SETUP_CLICK:=374,783}"
# GAME_AUDIO=coreaudio SOUND_MUTED=1: the real sound device, the game's volume set to 0 in the kit's settings.toml (the run stays silent).
export SDL_AUDIO_DRIVER="${GAME_AUDIO:-dummy}" SDL_AUDIODRIVER="${GAME_AUDIO:-dummy}" PSX_VSYNC=0
[ "${GAME_AUDIO:-dummy}" = dummy ] || [ "$SOUND_MUTED" = 1 ] || { echo "a real sound device needs SOUND_MUTED=1"; exit 2; }
# A sleeping screen leaves the launcher undrawn and no click arrives, in silence: wake it and keep it awake while this script runs.
caffeinate -u -t 5; caffeinate -d -i -w $$ &
R=""; M=""; trap '[ -n "$M" ] && kill $M 2>/dev/null; [ -n "$R" ] && kill $R 2>/dev/null' EXIT
# GAME_PORT: another debug port, for a test that runs beside others on the same computer.
export GAME_PORT="${GAME_PORT:-4383}"
export SHOTS="$W/logs/shots-port-$GAME_PORT"         # its own pictures folder: a run beside this one empties logs/shots
port() { lsof -nP -iTCP:$GAME_PORT -sTCP:LISTEN >/dev/null 2>&1; }
launch() { # <launcher script> <log>: the built program in a hidden window, its pid in R
  [ "$SOUND_MUTED" = 1 ] && "$PY" tools/run/mute.py "$K/build-release/settings.toml"
  ( cd "$K/build-release" && PSX_DEBUG_SERVER=1 PSX_X_INPUT_INJECT_FULL=1 PSX_INTERNAL_RESOLUTION=4x PSX_AA_MODE=off LNG_FORCE_USABLE_BOUNDS=1920x1080 LNG_TEST_HIDDEN=1 PSX_HIDDEN_WINDOW=1 \
      LNG_SCRIPT="$1" exec ./Silent_Hill --debug-port $GAME_PORT --disc "$CUE" ) > "$2" 2>&1 & R=$!
}
game() { # <name> <script> [arguments]: PLAY in the window, the script, then stop the game
  local n="$1"; shift; port && { echo "port $GAME_PORT is in use"; exit 1; }
  launch "wait:60;shot:$L/$n-launcher.png;play" "$L/$n-game.log"
  for _ in $(seq 240); do port && break; kill -0 $R 2>/dev/null || break; sleep 0.5; done
  port || { echo "FAILED: the game did not open"; tail -8 "$L/$n-game.log" | cut -c1-300; exit 1; }
  grep -q '\[dbg\] script' "$L/$n-game.log" || { echo "FAILED: the launcher took no script, PLAY was never pressed"; exit 1; }
  : > "$L/$n-rss.txt"; ( while kill -0 $R 2>/dev/null; do ps -o rss= -p $R >> "$L/$n-rss.txt"; sleep 10; done ) & M=$!
  uptime; CARD_ROOT="$K" "$PY" "$@"; local c=$?; uptime
  kill $M 2>/dev/null; wait $M 2>/dev/null; M=""; kill $R 2>/dev/null; wait $R 2>/dev/null; R=""
  echo "$n: exit $c, memory at most $(sort -n "$L/$n-rss.txt" | tail -1 | awk '{printf "%d", $1/1024}') MB"
  [ $c = 0 ] || { grep -v 'overflow dropped' "$L/$n-game.log" | tail -5 | cut -c1-300; BAD=1; return 1; }
}
# The Mac indexes a freshly installed folder for a while: a start measured then measures the indexing. Wait for it, 3 minutes at most.
indexing() { ps -Ao %cpu=,comm= | awk '/\/mds|mdworker/ { s += $1 } END { printf "%d", s }'; }
calm() {
  local t=$(date +%s) c
  while c=$(indexing); [ "$c" -ge 10 ] && [ $(( $(date +%s) - t )) -lt 180 ]; do sleep 5; done
  echo "indexing (mds, mdworker) at $c % of a core after $(( $(date +%s) - t )) s of waiting"
}
case "$3" in
setup)
  [ -e "$K" ] && { echo "$K exists"; exit 2; }
  Z="$(cd "$(dirname "$Z")" && pwd)/$(basename "$Z")"; mkdir -p "$K" && unzip -q "$Z" -d "$K" || exit 1; K="$(cd "$K" && pwd)"
  echo "zip $(shasum -a 256 "$Z" | cut -c1-16)"; KP="$PATH"; cd "$K" || exit 1; echo "VERSION $(cat VERSION)"; T=$(date +%s)
  # SEED_CACHE=1: a test machine that cannot download (no certificates in its Python) gets the build's one download placed beforehand, from
  # .cache/ of the project; the build checks its SHA-256 before use. A player's own setup downloads it.
  [ "$SEED_CACHE" = 1 ] && { mkdir -p .cache && cp -R "$W/.cache/overlay-toolchain" .cache/ || exit 1; echo "overlay toolchain archive placed beforehand"; }
  S="wait:120;shot:$L/setup1.png"; [ "$SETUP_CLICK" != none ] && S="$S;click:$SETUP_CLICK;wait:600;shot:$L/setup2.png;wait:54000" || S="$S;quit"
  env -i KIT_PATH="$KP" PSX_VSYNC=0 SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" LNG_FORCE_USABLE_BOUNDS=1920x1080 LNG_TEST_HIDDEN=1 LNG_SCRIPT="$S" CUE="$CUE" \
    zsh -lc 'export PATH="$KIT_PATH"; echo "python3: $(python3 --version)"; exec ./Silent_Hill --disc "$CUE"' > "$L/setup.log" 2>&1 & R=$!
  [ "$SETUP_CLICK" = none ] && { wait $R; R=""; tail -3 "$L/setup.log" | cut -c1-200; exit 0; }
  sleep 20; grep -q '\[dbg\] script' "$L/setup.log" || { echo "FAILED: the setup window took no script, nothing was clicked"; exit 1; }
  for i in $(seq 300); do sleep 5; grep -q "game config .*build-release" "$L/setup.log" && break; kill -0 $R 2>/dev/null || break
    [ "$i" = 36 ] && [ ! -d build-release ] && { echo "nothing is being built after 3 minutes: see setup2.png"; break; }; done; sleep 10
  grep -q "game config .*build-release" "$L/setup.log" || { echo "FAILED: the game's window did not open"; tail -8 "$L/setup.log" | cut -c1-300; exit 1; }
  echo "built, and the game's window opened by itself: $(( $(date +%s) - T )) s"; head -1 "$L/setup.log"
  [ -d build-release/overlay_toolchain/python ] || { echo "FAILED: the built game has no overlay toolchain: overlays would run interpreted"; exit 1; }
  grep "overlay toolchain" "$L/setup.log" | tail -1 | cut -c1-200; du -sh .
  kill $R; wait $R 2>/dev/null; R=""; pkill -f "$K/build-release/Silent_Hill"; true ;;
gate)
  K="$(cd "$K" && pwd)"; cd "$W" || exit 1; rm -rf "$SHOTS"; mkdir -p "$SHOTS"
  ls "$K"/saves/*.mcd "$K"/build-release/saves/*.mcd 2>/dev/null && { echo "the kit folder already has memory cards: unzip a new one"; exit 1; }
  BAD=0; game play tools/run/soak.py "${SOAK_MIN:-30}"   # a failed long run still lets the restart and "Continue" be seen
  mv "$SHOTS" "$L/shots-play"; mkdir -p "$SHOTS"
  game load tools/run/route_load.py
  mv "$SHOTS" "$L/shots-load"; mkdir -p "$SHOTS"; find "$K/saves" "$K/build-release/saves" -name 'card1.mcd' -exec ls -l {} \; 2>/dev/null
  exit $BAD ;;
start)   # <label>: a new game for two minutes, the clock time of each sound gap, and what was compiled then
  K="$(cd "$K" && pwd)"; cd "$W" || exit 1; rm -rf "$SHOTS"; mkdir -p "$SHOTS"; n="start-${4:-run}"; mark="$(mktemp)"
  # A label that begins with "cold" or "noauto": a new player's first start, with nothing compiled yet.
  case "$4" in cold*|noauto*) rm -rf "$K/build-release/cache" "$K/build-release/overlay_captures.json" "$K/build-release/overlay_captures.json.d" ;; esac
  calm
  echo "compiled before the run: $(find "$K/build-release/cache" -type f 2>/dev/null | wc -l | tr -d ' ') files"
  BAD=0; game "$n" tools/run/start.py 120
  echo "compiled during the run (time, files):"; find "$K/build-release/cache" -type f -newer "$mark" -exec stat -f '%Sm' -t '%H:%M:%S' {} + 2>/dev/null | sort | uniq -c | awk '{print "  " $2 " " $1}'
  rm -f "$mark"; exit $BAD ;;
close)
  K="$(cd "$K" && pwd)"; cd "$W" || exit 1; export SDL_EVENT_LOGGING=1; BAD=0      # SDL writes every event of the window in the log
  for i in $(seq "${4:-20}"); do
    [ "$i" -le 3 ] && rm -rf "$K/build-release/cache" "$K/build-release/overlay_captures.json" "$K/build-release/overlay_captures.json.d"
    rm -f "$L/close-$i.png" "$L/close-$i.system.log"; t="$(date '+%Y-%m-%d %H:%M:%S')"
    launch "wait:120;shot:$L/close-$i.png;quit" "$L/close-$i.log"; pid=$R
    for _ in $(seq 120); do kill -0 $R 2>/dev/null || break; sleep 0.5; done
    if kill -0 $R 2>/dev/null; then kill $R; end="still open after 60 s"; else end="ended"; fi
    wait $R; c=$?; R=""
    if [ -f "$L/close-$i.png" ]; then got="reached frame 120"; else
      got="CLOSED BY ITSELF"; BAD=1
      /usr/bin/log show --style compact --info --start "$t" --predicate "processID == $pid OR eventMessage CONTAINS \"Silent_Hill\"" > "$L/close-$i.system.log" 2>/dev/null
    fi
    echo "launch $i at $t: $got, $end, exit code $c; window events: $(grep -aoE 'SDL_EVENT_(QUIT|TERMINATING|WINDOW_CLOSE_REQUESTED|WINDOW_FOCUS_LOST|WINDOW_DESTROYED)' "$L/close-$i.log" | sort | uniq -c | tr '\n' ' ')"
    tail -30 "$L/close-$i.log" | cut -c1-300 > "$L/close-$i.tail"; [ "$got" = "reached frame 120" ] || cat "$L/close-$i.tail"
    rm -f "$L/close-$i.log"
  done
  exit $BAD ;;
steps)
  K="$(cd "$K" && pwd)"; cd "$W" || exit 1; shift 3; rm -rf "$SHOTS"; mkdir -p "$SHOTS"
  BAD=0; game steps tools/run/seg.py "$@"
  rm -rf "$L/shots-steps"; mv "$SHOTS" "$L/shots-steps"; mkdir -p "$SHOTS"; exit $BAD ;;
*) sed -n 2,8p "$0"; exit 2 ;;
esac
