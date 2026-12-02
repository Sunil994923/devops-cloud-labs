# Scenario 3: The "Microservices" Routing

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [AKS](../README.md) › **Scenario 3**

🛠️ **Hands-on runbook (portal + kubectl, step by step):** [Runbook-AKS-POC3-Microservices-Routing.pdf](Runbook-AKS-POC3-Microservices-Routing.pdf)

**Topic:** [AKS](../README.md) · **Cloud:** Azure

## Real-world problem
You have two services (Users and Orders) running on the same cluster IP. You need to route traffic based on the URL (e.g., `myapp.com/users` vs `myapp.com/orders`).

## Use case
Ingress Controller.

## Free-tier implementation (from the kit)
1. Deploy two simple apps: "App-A" and "App-B".
2. Install an NGINX Ingress Controller.
3. **Task:** Create an Ingress resource that routes traffic for `/serviceA` to App-A and `/serviceB` to App-B. Access the public IP using these paths to verify routing.

## Verification checklist
- [ ] Ingress controller has a public IP
- [ ] `/serviceA` → App-A
- [ ] `/serviceB` → App-B

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
