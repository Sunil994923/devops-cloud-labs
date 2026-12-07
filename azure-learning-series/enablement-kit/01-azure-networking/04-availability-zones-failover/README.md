# Scenario 4: The "Zero-Downtime" Failover Testing

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Azure Networking](../README.md) › **Scenario 4**

🛠️ **Hands-on runbook (portal + CLI, step by step):** [Runbook-POC4-Zero-Downtime-Failover.pdf](Runbook-POC4-Zero-Downtime-Failover.pdf)

**Topic:** [Azure Networking](../README.md) · **Cloud:** Azure

## Real-world problem
An application cannot tolerate a single zone failure (e.g., a power outage in one data center). You need to prove the app survives in another zone.

## Use case
Availability Zone Architecture.

## Free-tier implementation (from the kit)
1. Create a VNet spanning two Availability Zones (Zone 1 and Zone 2).
2. Deploy one `B1s` VM in Zone 1 and another in Zone 2.
3. **Task:** Simulate a disaster by stopping the VM in Zone 1. Verify that the application (or data access) remains available via the Zone 2 VM.

## Verification checklist
- [ ] VMs placed in Zone 1 and Zone 2
- [ ] App reachable on both
- [ ] Zone 1 VM stopped — app still served from Zone 2

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
