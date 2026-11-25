#!/usr/bin/env bash
# Backup at the infrastructure level: incremental snapshot of the OS disk.
#   ./08-snapshot.sh create | list | delete <snapshot-name>
# A snapshot captures the whole disk (OS + Docker volumes). For a consistent database copy,
# run ops/backup.sh first or deallocate the VM before snapshotting. Snapshots are billed per GB used.
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
require RG VM

case "${1:-list}" in
  create)
    disk_id="$(az vm show -g "$RG" -n "$VM" --query storageProfile.osDisk.managedDisk.id -o tsv)"
    name="snap-${VM}-$(date -u +%Y%m%d-%H%M)"
    log "Creating incremental snapshot $name"
    az snapshot create -g "$RG" -n "$name" --source "$disk_id" --incremental true \
      --sku Standard_LRS --tags "${TAG_ARGS[@]}" -o none
    log "Created $name"
    ;;
  list)
    az snapshot list -g "$RG" --query '[].{name:name, created:timeCreated, sizeGb:diskSizeGb, incremental:incremental}' -o table
    ;;
  delete)
    [[ -n "${2:-}" ]] || die "usage: $0 delete <snapshot-name>"
    az snapshot delete -g "$RG" -n "$2"
    log "Deleted $2"
    ;;
  *) die "usage: $0 create|list|delete <name>" ;;
esac
