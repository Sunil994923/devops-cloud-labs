# Scenario 5: The "Slow Disk" Troubleshooting

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Azure Monitoring & Storage](../README.md) › **Scenario 5**

🛠️ **Hands-on runbook (step by step):** [Runbook-Monitoring-Storage-POC5-Slow-Disk-IOPS.pdf](Runbook-Monitoring-Storage-POC5-Slow-Disk-IOPS.pdf)

**Topic:** [Azure Monitoring & Storage](../README.md) · **Cloud:** Azure

## Real-world problem
The database application is timing out. The team suspects the disk is too slow.

## Use case
Disk Performance Metrics & IOPS.

## Free-tier implementation (from the kit)
1. Create a VM with a Standard HDD (cheap, slow).
2. **Task:** Use Azure Monitor to view the "Disk IOPS" and "Throughput" metrics. Compare this visually to the theoretical limits of the disk size to identify the bottleneck.

## Verification checklist
- [ ] Disk load generated (e.g., `fio`)
- [ ] IOPS/throughput charts captured
- [ ] Compared against the disk SKU limits

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
