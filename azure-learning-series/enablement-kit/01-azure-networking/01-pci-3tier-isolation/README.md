# Scenario 1: The "Financial Data" Isolation (PCI Compliance)

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Azure Networking](../README.md) › **Scenario 1**

🛠️ **Hands-on runbook (portal + CLI, step by step):** [Runbook-POC1-Financial-Data-Isolation.pdf](Runbook-POC1-Financial-Data-Isolation.pdf)

**Topic:** [Azure Networking](../README.md) · **Cloud:** Azure

## Real-world problem
A FinTech app processes payments. The database server holding credit card numbers must never be accessible from the public internet, but the web server needs to be public to accept user inputs.

## Use case
Architect a secure 3-tier network.

## Free-tier implementation (from the kit)
1. Create a VNet with a Public Subnet and a Private Subnet.
2. Deploy a `B1s` VM (Web Server) in the Public Subnet with a Public IP.
3. Deploy a `B1s` VM (Database) in the Private Subnet with NO Public IP.
4. **Task:** Configure NSGs so the Web Server can talk to the DB Server on port 1433, but the DB Server has zero internet access.

## Verification checklist
- [ ] Web VM reachable from the internet
- [ ] Web VM can connect to DB VM on 1433
- [ ] DB VM has no public IP
- [ ] DB VM cannot reach the internet (outbound blocked)

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
