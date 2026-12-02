# Scenario 5: The "Secure Admin" Access

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [AWS Networking](../README.md) › **Scenario 5**

🛠️ **Hands-on runbook (console + CLI, step by step):** [Runbook-AWS-POC5-Secure-Admin-Access.pdf](Runbook-AWS-POC5-Secure-Admin-Access.pdf)

**Topic:** [AWS Networking](../README.md) · **Cloud:** AWS

## Real-world problem
You cannot open Port 22 to the world on production database servers.

## Use case
Security Groups (Source Restriction).

## Free-tier implementation (from the kit)
1. Launch a DB instance in a private subnet.
2. **Task:** Configure the Security Group attached to the DB instance to allow SSH (Port 22) *only* from your laptop's current Public IP address (found using `whatismyip.com`). This simulates a "Lockdown" for administrative access.

## Verification checklist
- [ ] SG inbound 22 source = `<your-ip>/32`
- [ ] SSH from another IP is refused/times out

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
