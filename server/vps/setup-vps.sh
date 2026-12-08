#!/usr/bin/env bash
# Prepares a fresh Ubuntu VPS (22.04 or 24.04) for the cosmos server. Run as root from a folder that also holds
# the ops scripts listed below (watchdog.sh, rcon.py and the rest) (they go to /srv/cosmos-ops). Safe to run again.
# After this, upload the server folder to /srv/cosmos (owned by user mc) and run:
#   systemctl enable --now cosmos      (the watchdog leaves a disabled service alone)
set -euo pipefail

HEAP="${HEAP:-16G}"          # Contabo VPS 8 has 24 GB RAM and runs only Minecraft (owner, 2026-12-07); leaves about 5 GB for the OS and backups
SWAP_GB="${SWAP_GB:-8}"

timedatectl set-timezone Asia/Seoul   # logs and backup names in the same time as the players
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y openjdk-21-jre-headless ufw rsync unzip python3 tmux

id mc >/dev/null 2>&1 || useradd -m -s /bin/bash mc
mkdir -p /srv/cosmos
chown mc:mc /srv/cosmos

if ! swapon --show | grep -q '^/swapfile'; then
  fallocate -l "${SWAP_GB}G" /swapfile
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

# 22 ssh, 25565 game (tcp) and Sable (udp), 24454 voice chat. RCON 25598 stays closed (local only).
ufw allow 22/tcp
ufw allow 25565/tcp
ufw allow 25565/udp
ufw allow 24454/udp
ufw --force enable
# key-only SSH (owner, 2026-12-07); 10- sorts before cloud-init's 50- file, so these values win
printf '%s\n' 'PasswordAuthentication no' 'KbdInteractiveAuthentication no' 'PermitRootLogin prohibit-password' > /etc/ssh/sshd_config.d/10-cosmos-keyonly.conf
sshd -t && systemctl reload ssh
# unattended-upgrades runs needrestart, which restarted the game server by itself after a libc update (2026-12-09).
# Restarts must be done by hand with nobody online, so needrestart may not restart these units.
mkdir -p /etc/needrestart/conf.d
printf '%s\n' '$nrconf{override_rc}{qr(^cosmos\.service$)} = 0;' '$nrconf{override_rc}{qr(^lag-sampler-week\.service$)} = 0;' > /etc/needrestart/conf.d/50-cosmos-no-auto-restart.conf

cat > /etc/systemd/system/cosmos.service <<EOF
[Unit]
Description=cosmos Minecraft server
After=network-online.target
Wants=network-online.target

[Service]
User=mc
WorkingDirectory=/srv/cosmos
# backups leave logs/ out, and the JVM refuses to start when the gc.log folder is missing
ExecStartPre=/usr/bin/mkdir -p /srv/cosmos/logs
ExecStart=/usr/bin/java -Xms4G -Xmx${HEAP} -XX:+UseZGC -XX:+ZGenerational -Xlog:gc*:file=logs/gc.log:time,uptime,level,tags:filecount=5,filesize=20M -Dneoforge.readTimeout=180 @libraries/net/neoforged/neoforge/21.1.268/unix_args.txt nogui
Restart=always
RestartSec=30
SuccessExitStatus=0 143
TimeoutStopSec=180
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
EOF

SRC=$(dirname "$(readlink -f "$0")")
mkdir -p /srv/cosmos-ops /srv/backup-stage
for f in watchdog.sh kick-afk.sh snapshot.sh rcon.py rcon.sh count-outside.sh push-nas.sh set-nas-password.sh migrate-in.sh; do
  install -m 0755 "$SRC/$f" /srv/cosmos-ops/$f
  sed -i 's/\r$//' /srv/cosmos-ops/$f
done

cat > /etc/systemd/system/cosmos-watchdog.service <<EOF
[Unit]
Description=cosmos watchdog (restart a hung server, Chunky only while nobody is online)

[Service]
Type=oneshot
ExecStart=/srv/cosmos-ops/watchdog.sh
EOF

cat > /etc/systemd/system/cosmos-watchdog.timer <<EOF
[Unit]
Description=run the cosmos watchdog every 10 minutes

[Timer]
OnBootSec=2min
OnUnitActiveSec=10min

[Install]
WantedBy=timers.target
EOF

# daily backup made by the VPS itself (06:00), so it does not depend on minipc being on; push-nas.sh sends it to the NAS at 07:10.
# Skipped while the server is disabled (standby before the move), so a stale test world is never backed up.
cat > /etc/systemd/system/cosmos-snapshot.service <<EOF
[Unit]
Description=Daily backup archive of the cosmos server (/srv/backup-stage)

[Service]
Type=oneshot
ExecCondition=/usr/bin/systemctl is-enabled --quiet cosmos
ExecStart=/srv/cosmos-ops/snapshot.sh
Nice=10
IOSchedulingClass=idle
EOF

cat > /etc/systemd/system/cosmos-snapshot.timer <<EOF
[Unit]
Description=Daily cosmos backup archive

[Timer]
OnCalendar=*-*-* 06:00:00
Persistent=true

[Install]
WantedBy=timers.target
EOF

cat > /etc/systemd/system/cosmos-nas-push.service <<EOF
[Unit]
Description=Copy the newest Minecraft snapshot to the home NAS
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
ExecStart=/srv/cosmos-ops/push-nas.sh
Nice=10
IOSchedulingClass=idle
EOF

cat > /etc/systemd/system/cosmos-nas-push.timer <<EOF
[Unit]
Description=Copy the newest Minecraft snapshot to the home NAS daily

[Timer]
OnCalendar=*-*-* 07:10:00
RandomizedDelaySec=300
Persistent=true

[Install]
WantedBy=timers.target
EOF

systemctl daemon-reload
systemctl enable --now cosmos-watchdog.timer
systemctl enable --now cosmos-snapshot.timer
# needs the NAS login once: /srv/cosmos-ops/set-nas-password.sh admin <webdav folder url>  (owner runs it)
systemctl enable --now cosmos-nas-push.timer
echo "done. upload the server to /srv/cosmos, then: chown -R mc:mc /srv/cosmos && systemctl enable --now cosmos"
