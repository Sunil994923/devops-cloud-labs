# Scenario 5: The "Custom Domain" Resolution

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Azure Networking](../README.md) › **Scenario 5**

🛠️ **Hands-on runbook (portal + CLI, step by step):** [Runbook-POC5-Private-DNS-Resolution.pdf](Runbook-POC5-Private-DNS-Resolution.pdf)

**Topic:** [Azure Networking](../README.md) · **Cloud:** Azure

## Real-world problem
Developers are tired of remembering IP addresses (like 10.0.0.4) for their internal tools. They want to access servers by user-friendly names (e.g., `dashboard.internal`).

## Use case
Private DNS Zones.

## Free-tier implementation (from the kit)
1. Deploy a VM.
2. Create an Azure Private DNS Zone (e.g., `company.local`).
3. **Task:** Register the VM's IP with the hostname `web.company.local`.
4. From your local machine (connected via VPN or another VM in the VNet), ping `web.company.local` to verify DNS resolution.

## Verification checklist
- [ ] Private DNS zone linked to the VNet
- [ ] A record `web` → VM private IP
- [ ] `nslookup web.company.local` resolves from inside the VNet

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
