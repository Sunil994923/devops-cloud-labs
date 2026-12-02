# Scenario 4: The "Secure Customer File" Drop

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Azure Monitoring & Storage](../README.md) › **Scenario 4**

🛠️ **Hands-on runbook (step by step):** [Runbook-Monitoring-Storage-POC4-Secure-File-Drop-SAS.pdf](Runbook-Monitoring-Storage-POC4-Secure-File-Drop-SAS.pdf)

**Topic:** [Azure Monitoring & Storage](../README.md) · **Cloud:** Azure

## Real-world problem
You need to send a large confidential file to a client. You cannot email it due to size limits, and you don't want to give them permanent access to your storage account.

## Use case
Shared Access Signatures (SAS).

## Free-tier implementation (from the kit)
1. Upload a file to Blob Storage.
2. **Task:** Generate a SAS Token that expires in 1 hour and allows *only* Read permission on that specific file. Share the link. Prove that after 1 hour, the link returns a 403 Forbidden error.

## Verification checklist
- [ ] Blob-level SAS, permission `r` only
- [ ] Download works before expiry
- [ ] Write/list attempts fail
- [ ] 403 after expiry

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
