# Scenario 2: The "Automated Cleanup" Job (Azure)

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Serverless](../README.md) › **Scenario 2**

🛠️ **Hands-on runbook (step by step):** [Runbook-Serverless-POC2-Function-Timer-Cleanup.pdf](Runbook-Serverless-POC2-Function-Timer-Cleanup.pdf)

**Topic:** [Serverless](../README.md) · **Cloud:** Multi-cloud

## Real-world problem
Your development environment generates hundreds of temporary log files every day. If not deleted, they fill up the storage and increase costs.

## Use case
Azure Function with Timer Trigger.

## Free-tier implementation (from the kit)
1. Create an Azure Function.
2. **Task:** Set a Trigger to run every day at midnight (`0 0 * * *`). Write code to list blobs in a specific container and delete any file older than 7 days.

## Verification checklist
- [ ] Note: Azure Functions use 6-field NCRONTAB — midnight is `0 0 0 * * *`
- [ ] Function lists and deletes blobs older than 7 days
- [ ] Run history shows success

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
