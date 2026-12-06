#!/usr/bin/env bash
# Copies the newest /srv/backup-stage/cosmos-server-<time>.tar (made by snapshot.sh) and its .sha256 to the home NAS over
# WebDAV, as .partial first and renamed after the size check; keeps the newest 3, one per week for 4 weeks and one per month
# for 3 months on the NAS (about 7-10 archives). Run daily by cosmos-nas-push.timer.
# Result: /srv/backup-stage/nas-push-status.json. Login and URL: /root/.config/cosmos-nas (set-nas-password.sh).
set -u
STAGE=/srv/backup-stage
CURLRC=/root/.config/cosmos-nas/curlrc
CONF=/root/.config/cosmos-nas/url
KEEP=${KEEP:-3}       # newest daily archives
WEEKS=${WEEKS:-4}     # plus one per ISO week for this many weeks
MONTHS=${MONTHS:-3}   # plus one per month for this many months
STATUS=$STAGE/nas-push-status.json
fail() { printf '{"failedAt":"%s","success":false,"error":"%s"}\n' "$(date -Is)" "$(echo "$*" | tr -d '"\\')" > "$STATUS"; echo "ERROR: $*" >&2; exit 1; }
[ -r "$CURLRC" ] && [ -r "$CONF" ] || fail 'NAS password not set (run set-nas-password.sh)'
BASE=$(cat "$CONF")
exec 9>"$STAGE/.nas-push.lock"
flock -n 9 || fail 'another NAS push is running'
dav() { curl -sS -K "$CURLRC" --digest --connect-timeout 20 "$@"; }
NAME=$(ls -1t "$STAGE"/cosmos-server-*.tar 2>/dev/null | head -1 | xargs -r basename)
[ -n "$NAME" ] || fail 'no archive in stage'
LOCAL=$STAGE/$NAME
BYTES=$(stat -c %s "$LOCAL")
listing=$(dav -X PROPFIND -H 'Depth: 1' "$BASE/") || fail 'NAS listing failed'
if echo "$listing" | grep -q "$NAME</"; then
    remote=$(dav -sI "$BASE/$NAME" | tr -d '\r' | awk 'tolower($1)=="content-length:"{v=$2} END{print v}')  # last response only (digest auth answers 401 first)
    [ "$remote" = "$BYTES" ] && { printf '{"completedAt":"%s","success":true,"archive":"%s","bytes":%s,"skipped":true}\n' "$(date -Is)" "$NAME" "$BYTES" > "$STATUS"; exit 0; }
fi
code=$(dav -o /dev/null -w '%{http_code}' -T "$LOCAL" "$BASE/$NAME.partial") || fail "upload failed ($code)"
case $code in 200|201|204) ;; *) fail "upload returned HTTP $code" ;; esac
remote=$(dav -sI "$BASE/$NAME.partial" | tr -d '\r' | awk 'tolower($1)=="content-length:"{v=$2} END{print v}')  # last response only (digest auth answers 401 first)
[ "$remote" = "$BYTES" ] || fail "size mismatch after upload (local $BYTES, NAS ${remote:-none})"
code=$(dav -o /dev/null -w '%{http_code}' -X MOVE -H "Destination: $BASE/$NAME" -H 'Overwrite: T' "$BASE/$NAME.partial")
case $code in 200|201|204) ;; *) fail "rename returned HTTP $code" ;; esac
[ -e "$LOCAL.sha256" ] && dav -o /dev/null -T "$LOCAL.sha256" "$BASE/$NAME.sha256"
listing=$(dav -X PROPFIND -H 'Depth: 1' "$BASE/")
echo "$listing" | grep -oE 'cosmos-server-[0-9]{8}-[0-9]{6}\.tar(\.partial)?<' | tr -d '<' | sort -u > /tmp/nas-list
grep '\.partial$' /tmp/nas-list | grep -v "^$NAME.partial$" | while read -r p; do dav -o /dev/null -X DELETE "$BASE/$p"; done
# retention (owner, 2026-12-07): newest KEEP daily ones, plus the newest of each of the last WEEKS ISO weeks
# and of each of the last MONTHS months; everything else matching cosmos-server-YYYYMMDD-HHMMSS.tar goes
grep -E '\.tar$' /tmp/nas-list | python3 -c '
import sys, datetime
keep_n, weeks_n, months_n = (int(a) for a in sys.argv[1:4])
names = sorted((l.strip() for l in sys.stdin if l.strip()), reverse=True)
keep, weeks, months = set(names[:keep_n]), set(), set()
for n in names:
    d = datetime.datetime.strptime(n[14:22], "%Y%m%d").date()
    w, m = d.isocalendar()[:2], (d.year, d.month)
    if w not in weeks and len(weeks) < weeks_n: weeks.add(w); keep.add(n)
    if m not in months and len(months) < months_n: months.add(m); keep.add(n)
print("\n".join(n for n in names if n not in keep))
' "$KEEP" "$WEEKS" "$MONTHS" | while read -r old; do
    [ -n "$old" ] || continue
    dav -o /dev/null -X DELETE "$BASE/$old"; dav -o /dev/null -X DELETE "$BASE/$old.sha256"
done
printf '{"completedAt":"%s","success":true,"archive":"%s","bytes":%s}\n' "$(date -Is)" "$NAME" "$BYTES" > "$STATUS"
echo "pushed $NAME ($BYTES bytes)"
