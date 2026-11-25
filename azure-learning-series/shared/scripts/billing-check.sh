#!/usr/bin/env bash
# "What is still costing me money?" Lists everything in a resource group (or the whole
# subscription) with the items that bill even when the VM is stopped.
#   shared/scripts/billing-check.sh [resource-group]
set -euo pipefail
export MSYS_NO_PATHCONV=1

RG="${1:-}"
scope=()
[[ -n "$RG" ]] && scope=(-g "$RG")

echo "== Resources ${RG:+in $RG}"
az resource list "${scope[@]}" --query '[].{name:name, type:type, location:location}' -o table

echo
echo "== VMs and power state (only 'VM deallocated' stops compute billing)"
az vm list -d "${scope[@]}" --query '[].{vm:name, power:powerState, size:hardwareProfile.vmSize}' -o table

echo
echo "== Managed disks (billed while they exist, VM running or not)"
az disk list "${scope[@]}" --query '[].{disk:name, sizeGb:diskSizeGb, sku:sku.name, state:diskState}' -o table

echo
echo "== Public IPs (Standard static IPs bill while they exist)"
az network public-ip list "${scope[@]}" --query '[].{ip:name, address:ipAddress, attachedTo:ipConfiguration.id}' -o table

echo
echo "== Snapshots"
az snapshot list "${scope[@]}" --query '[].{snapshot:name, sizeGb:diskSizeGb, created:timeCreated}' -o table

echo
echo "Unattached disks / IPs with no 'attachedTo' are the classic forgotten costs."
echo "Actual spend: portal -> Cost Management -> Cost analysis (updates every few hours)."
