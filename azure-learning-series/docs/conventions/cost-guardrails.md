# Cost guardrails

**Azure is not free.** A free trial gives you credit for a limited time. After that, or on pay-as-you-go, every running resource costs money. These guardrails apply to every POC.

> Prices change and differ by region. This page deliberately avoids exact prices: check the [Azure pricing calculator](https://azure.microsoft.com/pricing/calculator/) for your region, and **Cost Management** in the portal for what you are actually spending.

## Free trial: what to know

Offers change over time; confirm on the [Azure free account page](https://azure.microsoft.com/free/) when you sign up.

- New accounts typically get **credit for the first 30 days** plus a list of services that are free for 12 months within monthly limits. Some small VM sizes and some managed-disk hours are usually on that list.
- On a free trial subscription, a **spending limit** normally stops resources when the credit is used up, instead of charging your card. Upgrading to pay-as-you-go removes that safety net.
- Free 12-month VM sizes are small (about 1 GiB RAM). They can run this POC's lightweight sample app with swap (see [03](../../01-azure-vm-poc/docs/03-vm-provisioning-and-sizing.md)), but `Standard_B2s` is the comfortable default.

## The guardrails

| # | Guardrail | How | Where |
|---|-----------|-----|-------|
| 1 | **Budget with email alerts** before creating anything | Portal → Cost Management → Budgets → Add: amount = what you can afford per month, alerts at 50% / 80% / 100% | Once per subscription |
| 2 | **One resource group per POC** | `rg-<workload>-<env>-<region>` | [naming-and-tagging.md](naming-and-tagging.md) |
| 3 | **Smallest size that works** | B-series burstable sizes for labs | `VM_SIZE` in `vars.env` |
| 4 | **Auto-shutdown every evening** | `05-auto-shutdown.sh` (or VM → Operations → Auto-shutdown) | Every VM |
| 5 | **Deallocate when you stop working** | `07-lifecycle.sh stop`. Shutting down from inside the OS does **not** stop compute billing | Every session |
| 6 | **Nothing expensive "just to see"** | Avoid in POC-1: Bastion Basic/Standard, Application Gateway, managed databases, Premium SSD v2 / Ultra disks, large data disks, NAT Gateway, VPN Gateway | Later POCs cover these deliberately, with teardown |
| 7 | **Check what still bills** | `shared/scripts/billing-check.sh <rg>` | Before you walk away |
| 8 | **Tear down** when not coming back soon | `99-teardown.sh` (rebuilding takes ~10 min with scripts) | End of a POC |

## What bills when the VM is stopped (deallocated)?

| Resource | Bills while VM is deallocated? | Note |
|----------|-------------------------------|------|
| VM compute (vCPU/RAM) | **No** | Only while running (or "Stopped" but **not** deallocated) |
| OS disk / data disks | **Yes** | Billed for provisioned size, running or not |
| Snapshots | **Yes** | Billed per GB stored |
| Standard public IP | **Yes** | Static IPs bill while they exist |
| VNet, subnets, NSG | No | Free |
| Network Watcher (auto-created) | No (basic) | Flow logs and other features cost extra |
| Outbound data (egress) | Only when used | First GBs per month are usually free |
| Metric alert rules | Yes, small monthly fee per rule | Delete with the RG |

So a deallocated POC-1 still costs a little per day (disk and IP). Only **deleting the resource group** brings it to zero.

## Daily habit (2 minutes)

```bash
# Cloud Shell / Git Bash, from 01-azure-vm-poc/infra/azure-cli
./07-lifecycle.sh stop                                   # done for today
../../../shared/scripts/billing-check.sh rg-azlab-dev-cin  # anything unexpected?
```

Portal: **Cost Management → Cost analysis**, scope = your subscription, group by **Resource group**. Costs appear with a delay of several hours.
