#!/usr/bin/env bash
# SSH hardening for a key-only admin VM. Run ON THE VM:   ./host/harden-ssh.sh
# KEEP YOUR CURRENT SSH SESSION OPEN and test a new login in a second terminal before closing it.
set -euo pipefail

CONF=/etc/ssh/sshd_config.d/10-azlab-hardening.conf
# sshd uses the FIRST value it reads for each option, and reads sshd_config.d/*.conf in
# name order. "10-" sorts before the "50-cloud-init.conf" Azure writes, so these settings win.
sudo tee "$CONF" >/dev/null <<EOF
# Managed by azure-learning-series host/harden-ssh.sh
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
PubkeyAuthentication yes
MaxAuthTries 3
LoginGraceTime 30
X11Forwarding no
AllowUsers $USER
EOF

sudo sshd -t   # syntax check: a broken config must never be loaded
sudo systemctl reload ssh
echo "Applied $CONF. Effective settings:"
sudo sshd -T | grep -E '^(passwordauthentication|permitrootlogin|maxauthtries|allowusers|x11forwarding) '
