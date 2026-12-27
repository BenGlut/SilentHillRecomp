#!/bin/bash
# measure.sh <build folder>...: measure.py on each folder in turn, with the game's resident memory read every two seconds (the highest is printed).
# A speed and memory measure takes the heavy queue: tools/heavy_lock.sh silenthill-measure tools/run/measure.sh build-release build-measure
cd "$(dirname "$0")/../.." || exit 1; mkdir -p logs; RC=0
for DIR in "$@"; do
  : > "logs/rss-$DIR.txt"
  # The one process this script's run.sh starts on port 4383; run.sh refuses to start when the port is taken.
  ( while sleep 2; do ps -Ao rss=,args= | grep '[S]ilent_Hill --no-launcher .*--debug-port 4383' | awk '{print $1}' >> "logs/rss-$DIR.txt"; done ) & S=$!
  tools/run/run.sh "$DIR" tools/run/measure.py > "logs/measure-$DIR.log" 2>&1 || RC=1
  pkill -P $S 2>/dev/null; kill $S 2>/dev/null; wait $S 2>/dev/null
  cp logs/game.log "logs/game-measure-$DIR.log"
  grep PSX_DIAGNOSTIC_RINGS "$DIR/CMakeCache.txt" >> "logs/measure-$DIR.log"
  awk -v d="$DIR" '$1 > m {m = $1} END {printf "memory: at most %.0f MB resident (%d readings, %s)\n", m / 1024, NR, d}' "logs/rss-$DIR.txt" | tee -a "logs/measure-$DIR.log"
  uptime >> "logs/measure-$DIR.log"
done
exit $RC
