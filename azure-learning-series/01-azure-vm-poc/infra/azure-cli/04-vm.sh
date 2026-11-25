#!/usr/bin/env bash
# Step 4: the Linux VM (Ubuntu LTS, SSH key only, no NIC-level NSG - the subnet NSG applies).
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
require RG LOCATION VM VM_SIZE VM_IMAGE ADMIN_USER SSH_PUBLIC_KEY_PATH VNET SNET_APP PIP OS_DISK_GB OS_DISK_SKU

show_context
if [[ ! -f "$SSH_PUBLIC_KEY_PATH" ]]; then
  key="${SSH_PUBLIC_KEY_PATH%.pub}"
  die "SSH public key $SSH_PUBLIC_KEY_PATH not found. Create one: ssh-keygen -t ed25519 -f \"$key\" -C azlab"
fi

custom_data=()
if [[ "${USE_CLOUD_INIT:-true}" == "true" ]]; then
  custom_data=(--custom-data "$(native_path "$POC_DIR/infra/cloud-init/docker-host.yaml")")
  log "cloud-init: Docker will be installed on first boot (takes ~3-5 min after the VM is created)"
fi

log "Creating VM $VM ($VM_SIZE, $VM_IMAGE)"
az vm create -g "$RG" -n "$VM" -l "$LOCATION" \
  --image "$VM_IMAGE" --size "$VM_SIZE" \
  --admin-username "$ADMIN_USER" --authentication-type ssh --ssh-key-values "$(native_path "$SSH_PUBLIC_KEY_PATH")" \
  --vnet-name "$VNET" --subnet "$SNET_APP" --public-ip-address "$PIP" --nsg "" \
  --os-disk-name "osdisk-$VM" --os-disk-size-gb "$OS_DISK_GB" --storage-sku "$OS_DISK_SKU" \
  --os-disk-delete-option Delete --nic-delete-option Delete \
  "${custom_data[@]}" \
  --tags "${TAG_ARGS[@]}" \
  --query '{vm:id, publicIp:publicIpAddress, privateIp:privateIpAddress, power:powerState}' -o table

log "Boot diagnostics (serial console + boot screenshot, managed storage)"
az vm boot-diagnostics enable -g "$RG" -n "$VM" -o none

ip="$(az network public-ip show -g "$RG" -n "$PIP" --query ipAddress -o tsv)"
fqdn="$(az network public-ip show -g "$RG" -n "$PIP" --query dnsSettings.fqdn -o tsv)"
key="${SSH_PUBLIC_KEY_PATH%.pub}"
cat <<EOF

VM ready.
  Public IP : $ip
  DNS name  : ${fqdn:-<none - set DNS_LABEL and re-run 02-network.sh>}
  SSH       : ssh -i "$key" $ADMIN_USER@$ip
  Next      : ./05-auto-shutdown.sh   (do it now - it protects your credit)
EOF
