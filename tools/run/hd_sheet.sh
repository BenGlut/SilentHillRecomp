#!/bin/bash
# hd_sheet.sh: build the game, play to the cafe with HD on, note the textures drawn, make the pack for their files in one and in two passes, and
# play three more times, without HD, with pass 1 and with both passes, taking each named place. Heavy, on a Mac with .cache/esrgan. Ends in work/hd/ and
# logs/shots-hd/. Nothing of it is ever committed: it is the game's artwork. KEEP_BUILD=1: the program is already built. KEEP_PACKS=1: the two packs too.
set -eo pipefail
source "$(dirname "$0")/env.sh"
CUE="$(ls ISO/*.cue | head -1)"; TOOL=tools/assets/silenthill_hdpack.py; H=work/hd
[ "${KEEP_BUILD:-}" = 1 ] || { tools/run/generate.sh; tools/run/build.sh; }
route() { rm -f saves-test/card*.mcd; IR=4x tools/run/run.sh build-release tools/run/route_save.py > logs/hd-route-$1.log 2>&1 || { tail -30 logs/hd-route-$1.log; exit 1; }; }
if [ "${KEEP_PACKS:-}" != 1 ]; then
  rm -rf $H; mkdir -p $H
  "$PY" -I -B $TOOL "$CUE" --out $H/seen --only 'TIM/MOTEL.TIM'
  HD_DUMP=1 GAME_HD=$H/seen SHOTS="$W/logs/shots-seen" route seen
  "$PY" -I -B tools/run/hd_seen.py "$CUE" $H/seen $H/files.txt | tee logs/hd-seen.log
  "$PY" -I -B $TOOL "$CUE" --out $H/pass1 --only "$(cat $H/files.txt)"
  T=$(date +%s); "$PY" -I -B $TOOL "$CUE" --out $H/both --ai .cache/esrgan --only "$(cat $H/files.txt)"; echo "both passes: $(($(date +%s) - T)) s"
fi
cat $H/both/status.txt; du -sh $H/pass1 $H/both
export HD_PLACES=street,after-the-chase,alley,dark-alley,end-of-the-alley,cafe,notepad
HD_SHOTS=original SHOTS="$W/logs/shots-hd-original" route original
HD_SHOTS=pass1 GAME_HD=$H/pass1 SHOTS="$W/logs/shots-hd-pass1" route pass1
HD_SHOTS=both GAME_HD=$H/both SHOTS="$W/logs/shots-hd-both" route both
grep -hE "HD at|ROUTE" logs/hd-route-original.log logs/hd-route-pass1.log logs/hd-route-both.log
