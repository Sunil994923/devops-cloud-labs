# 03 · VM creation and sizing

## 1. What is it?

An Azure VM is a rented computer: **size** (vCPU/RAM), **image** (OS), **OS disk**, **NIC** (in a subnet, optionally with a public IP), and **admin credentials** (an SSH key). You manage everything inside it: OS updates, users, Docker.

## 2. Why a VM (and not App Service / Container Apps / AKS)?

A VM is the most transparent way to learn: you see every layer, and nothing is hidden. The skills transfer directly to every other compute service. For a small multi-container app, a single VM with Docker Compose is also often the cheapest and simplest production-like option. Its weaknesses (you patch it, a single VM is a single point of failure) are exactly what later POCs address.

## 3. How it works: choosing the options

### Size

| Size | vCPU / RAM | Use here | Notes |
|------|-----------|----------|-------|
| `Standard_B1s` | 1 / 1 GiB | Possible with `host/swap.sh` | Often in the free-12-months list; builds are slow, may hit memory limits |
| `Standard_B2ats_v2` / `B2pts_v2` | 2 / 1 GiB | Possible with swap | Often free-tier eligible; `pts` = ARM64 (all images used here are multi-arch) |
| **`Standard_B2s`** | **2 / 4 GiB** | **Default** | Comfortable for build + run; burstable |
| `Standard_B2ms` | 2 / 8 GiB | Heavy apps (e.g. large Node/Java builds) | ~2× B2s price |
| `Standard_D2s_v5` | 2 / 8 GiB | Sustained CPU | Not burstable; pricier |

**Burstable (B-series):** the VM earns CPU credits while idle and spends them above its baseline. A lab is idle most of the time, so this suits it well. If "CPU Credits Remaining" reaches 0, the VM is throttled to its baseline: Portal → VM → Metrics.

