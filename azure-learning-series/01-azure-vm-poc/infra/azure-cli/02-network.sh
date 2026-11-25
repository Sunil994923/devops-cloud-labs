#!/usr/bin/env bash
# Step 2: virtual network, subnets and a static public IP with a DNS label.
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
require RG LOCATION VNET VNET_CIDR SNET_APP SNET_APP_CIDR SNET_DATA SNET_DATA_CIDR PIP

show_context
log "VNet $VNET ($VNET_CIDR) with subnet $SNET_APP ($SNET_APP_CIDR)"
az network vnet create -g "$RG" -n "$VNET" -l "$LOCATION" \
  --address-prefixes "$VNET_CIDR" \
  --subnet-name "$SNET_APP" --subnet-prefixes "$SNET_APP_CIDR" \
  --tags "${TAG_ARGS[@]}" -o none

log "Reserved subnet $SNET_DATA ($SNET_DATA_CIDR) - empty in POC-1, used by later private-service POCs"
az network vnet subnet create -g "$RG" --vnet-name "$VNET" -n "$SNET_DATA" \
  --address-prefixes "$SNET_DATA_CIDR" -o none

# Standard SKU public IPs are always static: the address survives VM stop/deallocate.
dns_args=()
if [[ -n "${DNS_LABEL:-}" ]]; then
  dns_args=(--dns-name "$DNS_LABEL")
else
  warn "DNS_LABEL empty: no <label>.$LOCATION.cloudapp.azure.com name (needed only for HTTPS, docs/07)"
fi
log "Public IP $PIP (Standard, static)"
az network public-ip create -g "$RG" -n "$PIP" -l "$LOCATION" \
  --sku Standard --allocation-method Static --version IPv4 \
  "${dns_args[@]}" --tags "${TAG_ARGS[@]}" -o none

az network public-ip show -g "$RG" -n "$PIP" \
  --query '{ip:ipAddress, fqdn:dnsSettings.fqdn, sku:sku.name, allocation:publicIPAllocationMethod}' -o table
az network vnet subnet list -g "$RG" --vnet-name "$VNET" --query '[].{subnet:name, prefix:addressPrefix}' -o table
