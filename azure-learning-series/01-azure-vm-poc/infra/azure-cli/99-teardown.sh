#!/usr/bin/env bash
# Delete EVERYTHING in this POC by deleting its resource group. Irreversible.
#   ./99-teardown.sh            (asks you to type the resource group name)
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
require RG

show_context
"$REPO_DIR/shared/scripts/billing-check.sh" "$RG" || true
"$REPO_DIR/shared/scripts/cleanup-rg.sh" "$RG"
