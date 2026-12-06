#!/usr/bin/env bash
# Moving day, step 3 (VPS, root): replace /srv/cosmos with the archive made by mainpc-pack.ps1 and start the server.
#   bash migrate-in.sh /srv/migrate/cosmos-migrate-YYYYmmdd-HHMMSS.tar            the real move (server stays on, enabled)
#   bash migrate-in.sh --rehearsal /srv/migrate/<any server tar>                   same steps, then stops and disables it again
# The old /srv/cosmos is kept as /srv/cosmos-before-<time> (delete it by hand a week later).
# Prints MIGRATE_IN={...}. Exit codes: 0 ok, 1 bad input, 2 server did not come up (left as is for a look).
set -euo pipefail
REHEARSAL=0; [ "${1:-}" = "--rehearsal" ] && { REHEARSAL=1; shift; }
TAR=${1:?usage: migrate-in.sh [--rehearsal] <archive.tar>}
DIR=/srv/cosmos
OPS=/srv/cosmos-ops
fail() { echo "ERROR: $*" >&2; exit "${2:-1}"; }
[ -f "$TAR" ] || fail "no such file: $TAR"
if [ -f "$TAR.sha256" ]; then
  want=$(cut -d' ' -f1 "$TAR.sha256" | tr 'A-F' 'a-f')
  have=$(sha256sum "$TAR" | cut -d' ' -f1)
  [ "$want" = "$have" ] || fail "sha256 mismatch (copy broken?)"
  echo "sha256 ok"
else
  [ "$REHEARSAL" = 1 ] || fail "missing $TAR.sha256"
fi
LIST=$(mktemp); tar -tf "$TAR" > "$LIST"
grep -qx './server.properties' "$LIST" || fail "archive has no ./server.properties"
grep -qx './world/level.dat' "$LIST" || fail "archive has no ./world/level.dat"
rm -f "$LIST"

# disable first: the 10-minute watchdog starts an enabled service that is not running
systemctl disable cosmos 2>/dev/null || true
systemctl stop cosmos || true
NEW=/srv/cosmos-new
rm -rf "$NEW"; mkdir -p "$NEW"
tar -xf "$TAR" -C "$NEW"
rm -rf "$NEW/jdk" "$NEW/NO_AUTOSTART" "$NEW/session.lock" "$NEW/world/session.lock" "$NEW/.save-off-marker" "$NEW/.watchdog-fails"
OLD=/srv/cosmos-before-$(date +%Y%m%d-%H%M%S)
[ -d "$DIR" ] && mv "$DIR" "$OLD"
mv "$NEW" "$DIR"
chown -R mc:mc "$DIR"
chmod -R u+rwX,go-w "$DIR"   # Windows tar stores every entry as 0777
echo "unpacked; previous folder kept as $OLD"

started=$(date +%s)
systemctl enable --now cosmos
# wait up to 10 minutes for "Done (" in a latest.log written after the start
ok=0
for _ in $(seq 1 120); do
  sleep 5
  log=$DIR/logs/latest.log
  if [ -f "$log" ] && [ "$(stat -c %Y "$log")" -ge "$started" ] && grep -q 'Done (' "$log"; then ok=1; break; fi
  systemctl is-active --quiet cosmos || { sleep 25; systemctl is-active --quiet cosmos || break; }
done
quests=$(grep -o 'Loaded [0-9]* chapter groups, [0-9]* chapters, [0-9]* quests' "$DIR/logs/latest.log" 2>/dev/null | tail -1 || true)
errors=$(grep -c -E '/(ERROR|FATAL)\]' "$DIR/logs/latest.log" 2>/dev/null || true)
prop() { grep -m1 "^$1=" "$DIR/server.properties" | cut -d= -f2- || true; }
export RCON_PASSWORD; RCON_PASSWORD=$(prop rcon.password)
export RCON_PORT; RCON_PORT=$(prop rcon.port); RCON_PORT=${RCON_PORT:-25598}
players=$( [ "$ok" = 1 ] && timeout 60 python3 -I "$OPS/rcon.py" list 2>/dev/null | sed -e 's/^[^>]*-> //' || true)
listening=$(ss -ltn 'sport = :25565' | grep -c LISTEN || true)

if [ "$REHEARSAL" = 1 ]; then
  systemctl disable --now cosmos
  echo "rehearsal: server stopped and disabled again"
fi
printf 'MIGRATE_IN={"ok":%s,"seconds":%s,"quests":"%s","errorLines":%s,"listening":%s,"list":"%s","previous":"%s","rehearsal":%s}\n' \
  "$ok" "$(( $(date +%s) - started ))" "$quests" "${errors:-0}" "${listening:-0}" "$players" "$OLD" "$REHEARSAL"
[ "$ok" = 1 ] || exit 2
