#!/usr/bin/env bash
# Step 3: network security group (firewall) on the app subnet.
# Default: SSH (22) and the app port (8080) from YOUR public IP only.
# ENABLE_HTTPS=true: also 80 from Internet (ACME challenge + redirect only) and 443 from HTTPS_SOURCE.
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
require RG LOCATION NSG VNET SNET_APP APP_PORT

show_context
src_ip="$(my_public_ip)"
log "Allowed source IP: $src_ip/32"

log "NSG $NSG"
az network nsg create -g "$RG" -n "$NSG" -l "$LOCATION" --tags "${TAG_ARGS[@]}" -o none

rule() { # rule <name> <priority> <port> <source>
  az network nsg rule create -g "$RG" --nsg-name "$NSG" -n "$1" --priority "$2" \
    --direction Inbound --access Allow --protocol Tcp \
    --source-address-prefixes "$4" --source-port-ranges '*' \
    --destination-address-prefixes '*' --destination-port-ranges "$3" -o none
  printf '    %-28s prio %-4s port %-5s from %s\n' "$1" "$2" "$3" "$4"
}

rule allow-ssh-from-admin 300 22 "$src_ip/32"
rule allow-app-from-admin 310 "$APP_PORT" "$src_ip/32"
if [[ "${ENABLE_HTTPS:-false}" == "true" ]]; then
  https_src="${HTTPS_SOURCE:-$src_ip/32}"
  rule allow-http-acme-internet 320 80 Internet
  rule allow-https 330 443 "$https_src"
fi

log "Attaching $NSG to subnet $SNET_APP (protects every NIC in the subnet)"
az network vnet subnet update -g "$RG" --vnet-name "$VNET" -n "$SNET_APP" --network-security-group "$NSG" -o none

az network nsg rule list -g "$RG" --nsg-name "$NSG" \
  --query 'sort_by([], &priority)[].{name:name, prio:priority, port:destinationPortRange, source:sourceAddressPrefix}' -o table
