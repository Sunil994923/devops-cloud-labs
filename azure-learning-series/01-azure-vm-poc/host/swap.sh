#!/usr/bin/env bash
# Add a swap file so image builds on small VMs (1-4 GiB RAM) slow down instead of being OOM-killed.
#   ./host/swap.sh          (2 GiB)      SWAP_GB=4 ./host/swap.sh
set -euo pipefail

SWAP_GB="${SWAP_GB:-2}"
if swapon --show | grep -q '/swapfile'; then
  echo "Swap already active:"; swapon --show; exit 0
fi
sudo fallocate -l "${SWAP_GB}G" /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
grep -q '^/swapfile ' /etc/fstab || echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab >/dev/null
# Prefer RAM; use swap only under real memory pressure.
echo 'vm.swappiness=10' | sudo tee /etc/sysctl.d/99-azlab-swap.conf >/dev/null
sudo sysctl -p /etc/sysctl.d/99-azlab-swap.conf
free -m
