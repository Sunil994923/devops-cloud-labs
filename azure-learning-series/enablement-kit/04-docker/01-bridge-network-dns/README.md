# Scenario 1: The "Microservices" Communication

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Docker, Compose & Swarm](../README.md) › **Scenario 1**

🛠️ **Hands-on runbook (step by step):** [Runbook-Docker-POC1-Microservices-Communication.pdf](Runbook-Docker-POC1-Microservices-Communication.pdf)

**Topic:** [Docker, Compose & Swarm](../README.md) · **Cloud:** Local

## Real-world problem
A frontend web app needs to call a backend API. Hardcoding IP addresses is bad practice because IPs change in containers.

## Use case
Docker Bridge Networking (Service Discovery).

## Free-tier implementation (from the kit)
1. Create a custom bridge network `app-net`.
2. Run a container named `db` in that network.
3. Run a container named `web` in that network.
4. **Task:** From inside the `web` container, `ping db`. Prove that Docker resolves the hostname automatically.

## Verification checklist
- [ ] `ping db` works on `app-net`
- [ ] (Bonus) Same ping fails on the default bridge

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
