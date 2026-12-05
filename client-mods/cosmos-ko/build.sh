#!/bin/bash
# Builds cosmos-ko.jar (client-only Korean supplement).
# usage: build.sh <server dir with libraries/ (for compiling)> <jdk bin dir> <lang dir: <ns>/ko_kr.json files>
set -euo pipefail
shopt -s nullglob
HERE="$(cd "$(dirname "$0")" && pwd)"
SRV="$1"; JBIN="$2/"; LANG="$3"
SEP=";"
CP="$SRV/libraries/net/neoforged/neoforge/21.1.268/neoforge-21.1.268-universal.jar"
while IFS= read -r j; do CP="$CP$SEP$j"; done < <(find "$SRV/libraries/net/neoforged/fancymodloader" -name "*.jar")
OUT="$HERE/out"; rm -rf "$OUT"; mkdir -p "$OUT/classes"
"${JBIN}javac" --release 21 -nowarn -encoding UTF-8 -cp "$CP" -d "$OUT/classes" $(find "$HERE/src" -name "*.java")
cp -r "$HERE/resources/." "$OUT/classes/"
for f in "$LANG"/*/ko_kr.json; do ns=$(basename "$(dirname "$f")"); mkdir -p "$OUT/classes/assets/$ns/lang"; cp "$f" "$OUT/classes/assets/$ns/lang/ko_kr.json"; done
(cd "$OUT/classes" && "${JBIN}jar" --create --file "$OUT/cosmos-ko.jar" .)
echo "$OUT/cosmos-ko.jar"
