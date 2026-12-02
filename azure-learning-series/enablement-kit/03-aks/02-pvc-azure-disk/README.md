# Scenario 2: The "Customer Database" Persistence

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [AKS](../README.md) › **Scenario 2**

🛠️ **Hands-on runbook (portal + kubectl, step by step):** [Runbook-AKS-POC2-Database-Persistence.pdf](Runbook-AKS-POC2-Database-Persistence.pdf)

**Topic:** [AKS](../README.md) · **Cloud:** Azure

## Real-world problem
A stateful application (like a WordPress blog) crashes when the pod restarts because all the blog posts are stored inside the container (which is ephemeral).

## Use case
Persistent Volumes (PVC) & Azure Disk.

## Free-tier implementation (from the kit)
1. Deploy a MySQL database with a PVC (using Azure Disk Standard LRS).
2. Create a database entry (e.g., "INSERT INTO test...").
3. **Task:** Delete the MySQL Pod. Wait for Kubernetes to recreate it. Query the database to prove the data (the row you inserted) still exists.

## Verification checklist
- [ ] PVC Bound to an Azure Disk
- [ ] Row inserted
- [ ] Pod deleted and recreated
- [ ] Row still present

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
