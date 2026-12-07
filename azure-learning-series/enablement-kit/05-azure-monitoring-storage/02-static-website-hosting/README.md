# Scenario 2: The "Serverless" Web Hosting

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Azure Monitoring & Storage](../README.md) › **Scenario 2**

🛠️ **Hands-on runbook (step by step):** [Runbook-Monitoring-Storage-POC2-Static-Website.pdf](Runbook-Monitoring-Storage-POC2-Static-Website.pdf)

**Topic:** [Azure Monitoring & Storage](../README.md) · **Cloud:** Azure

## Real-world problem
A startup wants to host a global marketing website but cannot afford expensive web servers or content delivery networks (CDNs) yet.

## Use case
Static Website Hosting on Azure Storage.

## Free-tier implementation (from the kit)
1. Enable "Static Website" on a Storage Account.
2. Upload an `index.html` file.
3. **Task:** Access the website via the `*.z1.web.core.windows.net` endpoint. Show that they are hosting a site for pennies without a single VM.

## Verification checklist
- [ ] `$web` container exists
- [ ] Site loads on the static website endpoint
- [ ] 404 page configured

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
