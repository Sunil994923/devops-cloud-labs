# Scenario 5: The "Secure" Overlay Network

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Docker, Compose & Swarm](../README.md) › **Scenario 5**

🛠️ **Hands-on runbook (step by step):** [Runbook-Docker-POC5-Encrypted-Overlay.pdf](Runbook-Docker-POC5-Encrypted-Overlay.pdf)

**Topic:** [Docker, Compose & Swarm](../README.md) · **Cloud:** Local

## Real-world problem
You are running Swarm across two different nodes (VMs) and need the traffic between them to be encrypted so no one can sniff the data.

## Use case
Docker Overlay Network with Encryption.

## Free-tier implementation (from the kit)
1. Init Swarm on two VMs (or simulate on one machine).
2. **Task:** Create an overlay network with the `--opt encrypted` flag. Deploy a service on this network. Discuss how this creates an IPsec tunnel between nodes for secure data transfer.

## Verification checklist
- [ ] Overlay network created with `encrypted` option
- [ ] Service tasks on the network can reach each other
- [ ] Write-up of how IPsec/ESP is used between nodes

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
