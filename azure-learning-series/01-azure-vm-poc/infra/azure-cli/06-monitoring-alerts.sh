#!/usr/bin/env bash
# Step 6 (optional): email alert when average CPU > 80% for 15 minutes.
# Uses platform (host) metrics only - no agent, no Log Analytics workspace.
# Cost: a metric alert rule is billed per month (small - check the Azure Monitor pricing page).
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
require RG VM ALERT_EMAIL WORKLOAD ENV_NAME

show_context
ag="ag-${WORKLOAD}-${ENV_NAME}"
log "Action group $ag -> $ALERT_EMAIL"
az monitor action-group create -g "$RG" -n "$ag" --short-name "${WORKLOAD:0:12}" \
  --action email admin "$ALERT_EMAIL" --tags "${TAG_ARGS[@]}" -o none

vm_id="$(az vm show -g "$RG" -n "$VM" --query id -o tsv)"
log "Metric alert: CPU > 80% (avg over 15 min, checked every 5 min)"
az monitor metrics alert create -g "$RG" -n "alert-${VM}-cpu-high" \
  --scopes "$vm_id" --condition "avg Percentage CPU > 80" \
  --window-size 15m --evaluation-frequency 5m --severity 2 \
  --action "$ag" --description "VM CPU above 80% for 15 minutes" \
  --tags "${TAG_ARGS[@]}" -o none

az monitor metrics alert list -g "$RG" --query '[].{alert:name, enabled:enabled, severity:severity}' -o table
log "Test it: on the VM run 'yes > /dev/null &' twice, wait ~20 min, then 'pkill yes'."
