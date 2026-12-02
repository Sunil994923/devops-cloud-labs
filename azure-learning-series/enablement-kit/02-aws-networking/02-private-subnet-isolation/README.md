# Scenario 2: The "Locked-Down" Data Science Lab

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [AWS Networking](../README.md) › **Scenario 2**

🛠️ **Hands-on runbook (console + CLI, step by step):** [Runbook-AWS-POC2-Locked-Down-Lab.pdf](Runbook-AWS-POC2-Locked-Down-Lab.pdf)

**Topic:** [AWS Networking](../README.md) · **Cloud:** AWS

## Real-world problem
Data scientists working on sensitive PII (Personally Identifiable Information) need a sandbox environment. They must not be able to accidentally leak data to the internet.

## Use case
Private Subnet Isolation (without NAT Gateway).

## Free-tier implementation (from the kit)
1. Create a Private Subnet (do *not* attach a route to an Internet Gateway or NAT Gateway).
2. Launch a `t2.micro` instance here.
3. **Task:** Verify isolation. Try to `ping google.com` or run `yum update`. It will fail. This proves the environment is secure for sensitive data processing.

## Verification checklist
- [ ] Route table has only the local route
- [ ] `ping google.com` fails
- [ ] `yum update` fails

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
