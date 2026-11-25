#!/usr/bin/env bash
# Day-2: start / stop (deallocate) / status of the VM.
#   ./07-lifecycle.sh status | start | stop | ip
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
require RG VM PIP

power() { az vm get-instance-view -g "$RG" -n "$VM" --query "instanceView.statuses[?starts_with(code,'PowerState/')].displayStatus | [0]" -o tsv; }

case "${1:-status}" in
  status)
    log "$VM: $(power)"
    az network public-ip show -g "$RG" -n "$PIP" --query '{ip:ipAddress, fqdn:dnsSettings.fqdn}' -o table
    ;;
  start)
    log "Starting $VM"
    az vm start -g "$RG" -n "$VM" -o none
    log "$VM: $(power). Containers restart by themselves (restart: unless-stopped); check with ./ops/status.sh"
    ;;
  stop)
    # deallocate (not 'stop'): 'az vm stop' keeps the hardware reserved and you keep paying for compute
    log "Deallocating $VM (compute billing stops; disk + static IP still bill)"
    az vm deallocate -g "$RG" -n "$VM" -o none
    log "$VM: $(power)"
    ;;
  ip)
    az network public-ip show -g "$RG" -n "$PIP" --query ipAddress -o tsv
    ;;
  *) die "usage: $0 status|start|stop|ip" ;;
esac
