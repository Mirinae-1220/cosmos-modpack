#!/usr/bin/env bash
# Sends console commands to the running server over RCON (local only) and prints the answers, one line each.
#   /srv/cosmos-ops/rcon.sh list
#   /srv/cosmos-ops/rcon.sh list "chunky progress"
set -u
DIR=/srv/cosmos
OPS=$(dirname "$(readlink -f "$0")")
prop() { grep -m1 "^$1=" "$DIR/server.properties" | cut -d= -f2- || true; }
export RCON_PASSWORD; RCON_PASSWORD=$(prop rcon.password)
export RCON_PORT; RCON_PORT=$(prop rcon.port); RCON_PORT=${RCON_PORT:-25598}
exec timeout 120 python3 -I "$OPS/rcon.py" "$@"
