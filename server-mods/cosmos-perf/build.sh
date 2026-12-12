#!/bin/bash
# Builds cosmos-perf.jar without Gradle against an installed NeoForge server.
# usage: build.sh <server dir with libraries/> [jdk bin dir]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SRV="$1"
JBIN="${2:-}"
[ -n "$JBIN" ] && JBIN="$JBIN/"
SEP=";"; [ "$(uname -s | cut -c1-5)" != "MINGW" ] && [ "$(uname -s | cut -c1-4)" != "MSYS" ] && SEP=":"
CP="$SRV/libraries/net/neoforged/neoforge/21.1.268/neoforge-21.1.268-server.jar"
while IFS= read -r j; do CP="$CP$SEP$j"; done < <(find "$SRV/libraries" -name "*.jar" ! -name "neoforge-21.1.268-server.jar")
OUT="$HERE/out"
rm -rf "$OUT"; mkdir -p "$OUT/classes"
"${JBIN}javac" --release 21 -proc:none -nowarn -encoding UTF-8 -cp "$CP" -d "$OUT/classes" $(find "$HERE/src" -name "*.java")
cp -r "$HERE/resources/." "$OUT/classes/"
(cd "$OUT/classes" && "${JBIN}jar" --create --file "$OUT/cosmos-perf-1.0.0.jar" .)
echo "$OUT/cosmos-perf-1.0.0.jar"
