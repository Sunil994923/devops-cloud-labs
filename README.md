# devops-cloud-labs

Hands-on DevOps and cloud labs: Docker → DevOps practices → Jenkins → end-to-end CI/CD, then the same skills applied on Microsoft Azure.

> **Consolidated repository.** The two series were separate GitHub repositories until December 2026. Full commit history was kept; see [MIGRATION.md](MIGRATION.md).

| Folder | What it is | Runs on | Was repo |
|---|---|---|---|
| [devops-learning-series](devops-learning-series/) | 4 POCs: Docker, DevOps (Git workflows, Terraform, monitoring, Kubernetes), Jenkins, 12-stage CI/CD pipeline with rollback | Local, free tools only | `devops-learning-series` |
| [azure-learning-series](azure-learning-series/) | POC-1: application-independent Azure VM end to end (networking, Docker, reverse proxy, HTTPS, monitoring, backup, security, cost, teardown); POCs 2-9 planned | Azure (paid; cost guardrails in every POC) | `azure-learning-series` |
| [archive/standalone-repos](archive/standalone-repos/) | The four original single-POC repositories that became `devops-learning-series` (their GitHub repos were already deleted; history and PDF guides recovered from local clones) | | local clones only |

## Learning order

```mermaid
flowchart LR
    D[1 Docker] --> O[2 DevOps] --> J[3 Jenkins] --> C[4 CI/CD] --> A[Azure POC-1 VM]
```

1. Start at [devops-learning-series/docs/README.md](devops-learning-series/docs/README.md) and work through POCs 1 → 4 (POC 4 uses the Jenkins from POC 3).
2. Then [azure-learning-series/docs/README.md](azure-learning-series/docs/README.md): it reuses the Docker and deployment skills on a real VM.

## Working in this repository

- Lab instructions still say to copy each DevOps POC to `C:\Sunil\devops-labs\<poc>` before running it. That still applies.
- **CI:** [.github/workflows](.github/workflows/) has one workflow per series, triggered only when that folder changes. No secrets or cloud credentials needed.
- `archive/` is read-only history; make changes in `devops-learning-series/`.

## Related repositories

- `engineering-portfolio`: projects that these pipelines and containers could deploy.
