# Scenario 2: The "Departmental Collaboration" Hub & Spoke

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Azure Networking](../README.md) › **Scenario 2**

🛠️ **Hands-on runbook (portal + CLI, step by step):** [Runbook-POC2-Hub-Spoke-Peering.pdf](Runbook-POC2-Hub-Spoke-Peering.pdf)

**Topic:** [Azure Networking](../README.md) · **Cloud:** Azure

## Real-world problem
The HR department and the Finance department have separate networks for security, but they need to share a central directory service or backup server located in a central "Hub" network.

## Use case
Implement VNet Peering.

## Free-tier implementation (from the kit)
1. Create "VNet-HR" and "VNet-Finance".
2. Create a central "VNet-SharedServices".
3. **Task:** Peer the HR and Finance VNets to the Shared Services VNet.
4. Verify that a VM in HR can ping a VM in Shared Services using private IPs, simulating a secure corporate backbone.

## Verification checklist
- [ ] Three VNets with non-overlapping address spaces
- [ ] Peerings in Connected state (both directions)
- [ ] HR VM pings Shared Services VM by private IP
- [ ] (Bonus) Confirm HR cannot reach Finance — peering is non-transitive

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
