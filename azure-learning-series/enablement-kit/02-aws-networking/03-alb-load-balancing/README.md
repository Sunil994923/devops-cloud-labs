# Scenario 3: The "Load-Balanced" High Availability App

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [AWS Networking](../README.md) › **Scenario 3**

🛠️ **Hands-on runbook (console + CLI, step by step):** [Runbook-AWS-POC3-Load-Balanced-HA-App.pdf](Runbook-AWS-POC3-Load-Balanced-HA-App.pdf)

**Topic:** [AWS Networking](../README.md) · **Cloud:** AWS

## Real-world problem
A popular e-commerce site crashes if traffic goes to a single server. You need to distribute traffic across multiple servers.

## Use case
Application Load Balancer (ALB).

## Free-tier implementation (from the kit)
1. Launch two `t2.micro` instances in different subnets (or same subnet).
2. Create a standard ALB (Free Tier includes 750 hours).
3. **Task:** Register both instances as "Targets". Access the ALB DNS name. Refresh the page to see requests hitting different servers (by configuring a slightly different homepage on each).

## Verification checklist
- [ ] Both targets healthy
- [ ] Refreshing ALB DNS alternates between servers

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
