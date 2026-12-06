#!/usr/bin/env bash
# Prepares a fresh Ubuntu VPS (22.04 or 24.04) for the cosmos server. Run once as root.
# After this, upload the server folder to /srv/cosmos (owned by user mc) and run: systemctl start cosmos
set -euo pipefail

HEAP="${HEAP:-14G}"          # Contabo VPS 8 has 24 GB RAM
SWAP_GB="${SWAP_GB:-8}"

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

cat > /etc/systemd/system/cosmos.service <<EOF
[Unit]
Description=cosmos Minecraft server
After=network-online.target
Wants=network-online.target

[Service]
User=mc
WorkingDirectory=/srv/cosmos
ExecStart=/usr/bin/java -Xms4G -Xmx${HEAP} -XX:+UseZGC -XX:+ZGenerational -Xlog:gc*:file=logs/gc.log:time,uptime,level,tags:filecount=5,filesize=20M -Dneoforge.readTimeout=180 @libraries/net/neoforged/neoforge/21.1.268/unix_args.txt nogui
Restart=always
RestartSec=30
SuccessExitStatus=0 143
TimeoutStopSec=180
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable cosmos
echo "done. upload the server to /srv/cosmos, then: chown -R mc:mc /srv/cosmos && systemctl start cosmos"
