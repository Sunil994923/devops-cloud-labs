# Scenario 3: The "Broken Server" Alert

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Azure Monitoring & Storage](../README.md) › **Scenario 3**

🛠️ **Hands-on runbook (step by step):** [Runbook-Monitoring-Storage-POC3-Broken-Server-Alert.pdf](Runbook-Monitoring-Storage-POC3-Broken-Server-Alert.pdf)

**Topic:** [Azure Monitoring & Storage](../README.md) · **Cloud:** Azure

## Real-world problem
A critical web server goes down at 2 AM, but the Ops team doesn't find out until customers complain at 9 AM.

## Use case
Azure Monitor Alerts.

## Free-tier implementation (from the kit)
1. Create a `B1s` VM.
2. **Task:** Set up a Metric Alert: "If CPU Percentage > 90% for 5 minutes, send an email."
3. Simulate load on the VM (e.g., using stress tool) to trigger the alert and receive the email.

## Verification checklist
- [ ] Action group with email receiver
- [ ] Metric alert rule created
- [ ] Alert fired and email received
- [ ] Alert resolved after load stops

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
