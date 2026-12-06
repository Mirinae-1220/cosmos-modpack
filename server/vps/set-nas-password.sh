#!/usr/bin/env bash
# Stores the NAS WebDAV login for push-nas.sh in /root/.config/cosmos-nas (0600). Run by the owner; asks for the password.
set -eu
DIR=/root/.config/cosmos-nas
# the NAS WebDAV folder URL is kept only on the VPS (/root/.config/cosmos-nas/url), never in this public repo;
# pass it as the second argument the first time: set-nas-password.sh admin <url>
URL=${2:-$(cat "$DIR/url" 2>/dev/null || true)}
[ -n "$URL" ] || { echo "usage: $0 <nas user> <webdav folder url> (url needed the first time)"; exit 1; }
NAS_USER=${1:-admin}
mkdir -p "$DIR"; chmod 700 "$DIR"
read -r -s -p "NAS $NAS_USER password: " PW; echo
echo "length: ${#PW}"
umask 077
ESC=$(printf '%s' "$PW" | sed 's/[\\"]/\\&/g')
printf 'user = "%s:%s"\n' "$NAS_USER" "$ESC" > "$DIR/curlrc"
echo "$URL" > "$DIR/url"
rm -f "$DIR/netrc"
unset PW ESC
code=$(curl -sS -K "$DIR/curlrc" --digest --connect-timeout 20 -o /dev/null -w '%{http_code}' -X PROPFIND -H 'Depth: 0' "$URL/" || true)
echo "NAS check: HTTP $code (207 = OK, 401 = wrong password)"
