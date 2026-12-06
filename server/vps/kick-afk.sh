#!/usr/bin/env bash
# Linux counterpart of kick-afk.ps1: clears the server for maintenance when everyone online is AFK.
# Samples every online player's position and view direction over RCON once a minute. If ALL players stay still
# for IDLE_MINUTES (default 15), it warns them in chat, waits one more minute, and kicks them if nobody moved.
# Exit codes: 0 = nobody online (already or after kicking), 1 = someone is active (do maintenance later), 2 = RCON failed.
# Usage: kick-afk.sh [--dry-run] [idle minutes]
set -u
DIR=/srv/cosmos
OPS=$(dirname "$(readlink -f "$0")")
DRY=0; [ "${1:-}" = "--dry-run" ] && { DRY=1; shift; }
IDLE=${1:-15}
prop() { grep -m1 "^$1=" "$DIR/server.properties" | cut -d= -f2- || true; }
export RCON_PASSWORD; RCON_PASSWORD=$(prop rcon.password)
export RCON_PORT; RCON_PORT=$(prop rcon.port); RCON_PORT=${RCON_PORT:-25598}
rcon() { timeout 60 python3 -I "$OPS/rcon.py" "$@" 2>/dev/null | sed -e 's/^[^>]*-> //'; }

players() {   # prints one name per line; exit 1 when RCON fails
    local r; r=$(rcon list)
    echo "$r" | grep -q 'There are' || return 1
    echo "$r" | sed -n 's/.*players online:\(.*\)$/\1/p' | tr ',' '\n' | sed 's/^ *//; s/ *$//' | grep -v '^$' || true
}
pose() {      # "x y z yaw pitch" for a player, empty when unreadable
    local p r; p=$(rcon "data get entity $1 Pos"); r=$(rcon "data get entity $1 Rotation")
    echo "${p##*[} ${r##*[}" | grep -oE -- '-?[0-9]+(\.[0-9]+)?(E-?[0-9]+)?[df]' | tr -d 'df' | tr '\n' ' '
}
moved() {     # half a block of position (boats bob on water) or 2 degrees of view direction counts as movement
    awk -v a="$1" -v b="$2" 'BEGIN { n = split(a, x, " "); split(b, y, " "); if (n != 5) exit 0
        for (i = 1; i <= 3; i++) { d = x[i] - y[i]; if (d < 0) d = -d; if (d > 0.5) exit 0 }
        for (i = 4; i <= 5; i++) { d = x[i] - y[i]; if (d < 0) d = -d; if (d > 2) exit 0 }
        exit 1 }'
}

declare -A FIRST SINCE
sample() {    # sets ACTIVE (empty when nobody moved) and LIST; returns 2 on RCON failure
    ACTIVE=""; LIST=$(players) || return 2
    local now p ps; now=$(date +%s)
    while read -r p; do
        [ -z "$p" ] && continue
        ps=$(pose "$p"); [ -z "$ps" ] && { ACTIVE="no data for $p"; return 0; }
        if [ -z "${FIRST[$p]:-}" ]; then FIRST[$p]=$ps; SINCE[$p]=$now; continue; fi
        if moved "${FIRST[$p]}" "$ps"; then ACTIVE="$p is active"; return 0; fi
    done <<< "$LIST"
    return 0
}

LIST=$(players) || { echo 'RCON did not answer'; exit 2; }
[ -z "$LIST" ] && { echo 'nobody online'; exit 0; }
while :; do
    sample || { echo 'RCON did not answer'; exit 2; }
    [ -n "$ACTIVE" ] && { echo "$ACTIVE"; exit 1; }
    [ -z "$LIST" ] && { echo 'everyone left'; exit 0; }
    now=$(date +%s); idle=999999
    while read -r p; do [ -z "$p" ] && continue; s=$(( (now - ${SINCE[$p]}) / 60 )); [ $s -lt $idle ] && idle=$s; done <<< "$LIST"
    [ $idle -ge "$IDLE" ] && break
    sleep 60
done
echo "AFK for ${IDLE}+ min: $(echo "$LIST" | paste -sd, -)"
[ $DRY -eq 1 ] && exit 0
rcon 'say 1분 뒤 점검을 위해 서버를 재시작합니다. 자리에 있다면 조금 움직여 주세요.' > /dev/null
sleep 60
sample || { echo 'RCON did not answer'; exit 2; }
[ -n "$ACTIVE" ] && { echo "after warning: $ACTIVE"; exit 1; }
while read -r p; do [ -z "$p" ] && continue; echo "kick $p: $(rcon "kick $p 서버 점검 재시작입니다. 3분쯤 뒤에 다시 접속해 주세요.")"; done <<< "$LIST"
sleep 3
LEFT=$(players) || exit 2
[ -z "$LEFT" ] && exit 0
echo "still online: $(echo "$LEFT" | paste -sd, -)"
exit 1
