# End-to-End CI/CD Pipeline POC

> **Repo 4 of 4** · Capstone: git push → Jenkins → dependencies, build, tests + coverage gate, quality gates, image, registry, deploy, health checks, automatic rollback.
> Fully local · free tools only · **runs on the Jenkins from Repo 3**.

**Previous:** [jenkins-github-integration-poc](https://github.com/Sunil994923/jenkins-github-integration-poc) · **Next:** —

## Learning path

| # | Repository | What it contributes here |
|---|---|---|
| 1 | [docker-hands-on-poc](https://github.com/Sunil994923/docker-hands-on-poc) | Dockerfile patterns, tagging, registries, deploy-with-rollback |
| 2 | [devops-hands-on-poc](https://github.com/Sunil994923/devops-hands-on-poc) | Branching, environments, smoke tests, Kubernetes, monitoring |
| 3 | [jenkins-github-integration-poc](https://github.com/Sunil994923/jenkins-github-integration-poc) | **Jenkins instance this pipeline runs on** — [setup](https://github.com/Sunil994923/jenkins-github-integration-poc#quick-start) |
| **4** | **[end-to-end-cicd-pipeline-poc](https://github.com/Sunil994923/end-to-end-cicd-pipeline-poc)** (you are here) | Complete 12-stage automated workflow |

## Overview

This repo is the release pipeline. It does **not** ship its own Jenkins. Start (or keep) Jenkins from [jenkins-github-integration-poc](https://github.com/Sunil994923/jenkins-github-integration-poc) (`http://localhost:8080`), then point a Pipeline job at this repository — by default via the **local Git server** (`scripts/create-local-repo.sh`), same pattern as Repo 3 Part A. GitHub webhook + PAT is optional Part B.

## Project scope

- 12-stage declarative `Jenkinsfile` (coverage ≥ 80%, flake8, bandit, hadolint, kubeconform)
- Local registry (`infra/docker-compose.registry.yml` on `:5000`); Docker Hub optional
- Deploy to local Docker (`:8000`) or Kubernetes (optional); health + smoke + version check
- Automatic rollback on failed health; manual `ROLLBACK_TO_TAG`; `SIMULATE_BAD_RELEASE` demo
- `scripts/create-local-repo.sh` + post-receive notifyCommit (local equivalent of a webhook)
- Optional GitHub Actions publish workflow under `.github/workflows/`

### Pipeline parameters

| Parameter | Default | Purpose |
|---|---|---|
| `DEPLOY_TARGET` | `docker` | `docker` or `kubernetes` |
| `REGISTRY` | `localhost:5000` | or `docker.io/<user>` |
| `SIMULATE_BAD_RELEASE` | `false` | image whose `/health` fails → auto-rollback |
| `ROLLBACK_TO_TAG` | *(empty)* | manual rollback to an existing tag |

## Documents

| Document | Location | Purpose |
|---|---|---|
| Guide PDF | [`docs/POC-4-End-to-End-CICD-Pipeline.pdf`](docs/POC-4-End-to-End-CICD-Pipeline.pdf) | All 12 stages, rollback demos, interview questions (~28 pages) |
| Runbook PDF | [`docs/Runbook-POC-4-CICD-Pipeline-HandsOn.pdf`](docs/Runbook-POC-4-CICD-Pipeline-HandsOn.pdf) | End-to-end: registry → Pipeline job → push release → auto + manual rollback (~6 pages) |
| Local source of truth | `C:\Sunil\devops-poc-guides\` | Generator + `reference-solution\04-cicd-poc` |

Modules: [`docs/00-requirements.md`](docs/00-requirements.md) … [`docs/08-github-actions-and-secrets.md`](docs/08-github-actions-and-secrets.md).

## Prerequisites

- **Required:** [Repo 3 Jenkins](https://github.com/Sunil994923/jenkins-github-integration-poc#quick-start) up at `http://localhost:8080` ([installation module](https://github.com/Sunil994923/jenkins-github-integration-poc/blob/main/docs/01-installation-and-setup.md))
- POCs 1–2 recommended
- Docker Desktop and Git Bash
- Working folder in the PDFs: `C:\Sunil\devops-labs\04-cicd-poc` (+ shared `git-server`, Jenkins from POC 3)

## Quick start

```bash
# 1) Jenkins from repo 3 must already be running on :8080

git clone https://github.com/Sunil994923/end-to-end-cicd-pipeline-poc.git
cd end-to-end-cicd-pipeline-poc
cp .env.example .env
docker compose -f infra/docker-compose.registry.yml up -d   # local registry :5000

# 2) Local Git remote (Part A — same as repo 3)
bash scripts/create-local-repo.sh cicd-poc
git remote add local ../git-server/cicd-poc.git             # adjust path if needed
git push -u local main

# 3) In Jenkins: New Item → Pipeline → Pipeline script from SCM
#    Repository URL: file:///git/cicd-poc.git  (or your GitHub URL for Part B)
#    Script path: Jenkinsfile → Save → Build Now
```

**Expected (success path):**

```text
Required test coverage of 80% reached.
Summary: ... Valid: 4, Invalid: 0 ...
==> HEALTHY
```

```bash
curl.exe http://localhost:8000/
```

**Part B (optional):** point the job at this GitHub repo with a PAT and webhook, as in Repo 3 modules 04–05. Not required for the local learning path.

## Step-by-step

Follow the **guide PDF** in [`docs/`](docs/). Module map:

| # | Module |
|---|---|
| 00 | [Requirements](docs/00-requirements.md) |
| 01 | [Architecture — four repos](docs/01-architecture.md) |
| 02 | [Setup: registry, Jenkins job, local Git / webhook](docs/02-setup.md) |
| 03 | [Twelve pipeline stages](docs/03-pipeline-stages.md) |
| 04 | [Registry & tagging](docs/04-registry-and-tagging.md) |
| 05 | [Deploy: Docker & Kubernetes](docs/05-deployment-docker-and-kubernetes.md) |
| 06 | [Health, failure handling & rollback](docs/06-health-checks-failure-rollback.md) |
| 07 | [Monitoring](docs/07-monitoring.md) |
| 08 | [Optional: GitHub Actions](docs/08-github-actions-and-secrets.md) |

## Validation

```bash
# On Jenkins (after job exists): Build Now → all 12 stages green
# Build with SIMULATE_BAD_RELEASE=true → automatic rollback
# Build with ROLLBACK_TO_TAG=<previous> → manual rollback
curl.exe http://localhost:8000/
```

## Troubleshooting

- [docs/troubleshooting.md](docs/troubleshooting.md)
- Guide PDF §7
- If Jenkins is down, fix Repo 3 first: [jenkins-github-integration-poc](https://github.com/Sunil994923/jenkins-github-integration-poc)

## Next

Series complete. Re-run bad-release and manual rollback demos from the guide/runbook whenever you need a refresher. Optional: enable Docker Desktop Kubernetes and exercise `DEPLOY_TARGET=kubernetes`.

**Previous:** [jenkins-github-integration-poc](https://github.com/Sunil994923/jenkins-github-integration-poc) · **Next:** —
