#!/usr/bin/env bash
# Moving day driver. Run in Git Bash on mainpc (any user; the admin part goes through minipc, which logs in to mainpc as admin).
#   bash server/migrate/run-migration.sh            the real move
#   bash server/migrate/run-migration.sh --check    only checks that every connection and script is in place
# Steps: 1 mainpc-pack.ps1 (clear players, stop for good, tar)  2 copy to the VPS  3 migrate-in.sh (unpack, start, check).
# The DNS change (Cloudflare mc record -> VPS) is done after this, then mcping.py checks mc.dalbitnest.com.
# Needs: mainpc ~/.ssh/config alias cosmos-vps (root, key cosmos_contabo); minipc ~/.ssh/config alias mainpc.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
PACK_PS1='C:\Users\USER\Documents\github\cosmos-modpack\server\migrate\mainpc-pack.ps1'
GITSSH='& "C:\Program Files\Git\usr\bin\ssh.exe" -n -o BatchMode=yes -o ServerAliveInterval=30'
SSHOPT=(-o BatchMode=yes -o ServerAliveInterval=30 -o LogLevel=ERROR)
stamp() { date '+%H:%M:%S'; }
as_admin() { ssh -n "${SSHOPT[@]}" minipc "$GITSSH mainpc \"$1\""; }

echo "$(stamp) checks"
ssh -n "${SSHOPT[@]}" cosmos-vps 'test -x /srv/cosmos-ops/migrate-in.sh && df -BG --output=avail /srv | tail -1 && systemctl is-enabled cosmos || true'
as_admin "([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)" | grep -qx True \
  || { echo "minipc -> mainpc admin login failed"; exit 1; }
echo "admin login on mainpc ok"
[ "${1:-}" = "--check" ] && exit 0

echo "$(stamp) 1/3 clear players, stop mainpc server, pack"
out=$(as_admin "powershell -NoProfile -ExecutionPolicy Bypass -File $PACK_PS1" | tee /dev/stderr) || true
line=$(printf '%s\n' "$out" | grep '^MIGRATE_PACK=' | tail -1 | tr -d '\r')
[ -n "$line" ] || { echo "packing did not finish; see the output above (mainpc server state is described there)"; exit 1; }
archive=$(printf '%s' "${line#MIGRATE_PACK=}" | python -c 'import json,sys; print(json.load(sys.stdin)["archive"])')
name=$(basename "${archive//\\//}")
local_tar="/c/cosmos-migrate/$name"
[ -f "$local_tar" ] || { echo "cannot read $local_tar from this shell"; exit 1; }

echo "$(stamp) 2/3 copy $name ($(du -h "$local_tar" | cut -f1)) to the VPS"
ssh -n "${SSHOPT[@]}" cosmos-vps 'mkdir -p /srv/migrate && rm -f /srv/migrate/cosmos-migrate-*'
scp "${SSHOPT[@]}" "$local_tar" "$local_tar.sha256" cosmos-vps:/srv/migrate/

echo "$(stamp) 3/3 unpack and start on the VPS"
ssh -n "${SSHOPT[@]}" cosmos-vps "bash /srv/cosmos-ops/migrate-in.sh /srv/migrate/$name"
echo "$(stamp) done. Next: Cloudflare mc record -> VPS (A, DNS only), then: python $HERE/mcping.py mc.dalbitnest.com"
