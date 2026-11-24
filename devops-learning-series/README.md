# DevOps Learning Series

Four hands-on proof-of-concepts in one monorepo: Docker → DevOps practices → Jenkins → end-to-end CI/CD. Everything runs **fully local** with **free tools**; cloud accounts are not required for the core path. **Part B** modules (GitHub webhooks, Docker Hub, etc.) are optional.

| Item | Details |
|------|---------|
| Remote | [github.com/Sunil994923/devops-learning-series](https://github.com/Sunil994923/devops-learning-series) (private) |
| Lab workspace | Copy each POC to `C:\Sunil\devops-labs\` — **do not** run `git init` inside the monorepo clone for hands-on labs |

## Start here

1. **Beginners — start with the consolidated guide:** [docs/00-Complete-Implementation-Guide.pdf](docs/00-Complete-Implementation-Guide.pdf)  
   (clone → local setup → every POC step-by-step → validation → troubleshooting → links to all Guides/Runbooks).
2. Optional short map: [docs/00-Start-Here.pdf](docs/00-Start-Here.pdf).
3. Work through POCs **1 → 4** in order (POC 4 needs Jenkins from POC 3).

## Learning path

| # | POC folder | Focus | Guide | Runbook |
|---|------------|-------|-------|---------|
| 1 | [01-docker-poc](01-docker-poc/README.md) | Images, containers, Compose, registries, deploy + rollback | [POC-1-Guide-Docker.pdf](docs/guides/POC-1-Guide-Docker.pdf) | [POC-1-Runbook-Docker.pdf](docs/runbooks/POC-1-Runbook-Docker.pdf) |
| 2 | [02-devops-poc](02-devops-poc/README.md) | Git workflows, environments, Terraform, monitoring, Kubernetes | [POC-2-Guide-DevOps.pdf](docs/guides/POC-2-Guide-DevOps.pdf) | [POC-2-Runbook-DevOps.pdf](docs/runbooks/POC-2-Runbook-DevOps.pdf) |
| 3 | [03-jenkins-poc](03-jenkins-poc/README.md) | Jenkins, local Git server, Freestyle chain (GitHub optional Part B) | [POC-3-Guide-Jenkins.pdf](docs/guides/POC-3-Guide-Jenkins.pdf) | [POC-3-Runbook-Jenkins.pdf](docs/runbooks/POC-3-Runbook-Jenkins.pdf) |
| 4 | [04-cicd-poc](04-cicd-poc/README.md) | 12-stage pipeline on Jenkins from POC 3 | [POC-4-Guide-CICD.pdf](docs/guides/POC-4-Guide-CICD.pdf) | [POC-4-Runbook-CICD.pdf](docs/runbooks/POC-4-Runbook-CICD.pdf) |

PDFs are generated offline with [tools/pdf-generator](tools/pdf-generator/); commit or copy them into `docs/` when you build the series locally.

## Quick start

```powershell
# 1) Clone the monorepo (read-only reference + PDFs)
git clone https://github.com/Sunil994923/devops-learning-series.git
cd devops-learning-series

# 2) Copy the POC you are working on into your lab folder (preferred for learning)
mkdir C:\Sunil\devops-labs -Force
Copy-Item -Recurse .\01-docker-poc C:\Sunil\devops-labs\01-docker-poc
# Repeat for 02-, 03-, 04- as you progress

# 3) In the copy under devops-labs: open the guide PDF, then the runbook PDF, and follow in order
cd C:\Sunil\devops-labs\01-docker-poc
```

**Important:** Hands-on Git remotes, Jenkins local repos, and deploy scripts assume a **standalone copy** under `C:\Sunil\devops-labs\<poc-name>\`, not a nested folder inside the monorepo. The monorepo stays your upstream; labs get their own working tree.

## Where do I find…?

| Topic | Location |
|-------|----------|
| Full series how-to | [docs/00-Complete-Implementation-Guide.pdf](docs/00-Complete-Implementation-Guide.pdf) |
| Setup & prerequisites | Complete guide §2; each POC **guide PDF**; `NN-*-poc/docs/` where present |
| Step-by-step commands | Complete guide §6–9; each POC **runbook PDF** under [docs/runbooks/](docs/runbooks/) |
| Troubleshooting | Guide PDF troubleshooting sections; `NN-*-poc/docs/troubleshooting.md` or module 09 (Jenkins) |
| Interview questions | Guide PDFs; `01-docker-poc/docs/interview-questions.md`, `02-devops-poc/docs/`, POC 4 guide modules |
| Jenkins for POC 4 | Run POC 3 first — [03-jenkins-poc](03-jenkins-poc/README.md); keep that stack on `http://localhost:8080` while doing POC 4 |

## Repository layout

```text
devops-learning-series/
├── 01-docker-poc/ … 04-cicd-poc/   # Four POC projects
├── docs/
│   ├── 00-Complete-Implementation-Guide.pdf   ← consolidated how-to (start here)
│   ├── 00-Start-Here.pdf                      ← short learning-path index
│   ├── guides/                     # POC-N-Guide-*.pdf
│   └── runbooks/                   # POC-N-Runbook-*.pdf
└── tools/pdf-generator/            # Build PDFs from content + captures
```

## CI (optional)

Root [`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs **pytest** per POC on path changes when you push this monorepo to GitHub. No secrets required.

## License & cost

Free-tier tooling only for the default path (Docker Desktop, local Git, local registry). Optional Part B steps may use GitHub or Docker Hub with free accounts you control.