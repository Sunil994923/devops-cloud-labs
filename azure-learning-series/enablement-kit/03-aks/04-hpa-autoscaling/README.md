# Scenario 4: The "Sudden Traffic Spike" Auto-Scaling

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [AKS](../README.md) › **Scenario 4**

🛠️ **Hands-on runbook (portal + kubectl, step by step):** [Runbook-AKS-POC4-Autoscaling.pdf](Runbook-AKS-POC4-Autoscaling.pdf)

**Topic:** [AKS](../README.md) · **Cloud:** Azure

## Real-world problem
A marketing campaign is launching at 9 AM, and traffic is expected to triple. You cannot manually add servers fast enough.

## Use case
Horizontal Pod Autoscaler (HPA).

## Free-tier implementation (from the kit)
1. Deploy a test application.
2. **Task:** Create an HPA that says "Scale up if CPU > 50%".
3. Run a stress test on the pod to spike CPU. Watch `kubectl get pods` to see new replicas spawn automatically to handle the load.

## Verification checklist
- [ ] Deployment has CPU requests set (HPA needs them)
- [ ] `kubectl get hpa` shows targets
- [ ] Replicas increase under load
- [ ] Replicas scale back down after load stops

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