Free-tier eligibility and prices change: check the [free account page](https://azure.microsoft.com/free/) and the [pricing calculator](https://azure.microsoft.com/pricing/calculator/).

### Image, disk, security

| Option | Choice | Why |
|--------|--------|-----|
| Image | Ubuntu Server 24.04 LTS x64 Gen2 (`Canonical:ubuntu-24_04-lts:server:latest`) | Long-term support; Docker's apt repo supports it. 22.04 LTS also works |
| Security type | Trusted launch (default) | Secure boot + vTPM at no extra cost |
| OS disk size | 64 GiB | Default 30 GiB fills up with images + build cache |
| OS disk type | Standard SSD (`StandardSSD_LRS`) | Good price/performance for a lab; Premium SSD is faster and dearer |
| Data disks | **None** | Docker volumes live on the OS disk in POC-1 (POC-3 covers data disks) |
| Delete disk/NIC with VM | Yes | Avoids orphaned, still-billing disks |
| Authentication | SSH public key (Ed25519) | No passwords to brute-force |
| Azure Spot | No | Cheaper but can be evicted at any time |
| Availability | No redundancy | One VM = one fault domain (POC-2/7 add redundancy) |

### cloud-init (custom data)

`infra/cloud-init/docker-host.yaml` runs once on first boot: updates packages, installs Docker from Docker's apt repository, configures log rotation, and adds the admin user (UID 1000) to the `docker` group. With it, the VM is a ready Docker host about 3–5 minutes after creation, with no manual SSH steps. Without it (`USE_CLOUD_INIT=false`), run `host/install-docker.sh` yourself (doc 05).

## 4. Real world

Teams bake a **golden image** (Packer, Azure Image Builder) so VMs boot ready-made, use **VM Scale Sets** instead of single VMs, and never create VMs by hand: always IaC (POC-8).

## 5. Hands-on

### Create an SSH key (PC, PowerShell)

```powershell
ssh-keygen -t ed25519 -f "$HOME\.ssh\azlab_ed25519" -C "azlab"
# Enter a passphrase (recommended). Two files: azlab_ed25519 (PRIVATE, never share) and azlab_ed25519.pub
```

### Option A · CLI (repeatable)

```bash
# Cloud Shell / Git Bash, 01-azure-vm-poc/infra/azure-cli
# vars.env: SSH_PUBLIC_KEY_PATH="$HOME/.ssh/azlab_ed25519.pub"
#   (Cloud Shell: upload the .pub file first, or paste it into ~/.ssh/)
./04-vm.sh
./05-auto-shutdown.sh      # immediately: protects your credit
```

### Option B · Portal wizard (to learn every option)

**Virtual machines → + Create → Azure virtual machine.** Go through the tabs from left to right:

**Basics**

| Field | Value |
|-------|-------|
| Subscription / Resource group | yours / `rg-azlab-dev-cin` |
| Virtual machine name | `vm-azlab-dev-cin` |
| Region | Central India (same as the VNet) |
| Availability options | No infrastructure redundancy required |
| Security type | Trusted launch virtual machines |
| Image | Ubuntu Server 24.04 LTS - x64 Gen2 |
| Run with Azure Spot discount | unchecked |
| Size | Standard_B2s |
| Authentication type | SSH public key |
| Username | `azureuser` |
| SSH public key source | **Use existing public key** → paste the contents of `azlab_ed25519.pub` |
| Public inbound ports | **None** (the subnet NSG from doc 02 already allows 22 from your IP) |

*(If you choose "Generate new key pair" instead, Azure offers the private key `.pem` **once**: download it immediately, it cannot be downloaded again.)*

**Disks:** OS disk size **64 GiB**, OS disk type **Standard SSD**, **Delete with VM** ✔, Key management Platform-managed, Ultra disk ✘, **no data disks**.

**Networking:** Virtual network `vnet-azlab-dev-cin`, subnet `snet-app`, Public IP `pip-vm-azlab-dev-cin` (the one from doc 02; if you skipped doc 02, choose *Create new*, SKU Standard), NIC network security group **None** (the subnet NSG applies), **Delete public IP and NIC when VM is deleted**: one checkbox for both. Leave it **unchecked** to keep the static IP (and its DNS name) if you recreate the VM; teardown deletes everything with the RG anyway. Load balancing: None.

**Management:** Auto-shutdown **On** (evening time, your time zone, email notification), Backup Off, System-assigned managed identity Off (POC-4 uses it).

**Monitoring:** Boot diagnostics **Enable with managed storage account**, other options off.

**Advanced:** Custom data → paste the contents of `infra/cloud-init/docker-host.yaml` (optional, installs Docker on first boot). Extensions: none.

**Tags:** `workload=azlab`, `env=dev`, `owner=<you>`, `managed-by=portal`.

**Review + create** → wait for validation (green) → **Create** → **Go to resource** → copy the **Public IP address**.

## 6. Expected output

```text
VM ready.
  Public IP : 20.193.x.x
  DNS name  : azlab-sk-01.centralindia.cloudapp.azure.com
  SSH       : ssh -i "/c/Users/you/.ssh/azlab_ed25519" azureuser@20.193.x.x
  Next      : ./05-auto-shutdown.sh   (do it now - it protects your credit)
```

Portal → VM → Overview: **Status: Running**, Size Standard_B2s, Public IP as above.

## 7. Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| `SkuNotAvailable` / size greyed out | Not offered to your subscription in that region | Another size/region; `az-preflight.sh <region> <size>` |
| `OperationNotAllowed ... quota` | vCPU quota | Smaller size or quota request |
| `InvalidParameter ... ssh key` | Wrong file, or the **private** key was given | Use the `.pub` file content (one line starting `ssh-ed25519`) |
| Docker missing after creation | cloud-init still running, or custom data not passed | On the VM: `cloud-init status --wait`; log: `/var/log/cloud-init-output.log` |
| Build killed (`exit 137`), VM unresponsive | Out of memory on a 1 GiB size | `host/swap.sh`, or resize to B2s (VM → Size; restarts the VM) |
| Can't SSH, no idea why | NSG / OS problem | Portal → VM → **Boot diagnostics** / **Serial console**; **Connect → Troubleshoot** |

## 8. Checklist

- [ ] VM running, size and disk as intended, no data disk
- [ ] Auto-shutdown on
- [ ] Boot diagnostics on
- [ ] Private key safe on your PC (never in Git, never in chat)
