#!/usr/bin/env bash
# Counts overworld region files bigger than 1 MB whose centre lies outside the square pregeneration radius R
# (MIGRATION.md 2-2: 20 or more means players really travel there). Usage: count-outside.sh <radius>
set -eu
R=${1:?usage: count-outside.sh <radius>}
find ${REGION:-/srv/cosmos/world/region} -name 'r.*.mca' -size +1M -printf '%f\n' |
  awk -F. -v R="$R" '{ x = $2 * 512 + 256; z = $3 * 512 + 256; if (x < 0) x = -x; if (z < 0) z = -z; if ((x > z ? x : z) > R) n++ } END { print n + 0 }'
