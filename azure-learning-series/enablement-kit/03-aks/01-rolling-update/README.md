# Scenario 1: The "Blue-Green" Zero Downtime Release

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [AKS](../README.md) › **Scenario 1**

🛠️ **Hands-on runbook (portal + kubectl, step by step):** [Runbook-AKS-POC1-Zero-Downtime-Release.pdf](Runbook-AKS-POC1-Zero-Downtime-Release.pdf)

**Topic:** [AKS](../README.md) · **Cloud:** Azure

## Real-world problem
You need to update a live application from v1.0 to v2.0 without users experiencing an error page or downtime.

## Use case
Kubernetes Rolling Updates.

## Free-tier implementation (from the kit)
1. Create a basic AKS cluster (1 node, `Standard_B2s` to save cost).
2. Deploy an Nginx Deployment (v1).
3. **Task:** Update the deployment image to v2. Watch `kubectl get pods` to see v1 pods terminate only after v2 pods are "Running". Access the service continuously to prove connectivity persists.

## Verification checklist
- [ ] v1 serving via Service
- [ ] Rollout to v2 completes
- [ ] Continuous curl loop shows no errors
- [ ] (Bonus) `kubectl rollout undo` works

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
