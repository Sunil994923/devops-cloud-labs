# POC 3 — Jenkins & Git

> **POC 3 of 4** · Jenkins in Docker, local Git server + post-receive hook, six-job Freestyle chain, declarative pipelines. **GitHub webhooks and PR builds are optional Part B** — Part A uses Freestyle jobs and local Git only.

**Previous:** [02-devops-poc](../02-devops-poc/README.md) · **Next:** [04-cicd-poc](../04-cicd-poc/README.md) · [Series home](../README.md)

## Overview

Install Jenkins locally, connect it to a bare Git repository on disk, and make each `git push` drive lint, test, coverage, docs, image build, deploy, and verify for a Flask calculator API. **POC 4 runs on this Jenkins instance** — keep the compose stack up at `http://localhost:8080` when you move to the capstone.

## Project scope

- Jenkins LTS image (`jenkins/`) with plugins as code, Docker CLI, kubectl
- **Part A (default):** `scripts/create-local-repo.sh` → `../git-server/<name>.git` + post-receive → `notifyCommit`
- **Freestyle chain** in `freestyle-jobs/`: validate → unit tests → coverage → docs → image → deploy+verify
- Declarative `Jenkinsfile` and progressive examples in `pipelines/`
- Deploy: `scripts/deploy_local.sh`, `scripts/health_check.sh` (app on `:5001`)
- **Part B (optional):** GitHub PAT, webhook/smee, Multibranch PR builds — see `docs/04`–`06`

## Prerequisites

- POC 1 completed; POC 2 recommended
- Docker Desktop and Git Bash
- Lab folders: `C:\Sunil\devops-labs\03-jenkins-poc` and shared `C:\Sunil\devops-labs\git-server`

## Quick start

### Part A — local Git (default)

```bash
cd C:/Sunil/devops-labs/03-jenkins-poc
cp .env.example .env
docker compose up -d --build
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
# Browser: http://localhost:8080 — unlock, install suggested plugins, create admin

bash scripts/create-local-repo.sh jenkins-poc
git remote add local ../git-server/jenkins-poc.git
git push -u local main
```

Create the six Freestyle jobs from `freestyle-jobs/` (field values in the guide/runbook). After a successful chain:

```bash
curl http://localhost:5001/
```

### Part B — GitHub (optional)

Follow [docs/04-github-credentials.md](docs/04-github-credentials.md), [docs/05-webhooks-auto-trigger.md](docs/05-webhooks-auto-trigger.md), and [docs/06-pull-request-builds.md](docs/06-pull-request-builds.md). Not required for POC 4’s local path.

| Document | Link |
|----------|------|
| Guide | [../docs/guides/POC-3-Guide-Jenkins.md](../docs/guides/POC-3-Guide-Jenkins.md) ([PDF](../docs/guides/POC-3-Guide-Jenkins.pdf)) |
| Runbook | [../docs/runbooks/POC-3-Runbook-Jenkins.md](../docs/runbooks/POC-3-Runbook-Jenkins.md) ([PDF](../docs/runbooks/POC-3-Runbook-Jenkins.pdf)) |

## Step-by-step

Use the guide for architecture and job configuration, then the runbook for exact clicks and shell commands. Modules: [docs/01-installation-and-setup.md](docs/01-installation-and-setup.md) through [docs/09-build-history-logs-troubleshooting.md](docs/09-build-history-logs-troubleshooting.md).

## Validation

- All six Freestyle jobs green after a push to `local`
- `curl http://localhost:5001/` returns the deployed JSON
- Build history and console output match runbook screenshots

## Troubleshooting

- [docs/09-build-history-logs-troubleshooting.md](docs/09-build-history-logs-troubleshooting.md)
- Guide PDF § Jenkins agents, credentials, and hook URL (`notifyCommit`)
- Confirm Jenkins container can reach `file://` or mounted bare repo path


## Markdown modules

All learning notes for this POC also appear in the series hub: [../docs/modules/03-jenkins/](../docs/modules/03-jenkins/) — full index: [../docs/README.md](../docs/README.md).

## Next

**POC 4 depends on this Jenkins.** Continue with [04-cicd-poc](../04-cicd-poc/README.md) while Jenkins from this POC stays running.

**Previous:** [02-devops-poc](../02-devops-poc/README.md) · **Next:** [04-cicd-poc](../04-cicd-poc/README.md) · [Series home](../README.md)