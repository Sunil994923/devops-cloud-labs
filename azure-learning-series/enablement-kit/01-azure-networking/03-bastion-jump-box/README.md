# Scenario 3: The "Secure Remote Access" Bastion Host

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Azure Networking](../README.md) › **Scenario 3**

🛠️ **Hands-on runbook (portal + CLI, step by step):** [Runbook-POC3-Secure-Remote-Access-Bastion.pdf](Runbook-POC3-Secure-Remote-Access-Bastion.pdf)

**Topic:** [Azure Networking](../README.md) · **Cloud:** Azure

## Real-world problem
System administrators need to patch private backend servers, but opening SSH/RDP ports (22/3389) to the whole internet is a major security risk.

## Use case
Deploy a Jump Box / Bastion Host.

## Free-tier implementation (from the kit)
1. Deploy a `B1s` VM in a Public Subnet (The Bastion).
2. Deploy a `B1s` VM in a Private Subnet (The Target).
3. **Task:** Lock down the Target's NSG to only accept SSH/RDP traffic *specifically* from the Bastion Host's private IP. Access the Private VM by "jumping" through the Public one.

## Verification checklist
- [ ] Target NSG allows 22 only from Bastion private IP
- [ ] Direct SSH to Target from laptop fails
- [ ] `ssh -J` through Bastion to Target works

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
