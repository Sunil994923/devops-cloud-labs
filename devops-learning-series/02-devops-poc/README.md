# POC 2 — DevOps practices

> **POC 2 of 4** · Local Git remote, CI gate, build once / deploy many, config & secrets, Terraform, Prometheus + Grafana, troubleshooting, Kubernetes. Fully local · free tools only.

**Previous:** [01-docker-poc](../01-docker-poc/README.md) · **Next:** [03-jenkins-poc](../03-jenkins-poc/README.md) · [Series home](../README.md)

## Overview

Practice how development and operations work together on one machine: a bare Git remote, a pre-push CI gate (`scripts/ci.sh`), one image deployed to dev/qa/prod, infrastructure as code, monitoring, and optional Kubernetes validation.

## Project scope

- Task Tracker Flask API with env-based config, feature flags, `/metrics`, JSON logs
- Local Git remote + `scripts/install-git-hooks.sh` (pre-push runs `scripts/ci.sh`)
- `scripts/build.sh` / `scripts/deploy.sh` / smoke tests — build once, deploy many
- `environments/{dev,qa,prod}.env.example` and fail-fast production config
- Terraform (Docker provider) under `infra/terraform/`
- Prometheus + Grafana under `monitoring/`
- Kubernetes manifests (`k8s/base` + overlays); validate with kustomize/kubeconform
- Optional GitHub Actions under `.github/workflows/` when you push to GitHub (Part B)

## Prerequisites

- POC 1 completed (Docker basics)
- Docker Desktop and Git Bash
- Lab copies: `C:\Sunil\devops-labs\02-devops-poc` and `C:\Sunil\devops-labs\git-server`

## Quick start

```bash
cd C:/Sunil/devops-labs/02-devops-poc
bash scripts/setup-local-git.sh    # creates bare remote under ../git-server
bash scripts/install-git-hooks.sh
cd app && pip install -r requirements-dev.txt && pytest -v && cd ..
bash scripts/ci.sh                   # full local CI gate
```

| Document | Link |
|----------|------|
| Guide | [../docs/guides/POC-2-Guide-DevOps.md](../docs/guides/POC-2-Guide-DevOps.md) ([PDF](../docs/guides/POC-2-Guide-DevOps.pdf)) |
| Runbook | [../docs/runbooks/POC-2-Runbook-DevOps.md](../docs/runbooks/POC-2-Runbook-DevOps.md) ([PDF](../docs/runbooks/POC-2-Runbook-DevOps.pdf)) |

## Step-by-step

Work through the guide module by module, then run the runbook commands. Module markdown lives under [docs/](docs/) (`00-requirements.md` through `08-kubernetes-fundamentals.md`).

## Validation

```bash
bash scripts/ci.sh
bash scripts/build.sh
APP_ENV=qa bash scripts/deploy.sh
./scripts/smoke_test.sh http://localhost:5000
```

Terraform plan/apply and monitoring dashboards are validated in the runbook; see guide § validation checklist.

## Troubleshooting

- Guide PDF and [docs/](docs/) modules 06–07 (observability & troubleshooting)
- `scripts/ci.sh` output and smoke test failures (wrong `APP_ENV` or port)


## Markdown modules

All learning notes for this POC also appear in the series hub: [../docs/modules/02-devops/](../docs/modules/02-devops/) — full index: [../docs/README.md](../docs/README.md).

## Next

Continue with [03-jenkins-poc](../03-jenkins-poc/README.md) — Jenkins with a **local Git server** by default; GitHub integration is optional Part B.

**Previous:** [01-docker-poc](../01-docker-poc/README.md) · **Next:** [03-jenkins-poc](../03-jenkins-poc/README.md) · [Series home](../README.md)