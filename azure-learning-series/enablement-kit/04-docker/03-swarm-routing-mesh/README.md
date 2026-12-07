# Scenario 3: The "Internal" Load Balancing

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Docker, Compose & Swarm](../README.md) › **Scenario 3**

🛠️ **Hands-on runbook (step by step):** [Runbook-Docker-POC3-Swarm-Load-Balancing.pdf](Runbook-Docker-POC3-Swarm-Load-Balancing.pdf)

**Topic:** [Docker, Compose & Swarm](../README.md) · **Cloud:** Local

## Real-world problem
You have a heavy background processing task (e.g., video rendering) and you want to split the work across 3 worker containers.

## Use case
Docker Swarm Services & Routing Mesh.

## Free-tier implementation (from the kit)
1. Initialize Swarm on your local machine.
2. **Task:** Deploy a service with 3 replicas (e.g., a simple web app). Access the service IP/Port multiple times. Observe how the Swarm "Routing Mesh" load balances your requests across the 3 replicas using Round Robin.

## Verification checklist
- [ ] `docker service ls` shows 3/3
- [ ] Repeated requests hit different container IDs

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
