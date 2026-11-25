#!/usr/bin/env bash
# Your home/office public IP changed (ISP, new Wi-Fi) and SSH or the app now times out?
# This updates every "admin" NSG rule to your current IP.
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
require RG NSG

ip="$(my_public_ip)"
log "Updating admin rules in $NSG to $ip/32"
rules=(allow-ssh-from-admin allow-app-from-admin)
if [[ "${ENABLE_HTTPS:-false}" == "true" && -z "${HTTPS_SOURCE:-}" ]]; then
  rules+=(allow-https)
fi
for rule in "${rules[@]}"; do
  if az network nsg rule show -g "$RG" --nsg-name "$NSG" -n "$rule" -o none 2>/dev/null; then
    az network nsg rule update -g "$RG" --nsg-name "$NSG" -n "$rule" --source-address-prefixes "$ip/32" -o none
    echo "    $rule -> $ip/32"
  fi
done
