#!/usr/bin/env bash
# Step 5: daily auto-shutdown (deallocates the VM so compute billing stops).
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
require RG VM SHUTDOWN_TIME_UTC

show_context
email_args=()
if [[ -n "${SHUTDOWN_EMAIL:-}" ]]; then
  email_args=(--email "$SHUTDOWN_EMAIL")
fi
log "Auto-shutdown for $VM every day at $SHUTDOWN_TIME_UTC UTC"
az vm auto-shutdown -g "$RG" -n "$VM" --time "$SHUTDOWN_TIME_UTC" "${email_args[@]}" -o none
log "Done. Change the time in the portal: VM -> Operations -> Auto-shutdown"
