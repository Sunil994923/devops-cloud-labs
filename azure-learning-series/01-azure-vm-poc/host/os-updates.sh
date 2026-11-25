#!/usr/bin/env bash
# Make sure security updates install automatically, and show whether a reboot is pending.
# Run ON THE VM:   ./host/os-updates.sh
set -euo pipefail

sudo apt-get update
sudo apt-get install -y unattended-upgrades
# Ubuntu cloud images normally enable this already; writing it makes it explicit.
sudo tee /etc/apt/apt.conf.d/20auto-upgrades >/dev/null <<'EOF'
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
EOF
sudo systemctl enable --now unattended-upgrades
echo "Unattended security upgrades: enabled"

if [[ -f /var/run/reboot-required ]]; then
  echo "A reboot is pending (kernel/libc update). Containers restart automatically: sudo reboot"
else
  echo "No reboot required."
fi
