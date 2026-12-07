# Scenario 1: The "Cold Storage" Archival (Cost Saving)

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Azure Monitoring & Storage](../README.md) › **Scenario 1**

🛠️ **Hands-on runbook (step by step):** [Runbook-Monitoring-Storage-POC1-Cold-Storage-Archival.pdf](Runbook-Monitoring-Storage-POC1-Cold-Storage-Archival.pdf)

**Topic:** [Azure Monitoring & Storage](../README.md) · **Cloud:** Azure

## Real-world problem
Storing 5 TB of backup video files on "Hot" storage is expensive. They are rarely accessed but legally required to be kept for 7 years.

## Use case
Blob Lifecycle Management.

## Free-tier implementation (from the kit)
1. Create a Storage Account (v2).
2. **Task:** Create a Lifecycle Rule: "Move blobs to Cool access tier 1 day after creation, and to Archive tier 30 days after creation."
3. Upload a file and verify (or inspect) the rule logic to demonstrate cost automation.

## Verification checklist
- [ ] StorageV2 account created
- [ ] Lifecycle policy JSON saved here
- [ ] Blob tier changes (or policy logic explained)

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
