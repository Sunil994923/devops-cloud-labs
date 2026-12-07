# 13 · Cost optimisation and VM lifecycle

General rules for all POCs: [cost guardrails](../../docs/conventions/cost-guardrails.md). This document covers POC-1 specifically.

## 1. What is it?

A VM moves between states, and billing follows the state:

```mermaid
stateDiagram-v2
    [*] --> Running: create / start
    Running --> Stopped: shutdown inside the OS / az vm stop
    Stopped --> Running: start
    Running --> Deallocated: Stop in portal / az vm deallocate / auto-shutdown
    Stopped --> Deallocated: deallocate
    Deallocated --> Running: start (may land on new hardware)
    Deallocated --> [*]: delete (resource group)
    note right of Stopped: compute STILL BILLED
    note right of Deallocated: compute NOT billed, disk + IP billed
```

| State | Compute billed | Disk billed | App reachable |
|-------|----------------|-------------|---------------|
| Running | Yes | Yes | Yes |
| Stopped (not deallocated) | **Yes** | Yes | No |
| Deallocated | No | Yes | No |
| Deleted | No | No (if deleted with VM / RG) | No |

## 2. Why?

Compute is the largest cost of POC-1 and the easiest to cut: a lab used 2 hours a day doesn't need to run 24. Deallocated time costs only the disk and the static IP.

## 3. How it works: cost levers in POC-1

| Lever | Setting | Effect |
|-------|---------|--------|
| Size | `Standard_B2s` (or a free-tier size + swap) | Biggest single factor |
| Auto-shutdown | `05-auto-shutdown.sh`, daily at `SHUTDOWN_TIME_UTC` | Caps forgotten-VM cost at one day |
| Deallocate after each session | `./07-lifecycle.sh stop` | Pay compute only while you work |
| Standard SSD, 64 GiB, no data disks | `OS_DISK_SKU`, `OS_DISK_GB` | Disk is billed even when deallocated |
| Static IP: keep or not | Created separately by `02-network.sh` | Same IP after restart (no `.env`/NSG changes), small cost while it exists |
| Delete disk + NIC with VM | `--os-disk-delete-option Delete` | No orphaned disks |
| Monitoring: host metrics only | No Log Analytics workspace in POC-1 | No ingestion charges |
| Snapshots on demand, delete old ones | `08-snapshot.sh list/delete` | Snapshots bill per GB |
| Teardown | `99-teardown.sh` | The only way to reach zero |
| Images built on the VM | No container registry | Saves a registry; costs build time |

**Credits and B-series:** idle time banks CPU credits, so short busy demos run at full speed. A VM that builds images all day can run out of credits and slow down; watch "CPU Credits Remaining".

## 4. What survives a stop/start?

| Item | Survives deallocate + start? | After start |
|------|------------------------------|-------------|
| OS disk, project files in `~/azlab` | Yes | — |
| Docker images | Yes | No rebuild needed |
| Docker volumes (database, uploads, certificates) | Yes | — |
| `.env` | Yes | — |
| Running containers | Restarted automatically by Docker (`restart: unless-stopped`) | Check `./ops/status.sh` |
| Public IP | **Yes**: Standard SKU is static | URL, `PUBLIC_BASE_URL`, NSG unchanged |
| Private IP | Usually the same: it is dynamic by default but stays with the NIC while the NIC exists; set it to static to guarantee it | — |
| Temporary disk (`/mnt` on sizes that have one) | **No**: wiped | Never keep data there |
| **Your** public IP (home ISP) | May change any time | `update-my-ip.sh` if SSH/app times out |

## 5. Hands-on

```bash
# Cloud Shell / Git Bash, infra/azure-cli
./07-lifecycle.sh status     # VM running / VM deallocated + IP + DNS name
./07-lifecycle.sh stop       # end of session
./07-lifecycle.sh start      # next session (1-2 min), then:
```

```bash
# VM, after start
cd ~/azlab/01-azure-vm-poc && ./ops/status.sh     # all healthy? (Docker restarts the stack itself)
./ops/compose.sh up -d --wait                     # only if something is not running
```

Change the auto-shutdown time: portal → VM → **Operations → Auto-shutdown**, or edit `SHUTDOWN_TIME_UTC` and re-run `05-auto-shutdown.sh`.

Estimate before you build: [pricing calculator](https://azure.microsoft.com/pricing/calculator/) → Virtual Machines (your region, B2s, Linux, hours/month) + Managed Disks (Standard SSD E6 = 64 GiB) + IP Addresses (Standard, static). Compare 730 h (always on) with ~60 h (2 h × 30 days) to see what deallocating saves.

Watch real spend: portal → **Cost Management → Cost analysis** → scope: subscription → group by: **Resource group** or **Tag: workload**.

## 6. Expected output

```text
$ ./07-lifecycle.sh stop
==> Deallocating vm-azlab-dev-cin (compute billing stops; disk + static IP still bill)
==> vm-azlab-dev-cin: VM deallocated
$ ./07-lifecycle.sh start
==> Starting vm-azlab-dev-cin
==> vm-azlab-dev-cin: VM running. Containers restart by themselves (restart: unless-stopped); check with ./ops/status.sh
```

## 7. Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| Bill continues after "shutdown" | `sudo shutdown` = Stopped, **not** deallocated | Deallocate from the portal/CLI |
| `AllocationFailed` on start | No capacity for that size in the region at that moment | Retry later, or resize to another size |
| Auto-shutdown at the wrong hour | Time is UTC in the CLI | 22:00 IST = `1630` UTC |
| Containers not running after start | Docker started before network / a dependency failed | `./ops/compose.sh up -d --wait`; check `logs` |
| Free trial credit ending | 30-day limit or credit used | Tear down, or upgrade deliberately (removes the spending limit) |
