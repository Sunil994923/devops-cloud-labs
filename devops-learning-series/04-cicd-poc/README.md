# POC 4 — End-to-end CI/CD

> **POC 4 of 4** · Capstone: git push → Jenkins → dependencies, tests + coverage gate, quality tools, image, registry, deploy, health checks, automatic rollback. Runs on **Jenkins from [03-jenkins-poc](../03-jenkins-poc/README.md)** — not a separate Jenkins install.

**Previous:** [03-jenkins-poc](../03-jenkins-poc/README.md) · **Next:** — · [Series home](../README.md)

## Overview

This project is the release pipeline only. Start (or keep) Jenkins from POC 3 at `http://localhost:8080`, register this repo with the local Git server, and run the declarative `Jenkinsfile`. GitHub webhook + PAT is optional Part B.

## Project scope

- 12-stage declarative `Jenkinsfile` (coverage ≥ 80%, flake8, bandit, hadolint, kubeconform)
- Local registry (`infra/docker-compose.registry.yml` on `:5000`); Docker Hub optional
- Deploy to local Docker (`:8000`) or Kubernetes (optional); health + smoke + version check
- Automatic rollback on failed health; parameters `SIMULATE_BAD_RELEASE`, `ROLLBACK_TO_TAG`
- `scripts/create-local-repo.sh` + post-receive notify (local webhook equivalent)

### Jenkins SCM — monorepo vs lab copy

**Preferred for learning:** check out your **lab copy** at `C:\Sunil\devops-labs\04-cicd-poc` as a single-repo SCM URL (`file:///…/04-cicd-poc.git` or local remote). Set **Script Path** to `Jenkinsfile` at the repo root.

**If SCM points at this monorepo** (`devops-learning-series`):

| Field | Value |
|-------|--------|
| Script Path | `04-cicd-poc/Jenkinsfile` |
| Pipeline steps | Wrap shell/`docker`/`pytest` steps in `dir('04-cicd-poc') { … }` so paths match the POC layout |

POC 3 Jenkins must already be running and able to clone the same SCM URL you configure here.

## Prerequisites

- **Required:** [03-jenkins-poc](../03-jenkins-poc/README.md) Jenkins up at `http://localhost:8080`
- POCs 1–2 recommended
- Docker Desktop and Git Bash
- Lab folder: `C:\Sunil\devops-labs\04-cicd-poc` (+ shared `git-server`)

## Quick start

```bash
# 1) Jenkins from POC 3 must already be running

cd C:/Sunil/devops-labs/04-cicd-poc
cp .env.example .env
docker compose -f infra/docker-compose.registry.yml up -d

bash scripts/create-local-repo.sh cicd-poc
git remote add local ../git-server/cicd-poc.git
git push -u local main

# 2) Jenkins: New Item → Pipeline → Pipeline script from SCM
#    Repository URL: file:///…/cicd-poc.git  (lab copy — preferred)
#    Script Path: Jenkinsfile   OR   04-cicd-poc/Jenkinsfile if SCM is the monorepo
#    Save → Build Now
```

| Document | Link |
|----------|------|
| Guide | [../docs/guides/POC-4-Guide-CICD.md](../docs/guides/POC-4-Guide-CICD.md) ([PDF](../docs/guides/POC-4-Guide-CICD.pdf)) |
| Runbook | [../docs/runbooks/POC-4-Runbook-CICD.md](../docs/runbooks/POC-4-Runbook-CICD.md) ([PDF](../docs/runbooks/POC-4-Runbook-CICD.pdf)) |

## Step-by-step

Follow the guide for stage-by-stage theory, then the runbook for registry setup, Pipeline job creation, release push, and rollback demos. Modules under [docs/](docs/) (`01-architecture.md` … `08-github-actions-and-secrets.md`).

## Validation

Successful pipeline run shows coverage gate passed, image pushed to `localhost:5000`, app healthy on `:8000`, and rollback demo when `SIMULATE_BAD_RELEASE=true` (see runbook).

```bash
cd app && pip install -r requirements-dev.txt && pytest -v
```

## Troubleshooting

- Guide PDF § health checks & rollback; [docs/06-health-checks-failure-rollback.md](docs/06-health-checks-failure-rollback.md)
- Wrong working directory in Jenkins when using monorepo SCM — add `dir('04-cicd-poc')`
- Registry not reachable from Jenkins agent — confirm `infra/docker-compose.registry.yml` and network


## Markdown modules

All learning notes for this POC also appear in the series hub: [../docs/modules/04-cicd/](../docs/modules/04-cicd/) — full index: [../docs/README.md](../docs/README.md).

## Next

Series complete. Review interview questions in the POC 4 guide, revisit weak areas in POCs 1–3, or extend Part B (GitHub Actions, Kubernetes deploy).

**Previous:** [03-jenkins-poc](../03-jenkins-poc/README.md) · **Next:** — · [Series home](../README.md)