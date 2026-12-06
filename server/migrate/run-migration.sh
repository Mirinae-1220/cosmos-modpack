#!/usr/bin/env bash
# Moving day driver. Run in Git Bash on mainpc (any user). The admin part logs in to mainpc itself as admin over ssh
# (key ~/.ssh/mainpc_self, listed in C:\ProgramData\ssh\administrators_authorized_keys); if that fails it goes through minipc.
#   bash server/migrate/run-migration.sh            the real move
#   bash server/migrate/run-migration.sh --check    only checks that every connection and script is in place
# Steps: 1 mainpc-pack.ps1 (clear players, stop for good, tar)  2 copy to the VPS  3 migrate-in.sh (unpack, start, check).
# The DNS change (Cloudflare mc record -> VPS) is done after this, then mcping.py checks mc.dalbitnest.com.
# Needs: mainpc ~/.ssh/config alias cosmos-vps (root, key cosmos_contabo); mainpc_self key (fallback: minipc ~/.ssh/config alias mainpc).
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
PACK_PS1='C:\Users\USER\Documents\github\cosmos-modpack\server\migrate\mainpc-pack.ps1'
GITSSH='& "C:\Program Files\Git\usr\bin\ssh.exe" -n -o BatchMode=yes -o ServerAliveInterval=30'
SSHOPT=(-o BatchMode=yes -o ServerAliveInterval=30 -o LogLevel=ERROR)
stamp() { date '+%H:%M:%S'; }
SELF=(-i "$HOME/.ssh/mainpc_self" -o IdentitiesOnly=yes -o ConnectTimeout=10)
ADMIN_VIA=self
as_admin() {
  if [ "$ADMIN_VIA" = self ]; then ssh -n "${SSHOPT[@]}" "${SELF[@]}" localhost "$1"
  else ssh -n "${SSHOPT[@]}" minipc "$GITSSH mainpc \"$1\""; fi
}
IS_ADMIN='([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)'
admin_ok() { as_admin "$IS_ADMIN" 2>/dev/null | tr -d '\r' | grep -qx True; }

echo "$(stamp) checks"
ssh -n "${SSHOPT[@]}" cosmos-vps 'test -x /srv/cosmos-ops/migrate-in.sh && df -BG --output=avail /srv | tail -1 && systemctl is-enabled cosmos || true'
if ! admin_ok; then
  echo "mainpc self admin login failed; trying through minipc"
  ADMIN_VIA=minipc
  admin_ok || { echo "minipc -> mainpc admin login failed too"; exit 1; }
fi
echo "admin login on mainpc ok (via $ADMIN_VIA)"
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
