#!/usr/bin/env bash
# Linux counterpart of server-watchdog.ps1. Run by cosmos-watchdog.timer every 10 minutes.
# 1. Starts the server if it is not running. /srv/cosmos/NO_AUTOSTART pauses everything here (maintenance).
# 2. If a backup was killed between save-off and save-on (marker older than 20 minutes, no backup running),
#    turns saving back on and resumes Chunky if the backup had paused it.
# 3. If the server runs but RCON has not answered 3 checks in a row (about 30 minutes), restarts it.
# 4. Chunky pregeneration runs only while nobody is online: paused when players are on, continued when they have all left.
# Everything it does is logged to /srv/cosmos/watchdog.log; every run writes /srv/cosmos/.watchdog-last-run.
set -u
DIR=/srv/cosmos
OPS=$(dirname "$(readlink -f "$0")")
LOG=$DIR/watchdog.log
date '+%Y-%m-%d %H:%M:%S' > "$DIR/.watchdog-last-run"
[ -e "$DIR/NO_AUTOSTART" ] && exit 0
log() { echo "$(date '+%Y-%m-%d %H:%M:%S') $*" >> "$LOG"; }
trap 'log "watchdog error at line $LINENO"' ERR
[ -f "$LOG" ] || log 'watchdog log created'

prop() { grep -m1 "^$1=" "$DIR/server.properties" | cut -d= -f2- || true; }
export RCON_PASSWORD; RCON_PASSWORD=$(prop rcon.password)
export RCON_PORT; RCON_PORT=$(prop rcon.port); RCON_PORT=${RCON_PORT:-25598}
PORT=$(prop server-port); PORT=${PORT:-25565}
rcon() { timeout 60 python3 -I "$OPS/rcon.py" "$@" 2>/dev/null | sed -e 's/^[^>]*-> //'; }

if ! systemctl is-active --quiet cosmos; then
    rm -f "$DIR/.watchdog-fails"
    if ! systemctl is-enabled --quiet cosmos; then exit 0; fi   # deliberately disabled: leave it off
    log 'server was not running; starting it'
    systemctl start cosmos
    exit 0
fi
# the service is up but java may still be booting: nothing else to do until the port listens
ss -ltn "sport = :$PORT" | grep -q LISTEN || exit 0

backup_running() { [ -e "$DIR/.snapshot.lock" ] && ! flock -n "$DIR/.snapshot.lock" true; }

# 2) stale save-off left by an interrupted backup
MARKER=$DIR/.save-off-marker
if [ -e "$MARKER" ] && [ -n "$(find "$MARKER" -mmin +20)" ] && ! backup_running; then
    if grep -q 'chunky=1' "$MARKER"; then answer=$(rcon save-on 'chunky continue'); else answer=$(rcon save-on); fi
    if [ -n "$answer" ]; then rm -f "$MARKER"; log "recovered after an interrupted backup: $(echo "$answer" | tr '\n' ' ')"
    else log 'interrupted backup found but RCON did not answer; will retry'; fi
fi

# 3) hang detection
reply=$(rcon list)
if [ -z "$reply" ]; then
    fails=$(( $(cat "$DIR/.watchdog-fails" 2>/dev/null || echo 0) + 1 ))
    echo "$fails" > "$DIR/.watchdog-fails"
    log "port open but RCON did not answer (check $fails of 3)"
    if [ "$fails" -ge 3 ]; then
        rm -f "$DIR/.watchdog-fails"
        log 'server looked hung for about 30 minutes; restarting the service'
        systemctl restart cosmos
    fi
    exit 0
fi
rm -f "$DIR/.watchdog-fails"

# 4) pregeneration only while nobody is online (skipped while a backup runs or its marker exists)
PAUSED=$DIR/.chunky-paused-for-players
online=$(echo "$reply" | sed -n 's/.*There are \([0-9]*\) of.*/\1/p')
if [ -n "$online" ] && ! backup_running && [ ! -e "$MARKER" ]; then
    if [ "$online" -gt 0 ]; then
        answer=$(rcon 'chunky pause')
        if echo "$answer" | grep -q paused; then echo paused > "$PAUSED"; log "players online ($online); paused Chunky: $answer"; fi
    elif [ -e "$PAUSED" ]; then
        answer=$(rcon 'chunky continue')
        if [ -n "$answer" ]; then rm -f "$PAUSED"; log "nobody online; continued Chunky: $answer"; fi
    fi
fi
exit 0
