#!/bin/bash
# build.sh [measure]: the program, in build-release/. Heavy: start it with tools/heavy_lock.sh silenthill-build tools/run/build.sh
# measure: a second, slower program in build-measure/, with the engine's diagnostic recorders (tools/run/measure.py needs them for its counts).
# Speed and memory figures come from build-release/ only, which has no recorder.
set -eo pipefail
source "$(dirname "$0")/env.sh"
DIR=build-release; EXTRA=("--cmake-extra=-DPython3_EXECUTABLE=$PY"); [ "$1" = measure ] && { DIR=build-measure; EXTRA+=(--cmake-extra=-DPSX_DEBUG_TOOLS=ON --cmake-extra=-DPSX_BUILD_MODE=quick); }
T=$(date +%s)
"$PY" psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir $DIR --exe-basename Silent_Hill --no-pgo --no-toolchain-download "${EXTRA[@]}" 2>&1 | tee logs/$DIR.log | tail -40
[ "$(stat -f %m $DIR/Silent_Hill)" -ge "$T" ] || { echo "$DIR/Silent_Hill is not new" >&2; exit 1; }
grep PSX_DIAGNOSTIC_RINGS $DIR/CMakeCache.txt
echo "BUILD done"
