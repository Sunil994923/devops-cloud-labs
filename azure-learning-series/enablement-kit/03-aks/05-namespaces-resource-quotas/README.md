# Scenario 5: The "Developer" Isolation

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [AKS](../README.md) › **Scenario 5**

🛠️ **Hands-on runbook (portal + kubectl, step by step):** [Runbook-AKS-POC5-Developer-Isolation.pdf](Runbook-AKS-POC5-Developer-Isolation.pdf)

**Topic:** [AKS](../README.md) · **Cloud:** Azure

## Real-world problem
Developers are overwriting each other's configurations in the production cluster.

## Use case
Namespaces & Resource Quotas.

## Free-tier implementation (from the kit)
1. Create two namespaces: `dev-team-alpha` and `dev-team-beta`.
2. **Task:** Apply a Resource Quota to `dev-team-alpha` limiting them to 1 CPU core and 1GB RAM.
3. Ask a "developer" to deploy a heavy app in that namespace and watch it get restricted or fail, while `dev-team-beta` works fine.

## Verification checklist
- [ ] Quota applied to `dev-team-alpha`
- [ ] Heavy deployment rejected/limited in alpha
- [ ] Same deployment succeeds in beta

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
