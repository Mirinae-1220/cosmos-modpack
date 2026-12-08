#!/usr/bin/env bash
# Linux counterpart of snapshot.ps1. Run daily at 06:00 by cosmos-snapshot.timer (only while cosmos.service is enabled).
# Pauses Chunky, turns world saving off, flushes, packs /srv/cosmos into /srv/backup-stage/cosmos-server-<time>.tar,
# turns saving back on, keeps the newest KEEP archives, and prints one line:
#   BACKUP_RESULT={"name":...,"sha256":...,"bytes":...,"warning":...}
# A marker file lets watchdog.sh turn saving back on if this script is killed in between.
set -u
DIR=/srv/cosmos
STAGE=/srv/backup-stage
KEEP=${KEEP:-2}
OPS=$(dirname "$(readlink -f "$0")")
prop() { grep -m1 "^$1=" "$DIR/server.properties" | cut -d= -f2- || true; }
export RCON_PASSWORD; RCON_PASSWORD=$(prop rcon.password)
export RCON_PORT; RCON_PORT=$(prop rcon.port); RCON_PORT=${RCON_PORT:-25598}
PORT=$(prop server-port); PORT=${PORT:-25565}
rcon() { timeout 120 python3 -I "$OPS/rcon.py" "$@" 2>/dev/null | sed -e 's/^[^>]*-> //'; }
fail() { echo "ERROR: $*" >&2; exit 1; }

mkdir -p "$STAGE"
exec 9>"$DIR/.snapshot.lock"
flock -n 9 || fail 'another snapshot is running'
find "$STAGE" -maxdepth 1 -name '*.tar.partial' -mmin +120 -delete

NAME="cosmos-server-$(date +%Y%m%d-%H%M%S).tar"
PARTIAL="$STAGE/$NAME.partial"
MARKER=$DIR/.save-off-marker
WARNING=""
stale_chunky=0; [ -e "$MARKER" ] && grep -q 'chunky=1' "$MARKER" && stale_chunky=1
online=0; ss -ltn "sport = :$PORT" | grep -q LISTEN && online=1
chunky_paused=0; restore=0

finish() {
    if [ $restore -eq 1 ]; then
        r=$(rcon save-on)
        echo "$r" | grep -qE 'enabled|already' && rm -f "$MARKER" || echo "WARNING: save-on not confirmed: $r" >&2
    fi
    [ $chunky_paused -eq 1 ] && rcon 'chunky continue' > /dev/null
    return 0
}
trap 'finish; rm -f "$PARTIAL"' EXIT

if [ $online -eq 1 ]; then
    restore=1
    echo 'chunky=0' > "$MARKER"
    # Chunky keeps writing region files even with saving off, and tar fails on a file that changes while it reads
    r=$(rcon 'chunky pause')
    if echo "$r" | grep -q paused || [ $stale_chunky -eq 1 ]; then chunky_paused=1; echo 'chunky=1' > "$MARKER"; fi
    r=$(rcon save-off)
    if echo "$r" | grep -q already; then WARNING='automatic saving was already off (interrupted earlier backup); turned back on after this snapshot'
    elif ! echo "$r" | grep -q disabled; then fail "the server did not confirm save-off: $r"; fi
    r=$(rcon 'save-all flush')
    echo "$r" | grep -q 'Saved the game' || fail "the server did not confirm save-all flush: $r"
    sleep 3
fi

ok=0
# tar exit 1 with only "<directory>: file changed as we read it" means a directory listing changed (a mod created or
# renamed a small file next to the world data); every file was still archived whole, so that archive is kept.
dir_change_only() {
    [ -s /tmp/snapshot-tar.err ] || return 1
    while IFS= read -r line; do
        p=$(printf '%s' "$line" | sed -n 's/^tar: \(.*\): file changed as we read it$/\1/p')
        [ -n "$p" ] && [ -d "$DIR/$p" ] || return 1
    done < /tmp/snapshot-tar.err
}
for attempt in 1 2 3; do
    tar -cf "$PARTIAL" -C "$DIR" --exclude=./simplebackups --exclude=./backups-manual --exclude=./logs \
        --exclude=./crash-reports --exclude=./.snapshot.lock --exclude=./.save-off-marker --exclude=./.watchdog-fails \
        --exclude=./.watchdog-last-run --exclude=./session.lock --exclude=./world/session.lock . 2>/tmp/snapshot-tar.err
    rc=$?
    if [ $rc -eq 0 ]; then ok=1; break; fi
    if [ $rc -eq 1 ] && dir_change_only; then
        WARNING="$WARNING tar attempt $attempt kept (only a directory listing changed: $(head -c 200 /tmp/snapshot-tar.err | tr '\n' ' '))"
        ok=1; break
    fi
    WARNING="$WARNING tar attempt $attempt failed: $(head -c 300 /tmp/snapshot-tar.err | tr '\n' ' ')"
    sleep 10
done
[ $ok -eq 1 ] || fail "tar failed 3 times: $WARNING"
# turn saving back on before hashing so the world is not frozen longer than the copy itself
finish; restore=0; chunky_paused=0; trap - EXIT

SHA=$(sha256sum "$PARTIAL" | cut -d' ' -f1 | tr 'a-f' 'A-F')
BYTES=$(stat -c %s "$PARTIAL")
mv "$PARTIAL" "$STAGE/$NAME" 2>/dev/null || { [ -e "$STAGE/$NAME" ] || fail 'could not move the archive into place'; }
echo "$SHA  $NAME" > "$STAGE/$NAME.sha256"
ls -1t "$STAGE"/cosmos-server-*.tar | tail -n +$((KEEP + 1)) | while read -r old; do rm -f "$old" "$old.sha256"; done
printf 'BACKUP_RESULT={"name":"%s","sha256":"%s","bytes":%s,"nas":"unavailable","warning":"%s"}\n' "$NAME" "$SHA" "$BYTES" "$(echo "$WARNING" | tr -d '"\\')"
