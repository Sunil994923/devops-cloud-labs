# Environment setup

[Repository home](../../README.md) › [Enablement kit](../README.md) › **docs**

## Tools
- [ ] Azure CLI (`az version`) and `az login`
- [ ] AWS CLI v2 (`aws --version`) and `aws configure`
- [ ] gcloud CLI (only for scenario 6.5)
- [ ] kubectl (`az aks install-cli`) and Helm
- [ ] Docker Desktop (with Compose v2)
- [ ] Terraform / Bicep (optional, for IaC versions of the labs)
- [ ] VS Code extensions: Azure Account, Bicep, Kubernetes, Docker

## Cost guardrails
Repository-wide rules (what bills when stopped, daily habit): [docs/conventions/cost-guardrails.md](../../docs/conventions/cost-guardrails.md).

- [ ] Azure: Cost Management → Budgets → monthly budget with email alerts at 50/80/100%
- [ ] AWS: Billing → Budgets → zero-spend budget
- [ ] Pick one default region and stick to it

## Conventions
How these lab names relate to the POC series' CAF-style names: [docs/conventions/naming-and-tagging.md](../../docs/conventions/naming-and-tagging.md#enablement-kit-labs).

- Resource group per scenario: `rg-learn-<topic#>-<scenario#>`, e.g. `rg-learn-01-03`
- Tags: `project=learning`, `scenario=<folder-name>`, `owner=<you>`
