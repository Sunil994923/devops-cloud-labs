# DevOps Learning Series

Four hands-on proof-of-concepts in one monorepo: Docker → DevOps practices → Jenkins → end-to-end CI/CD. Everything runs **fully local** with **free tools**; cloud accounts are not required for the core path. **Part B** modules (GitHub webhooks, Docker Hub, etc.) are optional.

| Item | Details |
|------|---------|
| Remote | [github.com/Sunil994923/devops-learning-series](https://github.com/Sunil994923/devops-learning-series) (private) |
| Lab workspace | Copy each POC to `C:\Sunil\devops-labs\` — **do not** run `git init` inside the monorepo clone for hands-on labs |

## Start here

1. **Documentation hub:** [docs/README.md](docs/README.md) — Markdown guides/runbooks **and** every module from all four POCs.  
2. **Beginners — consolidated how-to:** [docs/00-Complete-Implementation-Guide.md](docs/00-Complete-Implementation-Guide.md) ([PDF](docs/00-Complete-Implementation-Guide.pdf))  
3. Optional short map: [docs/00-Start-Here.md](docs/00-Start-Here.md) ([PDF](docs/00-Start-Here.pdf)).  
4. Work through POCs **1 → 4** in order (POC 4 needs Jenkins from POC 3).

## Learning path

| # | POC folder | Focus | Guide | Runbook |
|---|------------|-------|-------|---------|
| 1 | [01-docker-poc](01-docker-poc/README.md) | Images, containers, Compose, registries, deploy + rollback | [POC-1-Guide-Docker.md](docs/guides/POC-1-Guide-Docker.md) | [POC-1-Runbook-Docker.md](docs/runbooks/POC-1-Runbook-Docker.md) |
| 2 | [02-devops-poc](02-devops-poc/README.md) | Git workflows, environments, Terraform, monitoring, Kubernetes | [POC-2-Guide-DevOps.md](docs/guides/POC-2-Guide-DevOps.md) | [POC-2-Runbook-DevOps.md](docs/runbooks/POC-2-Runbook-DevOps.md) |
| 3 | [03-jenkins-poc](03-jenkins-poc/README.md) | Jenkins, local Git server, Freestyle chain (GitHub optional Part B) | [POC-3-Guide-Jenkins.md](docs/guides/POC-3-Guide-Jenkins.md) | [POC-3-Runbook-Jenkins.md](docs/runbooks/POC-3-Runbook-Jenkins.md) |
| 4 | [04-cicd-poc](04-cicd-poc/README.md) | 12-stage pipeline on Jenkins from POC 3 | [POC-4-Guide-CICD.md](docs/guides/POC-4-Guide-CICD.md) | [POC-4-Runbook-CICD.md](docs/runbooks/POC-4-Runbook-CICD.md) |

Markdown and PDF twins share the same basename under `docs/`. Regenerate with [tools/pdf-generator](tools/pdf-generator/) (`export_md.py` / `build_all.py`).

## Quick start

```powershell
# 1) Clone the monorepo (read-only reference + PDFs)
git clone https://github.com/Sunil994923/devops-learning-series.git
cd devops-learning-series

# 2) Copy the POC you are working on into your lab folder (preferred for learning)
mkdir C:\Sunil\devops-labs -Force
Copy-Item -Recurse .\01-docker-poc C:\Sunil\devops-labs\01-docker-poc
# Repeat for 02-, 03-, 04- as you progress

# 3) In the copy under devops-labs: open the guide .md, then the runbook .md, and follow in order
cd C:\Sunil\devops-labs\01-docker-poc
```

**Important:** Hands-on Git remotes, Jenkins local repos, and deploy scripts assume a **standalone copy** under `C:\Sunil\devops-labs\<poc-name>\`, not a nested folder inside the monorepo. The monorepo stays your upstream; labs get their own working tree.

## Where do I find…?

| Topic | Location |
|-------|----------|
| **All docs index** | [docs/README.md](docs/README.md) |
| Full series how-to | [docs/00-Complete-Implementation-Guide.md](docs/00-Complete-Implementation-Guide.md) |
| Markdown modules (all 4 POCs) | [docs/modules/](docs/modules/) — Docker, DevOps, Jenkins, CI/CD notes |
| Setup & prerequisites | Complete guide §2; module `00-requirements.md` / `requirements.md` under [docs/modules/](docs/modules/) |
| Step-by-step commands | Complete guide §6–9; [docs/runbooks/](docs/runbooks/) |
| Troubleshooting | [docs/modules/](docs/modules/) `troubleshooting.md` / Jenkins module 09 |
| Interview questions | [docs/modules/*/interview-questions.md](docs/modules/) |
| Jenkins for POC 4 | [03-jenkins-poc](03-jenkins-poc/README.md); keep Jenkins on `:8080` |

## Repository layout

```text
devops-learning-series/
├── 01-docker-poc/ … 04-cicd-poc/   # Code + docs/ next to each POC
├── docs/
│   ├── README.md                   ← documentation hub
│   ├── 00-Complete-Implementation-Guide.md (+ .pdf)
│   ├── 00-Start-Here.md (+ .pdf)
│   ├── guides/                     # POC-N-Guide-*.md (+ .pdf)
│   ├── runbooks/                   # POC-N-Runbook-*.md (+ .pdf)
│   └── modules/                    # All Markdown notes from all 4 POCs
│       ├── 01-docker/
│       ├── 02-devops/
│       ├── 03-jenkins/
│       └── 04-cicd/
└── tools/pdf-generator/
```

## CI (optional)

Root [`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs **pytest** per POC on path changes when you push this monorepo to GitHub. No secrets required.

## License & cost

Free-tier tooling only for the default path (Docker Desktop, local Git, local registry). Optional Part B steps may use GitHub or Docker Hub with free accounts you control.