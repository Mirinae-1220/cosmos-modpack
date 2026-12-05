#!/bin/bash
# Builds cosmos-death.jar without Gradle, compiling against an installed NeoForge server.
# usage: build.sh <server dir with libraries/ and mods/> [jdk bin dir]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SRV="$1"
JBIN="${2:-}"
[ -n "$JBIN" ] && JBIN="$JBIN/"
SEP=";"; [ "$(uname -s | cut -c1-5)" != "MINGW" ] && [ "$(uname -s | cut -c1-4)" != "MSYS" ] && SEP=":"
CP="$SRV/libraries/net/neoforged/neoforge/21.1.268/neoforge-21.1.268-server.jar"
while IFS= read -r j; do CP="$CP$SEP$j"; done < <(find "$SRV/libraries" -name "*.jar" ! -name "neoforge-21.1.268-server.jar")
for m in lightmanscurrency sophisticatedbackpacks sophisticatedcore curios; do CP="$CP$SEP$(ls "$SRV"/mods/$m-*.jar | head -1)"; done
OUT="$HERE/out"
rm -rf "$OUT"; mkdir -p "$OUT/classes"
"${JBIN}javac" --release 21 -nowarn -encoding UTF-8 -cp "$CP" -d "$OUT/classes" $(find "$HERE/src" -name "*.java")
cp -r "$HERE/resources/." "$OUT/classes/"
(cd "$OUT/classes" && "${JBIN}jar" --create --file "$OUT/cosmos-death-1.0.6.jar" .)
echo "$OUT/cosmos-death-1.0.6.jar"
