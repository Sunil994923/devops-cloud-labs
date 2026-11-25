#!/usr/bin/env bash
# Delete a resource group and everything in it, after typed confirmation. Irreversible.
#   shared/scripts/cleanup-rg.sh <resource-group> [--yes]
set -euo pipefail
export MSYS_NO_PATHCONV=1

RG="${1:?usage: $0 <resource-group> [--yes]}"

if [[ "$(az group exists -n "$RG")" != "true" ]]; then
  echo "Resource group $RG does not exist - nothing to delete."
  exit 0
fi

echo "About to DELETE resource group '$RG' and ALL resources in it:"
az resource list -g "$RG" --query '[].{name:name, type:type}' -o table
if [[ "${2:-}" != "--yes" ]]; then
  read -r -p "Type the resource group name to confirm: " answer
  [[ "$answer" == "$RG" ]] || { echo "Name did not match - aborted."; exit 1; }
fi

echo "Deleting $RG (several minutes)..."
az group delete -n "$RG" --yes
echo "az group exists -n $RG -> $(az group exists -n "$RG")   (expect: false)"
echo "Note: Azure may have created 'NetworkWatcherRG' automatically. It holds a free"
echo "Network Watcher instance; delete it too if you want a completely empty subscription."
