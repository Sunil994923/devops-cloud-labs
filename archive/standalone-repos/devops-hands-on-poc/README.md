# DevOps Hands-On POC

> **Repo 2 of 4** · Git workflows with a local remote, local CI gate, build once / deploy many, config and secrets, Terraform, Prometheus + Grafana, troubleshooting, Kubernetes.
> Fully local · free tools only · no cloud account required.

**Previous:** [docker-hands-on-poc](https://github.com/Sunil994923/docker-hands-on-poc) · **Next:** [jenkins-github-integration-poc](https://github.com/Sunil994923/jenkins-github-integration-poc)

## Learning path

| # | Repository | Focus |
|---|---|---|
| 1 | [docker-hands-on-poc](https://github.com/Sunil994923/docker-hands-on-poc) | Images, containers, volumes, networks, Compose, registries |
| **2** | **[devops-hands-on-poc](https://github.com/Sunil994923/devops-hands-on-poc)** (you are here) | Git, environments, IaC, monitoring, troubleshooting, Kubernetes |
| 3 | [jenkins-github-integration-poc](https://github.com/Sunil994923/jenkins-github-integration-poc) | Jenkins + local Git server (GitHub optional Part B) |
| 4 | [end-to-end-cicd-pipeline-poc](https://github.com/Sunil994923/end-to-end-cicd-pipeline-poc) | 12-stage CI/CD with health checks and rollback |

## Overview

Practice how development and operations work together on one laptop: a local bare Git remote, a pre-push CI gate (`scripts/ci.sh`), one image deployed to dev/qa/prod, Terraform, monitoring and optional Kubernetes.

## Project scope

- Task Tracker Flask API with env-based config, feature flags, `/metrics`, JSON logs
- Local Git remote + `scripts/install-git-hooks.sh` (pre-push runs `scripts/ci.sh`)
- `scripts/build.sh` / `scripts/deploy.sh` / smoke tests — build once, deploy many
- `environments/{dev,qa,prod}.env.example` and fail-fast production config
- Terraform (Docker provider, local) under `infra/terraform/`
- Prometheus + Grafana under `monitoring/`
- Kubernetes manifests (`k8s/base` + overlays); validate with kustomize/kubeconform (live cluster optional)
- GitHub Actions CI under `.github/workflows/` as an optional cloud-free alternative when you push to GitHub

## Documents

| Document | Location | Purpose |
|---|---|---|
| Guide PDF | [`docs/POC-2-DevOps-Practices-and-Kubernetes.pdf`](docs/POC-2-DevOps-Practices-and-Kubernetes.pdf) | Theory, every file, validation, interview questions (~41 pages) |
| Runbook PDF | [`docs/Runbook-POC-2-DevOps-HandsOn.pdf`](docs/Runbook-POC-2-DevOps-HandsOn.pdf) | Step-by-step with real terminal output (~11 pages) |
| Local source of truth | `C:\Sunil\devops-poc-guides\` | Generator + `reference-solution\02-devops-poc` |

Module write-ups: [`docs/00-requirements.md`](docs/00-requirements.md) … [`docs/08-kubernetes-fundamentals.md`](docs/08-kubernetes-fundamentals.md).

## Prerequisites

- POC 1 completed (Docker basics)
- Docker Desktop and Git Bash
- Working folder in the PDFs: `C:\Sunil\devops-labs\02-devops-poc` (+ `C:\Sunil\devops-labs\git-server`)

## Quick start

```bash
git clone https://github.com/Sunil994923/devops-hands-on-poc.git
cd devops-hands-on-poc

bash scripts/build.sh                 # lint + tests in Docker -> devops-poc-app:1.0.0-<sha>
bash scripts/deploy.sh dev            # http://localhost:8001
bash scripts/deploy.sh qa             # http://localhost:8002 — same image, different config
bash scripts/status.sh

# local CI gate (also installed as pre-push via scripts/install-git-hooks.sh)
bash scripts/ci.sh

docker compose -f monitoring/docker-compose.monitoring.yml up -d
# Prometheus http://localhost:9090   Grafana http://localhost:3000 (admin/admin)
```

**GitHub is optional.** The primary path in the PDFs uses a local bare repository and the pre-push hook. Pushing to GitHub and using Actions is Part B when you want it.

## Step-by-step

Follow the **guide PDF** and **runbook PDF** in [`docs/`](docs/). Module index:

| # | Module |
|---|---|
| 00 | [Requirements](docs/00-requirements.md) |
| 01 | [DevOps fundamentals](docs/01-devops-fundamentals.md) |
| 02 | [Git workflows](docs/02-git-github-workflows.md) (local remote first; GitHub optional) |
| 03 | [Build & deploy automation](docs/03-build-and-deploy-automation.md) |
| 04 | [Environments & configuration](docs/04-environments-and-configuration.md) |
| 05 | [Infrastructure as Code](docs/05-infrastructure-as-code.md) |
| 06 | [Monitoring & logging](docs/06-monitoring-and-logging.md) |
| 07 | [Troubleshooting drills](docs/07-application-troubleshooting.md) |
| 08 | [Kubernetes fundamentals](docs/08-kubernetes-fundamentals.md) |

## Validation

```bash
bash scripts/build.sh && bash scripts/deploy.sh dev
bash scripts/smoke_test.sh http://localhost:8001
bash scripts/ci.sh
bash scripts/install-git-hooks.sh    # then a broken change should block git push
# Terraform (from infra/terraform, via the guide's dockerized workflow)
# Prometheus: promtool check config / rules (see guide §6)
```

## Troubleshooting

- [docs/troubleshooting.md](docs/troubleshooting.md)
- Guide PDF §7 and incident drills in module 07

## Next

Continue with **Repo 3**: [jenkins-github-integration-poc](https://github.com/Sunil994923/jenkins-github-integration-poc) — Jenkins as code, local Git push trigger, Freestyle job chain; GitHub webhooks optional Part B.

**Previous:** [docker-hands-on-poc](https://github.com/Sunil994923/docker-hands-on-poc) · **Next:** [jenkins-github-integration-poc](https://github.com/Sunil994923/jenkins-github-integration-poc)
