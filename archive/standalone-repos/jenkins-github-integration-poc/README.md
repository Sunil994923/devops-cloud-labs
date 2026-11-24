# Jenkins & Git Integration POC

> **Repo 3 of 4** · Jenkins as code, a local Git server whose post-receive hook triggers Jenkins, Freestyle job chain, Jenkinsfile, credentials and agents. **GitHub webhooks / PR builds are optional Part B.**
> Fully local · free tools only · no cloud account required for Part A.

**Previous:** [devops-hands-on-poc](https://github.com/Sunil994923/devops-hands-on-poc) · **Next:** [end-to-end-cicd-pipeline-poc](https://github.com/Sunil994923/end-to-end-cicd-pipeline-poc)

## Learning path

| # | Repository | Focus |
|---|---|---|
| 1 | [docker-hands-on-poc](https://github.com/Sunil994923/docker-hands-on-poc) | Images, containers, volumes, networks, Compose, registries |
| 2 | [devops-hands-on-poc](https://github.com/Sunil994923/devops-hands-on-poc) | Git, environments, IaC, monitoring, Kubernetes |
| **3** | **[jenkins-github-integration-poc](https://github.com/Sunil994923/jenkins-github-integration-poc)** (you are here) | Jenkins + local Git (GitHub optional Part B) |
| 4 | [end-to-end-cicd-pipeline-poc](https://github.com/Sunil994923/end-to-end-cicd-pipeline-poc) | Full CI/CD — **runs on the Jenkins from this repo** |

## Overview

Install Jenkins locally in Docker, connect it to a bare Git repository on disk, and make every `git push` lint, test, build, deploy and verify a Flask calculator API. Part B (optional) swaps the local Git server for a private GitHub repo, webhooks (e.g. smee) and PR builds.

**Repo 4 depends on this Jenkins.** Keep this compose stack running when you work through [end-to-end-cicd-pipeline-poc](https://github.com/Sunil994923/end-to-end-cicd-pipeline-poc). Setup details: [docs/01-installation-and-setup.md](docs/01-installation-and-setup.md).

## Project scope

- Jenkins LTS image (`jenkins/`) with plugins as code, Python, Docker CLI, kubectl
- **Part A (default):** `scripts/create-local-repo.sh` → `../git-server/<name>.git` + post-receive → `git/notifyCommit`
- **Freestyle chain** in `freestyle-jobs/`: validate → unit tests → coverage → docs → image → deploy+verify
- Declarative `Jenkinsfile` and progressive examples in `pipelines/01..06-*.groovy`
- Deploy scripts: `scripts/deploy_local.sh`, `scripts/health_check.sh` (app on `:5001`)
- **Part B (optional):** GitHub PAT credential, webhook / smee, Multibranch PR builds — see modules 04–06

## Documents

| Document | Location | Purpose |
|---|---|---|
| Guide PDF | [`docs/POC-3-Jenkins-and-Git-Integration.pdf`](docs/POC-3-Jenkins-and-Git-Integration.pdf) | Architecture, Freestyle + Pipeline, GitHub Part B (~27 pages) |
| Runbook PDF | [`docs/Runbook-POC-3-Jenkins-Freestyle-Jobs-HandsOn.pdf`](docs/Runbook-POC-3-Jenkins-Freestyle-Jobs-HandsOn.pdf) | End-to-end Freestyle chain: install → local Git hook → six jobs → push trigger (~7 pages) |
| Local source of truth | `C:\Sunil\devops-poc-guides\` | Generator + `reference-solution\03-jenkins-poc` |

Modules: [`docs/00-requirements.md`](docs/00-requirements.md) … [`docs/09-build-history-logs-troubleshooting.md`](docs/09-build-history-logs-troubleshooting.md).

## Prerequisites

- POC 1 completed; POC 2 recommended
- Docker Desktop and Git Bash
- Working folders in the PDFs: `C:\Sunil\devops-labs\03-jenkins-poc` and `C:\Sunil\devops-labs\git-server`

## Quick start

### Part A — local Git server (default)

```bash
git clone https://github.com/Sunil994923/jenkins-github-integration-poc.git
cd jenkins-github-integration-poc
cp .env.example .env
docker compose up -d --build
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
# open http://localhost:8080 → unlock → Select plugins → None → create admin

# from a working copy (or this clone):
bash scripts/create-local-repo.sh jenkins-poc
git remote add local ../git-server/jenkins-poc.git   # adjust path if needed
git push -u local main
```

Create the six Freestyle jobs from `freestyle-jobs/` (Poll SCM on job 01 with empty schedule; each job triggers the next). Exact field values are in the guide PDF and runbook.

**Expected after a push that runs the chain:**

```bash
curl.exe http://localhost:5001/
# {"message":"Deployed by Jenkins!", ...}
```

### Part B — GitHub (optional)

Follow [docs/04-github-credentials.md](docs/04-github-credentials.md), [docs/05-webhooks-auto-trigger.md](docs/05-webhooks-auto-trigger.md) and [docs/06-pull-request-builds.md](docs/06-pull-request-builds.md) for PAT, webhook/smee and Multibranch PR builds. Not required for Repo 4’s local path.

## Step-by-step

Use the **guide PDF** in [`docs/`](docs/). Module map:

| # | Module | Notes |
|---|---|---|
| 01 | [Installation](docs/01-installation-and-setup.md) | Required for Repo 4 |
| 02 | [Architecture](docs/02-architecture-and-components.md) | |
| 03 | [Jobs, agents, triggers](docs/03-jobs-agents-triggers.md) | Freestyle chain + pipelines |
| 04–06 | Credentials, webhooks, PRs | **Part B — optional GitHub** |
| 07–09 | Jenkinsfile, deploy, troubleshooting | |

## Validation

```bash
# Jenkinsfiles lint (with Jenkins up):
# Pipeline Syntax → Declarative Directive Generator / linter, or POST pipeline-model-converter/validate
# Push to local bare repo → job 01 starts → chain deploys → curl localhost:5001
# Multibranch feature-branch build should test without deploying (Part A or B)
```

## Troubleshooting

- [docs/09-build-history-logs-troubleshooting.md](docs/09-build-history-logs-troubleshooting.md)
- Guide PDF §7

## Next

Continue with **Repo 4**: [end-to-end-cicd-pipeline-poc](https://github.com/Sunil994923/end-to-end-cicd-pipeline-poc). Leave **this** Jenkins running (`http://localhost:8080`); Repo 4’s pipeline job is created on it.

**Previous:** [devops-hands-on-poc](https://github.com/Sunil994923/devops-hands-on-poc) · **Next:** [end-to-end-cicd-pipeline-poc](https://github.com/Sunil994923/end-to-end-cicd-pipeline-poc)
