# Scenario 5: The "Serverless API" Backend (GCP)

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Serverless](../README.md) › **Scenario 5**

🛠️ **Hands-on runbook (step by step):** [Runbook-Serverless-POC5-GCP-Serverless-API.pdf](Runbook-Serverless-POC5-GCP-Serverless-API.pdf)

**Topic:** [Serverless](../README.md) · **Cloud:** Multi-cloud

## Real-world problem
You need a backend API for a mobile app that says "Hello User". You don't want to manage a server just to return a simple JSON response.

## Use case
GCP Cloud Functions (HTTP Trigger).

## Free-tier implementation (from the kit)
1. Create a Cloud Function (Python/Node.js) using an HTTP Trigger.
2. **Task:** Write code to return `{"message": "Hello World"}`.
3. Copy the provided URL and paste it into a browser to see the API response. Discuss how this scales to millions of requests automatically.

## Verification checklist
- [ ] Function deployed with HTTP trigger
- [ ] URL returns the JSON
- [ ] Notes on scaling/concurrency

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
