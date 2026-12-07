# Scenario 4: The "Emergency IP Blocking" (Incident Response)

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [AWS Networking](../README.md) › **Scenario 4**

🛠️ **Hands-on runbook (console + CLI, step by step):** [Runbook-AWS-POC4-Emergency-IP-Blocking.pdf](Runbook-AWS-POC4-Emergency-IP-Blocking.pdf)

**Topic:** [AWS Networking](../README.md) · **Cloud:** AWS

## Real-world problem
Security teams identify a specific IP address (e.g., a known attacker IP) scanning the network. They need to block it immediately across the whole subnet.

## Use case
Network Access Control Lists (NACLs).

## Free-tier implementation (from the kit)
1. Create a Web Server `t2.micro`.
2. Edit the Subnet's NACL (Network ACL).
3. **Task:** Add a "Deny" rule for the specific attacker IP (or use your own IP for testing) for all traffic. Verify that traffic is now dropped at the subnet level before it even reaches the server.

## Verification checklist
- [ ] Deny rule numbered lower than the allow rules
- [ ] Traffic from the blocked IP times out
- [ ] Removing the rule restores access

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
