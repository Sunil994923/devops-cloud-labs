#!/usr/bin/env bash
# Step 1: resource group = the folder that holds (and later deletes) everything in this POC.
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
require RG LOCATION

show_context
"$REPO_DIR/shared/scripts/az-preflight.sh" "$LOCATION" "$VM_SIZE"

log "Creating resource group $RG"
az group create --name "$RG" --location "$LOCATION" --tags "${TAG_ARGS[@]}" \
  --query '{name:name, location:location, state:properties.provisioningState}' -o table
