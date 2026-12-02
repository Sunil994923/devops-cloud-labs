# Scenario 2: The "Local Staging" Environment

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Docker, Compose & Swarm](../README.md) › **Scenario 2**

🛠️ **Hands-on runbook (step by step):** [Runbook-Docker-POC2-Local-Staging-Compose.pdf](Runbook-Docker-POC2-Local-Staging-Compose.pdf)

**Topic:** [Docker, Compose & Swarm](../README.md) · **Cloud:** Local

## Real-world problem
A developer needs to run a complex stack (Web Server + Database + Cache) locally on their laptop that mimics production.

## Use case
Docker Compose.

## Free-tier implementation (from the kit)
1. Write a `docker-compose.yml` file defining services for Nginx, Redis, and Python.
2. **Task:** Run `docker-compose up`. Verify all 3 containers spin up together and can talk to each other on a shared network created automatically by Compose.

## Verification checklist
- [ ] All 3 services up
- [ ] Python app reaches Redis by service name
- [ ] Nginx proxies to the Python app

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
