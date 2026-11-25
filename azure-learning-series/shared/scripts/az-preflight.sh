#!/usr/bin/env bash
# Checks before creating anything: logged in, subscription enabled, providers registered,
# VM size offered in the region, vCPU quota left. Reused by every POC.
#   shared/scripts/az-preflight.sh <location> [vm-size]
set -euo pipefail
export MSYS_NO_PATHCONV=1

LOCATION="${1:?usage: $0 <location> [vm-size]}"
SIZE="${2:-}"

ok()   { printf '  \033[32mOK\033[0m   %s\n' "$*"; }
bad()  { printf '  \033[31mFAIL\033[0m %s\n' "$*"; failed=1; }
note() { printf '  \033[33mNOTE\033[0m %s\n' "$*"; }
failed=0

echo "Preflight for $LOCATION ${SIZE:+/ $SIZE}"
if ! command -v az >/dev/null 2>&1; then bad "Azure CLI missing"; exit 1; fi
ok "Azure CLI $(az version --query '"azure-cli"' -o tsv)"

if ! az account show >/dev/null 2>&1; then bad "not logged in - run: az login"; exit 1; fi
sub_name="$(az account show --query name -o tsv)"
sub_state="$(az account show --query state -o tsv)"
if [[ "$sub_state" == "Enabled" ]]; then ok "subscription '$sub_name' is Enabled"; else bad "subscription state: $sub_state"; fi

for ns in Microsoft.Compute Microsoft.Network Microsoft.Storage; do
  state="$(az provider show -n "$ns" --query registrationState -o tsv 2>/dev/null || echo Unknown)"
  if [[ "$state" == "Registered" ]]; then
    ok "provider $ns registered"
  else
    note "provider $ns is $state - registering (takes a minute)"
    az provider register -n "$ns" -o none
  fi
done

if [[ -n "$SIZE" ]]; then
  restrictions="$(az vm list-skus -l "$LOCATION" --size "$SIZE" --resource-type virtualMachines \
    --query "[?name=='$SIZE'].restrictions[].reasonCode" -o tsv 2>/dev/null || true)"
  found="$(az vm list-skus -l "$LOCATION" --size "$SIZE" --resource-type virtualMachines \
    --query "length([?name=='$SIZE'])" -o tsv 2>/dev/null || echo 0)"
  if [[ "$found" == "0" ]]; then
    bad "$SIZE is not offered in $LOCATION - pick another size or region"
  elif [[ -n "$restrictions" ]]; then
    bad "$SIZE restricted in $LOCATION for this subscription: $restrictions"
  else
    ok "$SIZE available in $LOCATION"
  fi
fi

az vm list-usage -l "$LOCATION" \
  --query "[?name.value=='cores' || name.value=='standardBSFamily'].{quota:localName, used:currentValue, limit:limit}" -o table \
  | sed 's/^/       /'

if [[ $failed -ne 0 ]]; then echo "Preflight failed."; exit 1; fi
echo "Preflight passed."
