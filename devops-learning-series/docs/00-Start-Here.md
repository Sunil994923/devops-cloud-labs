# Start here · DevOps learning series

> Four local, free hands-on POCs: Docker → DevOps practices → Jenkins → end-to-end CI/CD. Each POC has a theory guide, a step-by-step runbook, and working code in this repository.

**Series:** DEVOPS LEARNING SERIES · INDEX

- **Repository:** [devops-learning-series](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series) (private)
- **Mode:** Fully local on your Windows laptop. No cloud account. Free tools only.
- **Labs folder:** `C:\Sunil\devops-labs\` — copy a POC folder here to work; do **not** run `git init` inside this monorepo for the labs.
- **Time:** POC 1 ≈ 5–6 h · POC 2 ≈ 7–9 h · POC 3 ≈ 5–7 h · POC 4 ≈ 5–6 h


## Related documents

- **First guide: POC 1 Docker:** [guides/POC-1-Guide-Docker.md](guides/POC-1-Guide-Docker.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/guides/POC-1-Guide-Docker.md)
- **Monorepo root:** [../](../) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series)

## Contents

- [What you will learn](#what-you-will-learn)
- [How to use the series](#how-to-use-the-series)
- [Documents and code](#documents-and-code)
- [Prerequisites](#prerequisites)
- [Monorepo layout](#monorepo-layout)
- [Optional: Jenkins Script Path in this monorepo](#optional-jenkins-script-path-in-this-monorepo)


# What you will learn

This series takes you from container basics to a push-triggered CI/CD pipeline with automatic rollback. Everything runs on Docker Desktop and Git Bash. GitHub webhooks and Docker Hub are optional Part B.

```text
Diagram (nodes):
  [d] 1 Docker
  [v] 2 DevOps
  [j] 3 Jenkins
  [c] 4 CI/CD
Edges:
  d -> v
  v -> j
  j -> c
```
*Learning path: complete each POC before the next.*


# How to use the series

New to the series? Open the consolidated walkthrough first: [00-Complete-Implementation-Guide.md](00-Complete-Implementation-Guide.md) (GitHub: [00-Complete-Implementation-Guide.md](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/00-Complete-Implementation-Guide.md)). It covers prerequisites, every POC in order, validation, troubleshooting, and links to all Guides/Runbooks.

1. **Read the Guide** for that POC (theory, architecture, every file explained).
2. **Follow the Runbook** step by step (commands, expected results, CHECK boxes).
3. **Compare with the code** under `01-docker-poc` … `04-cicd-poc` if something differs.
4. When a runbook says to copy the project, copy from this monorepo into `C:\Sunil\devops-labs\<poc>`.

> **NOTE:** Prefer the lab copy under `devops-labs` for `git init` / local remotes. Keep this monorepo as the source of truth you pull from GitHub.


# Documents and code

| POC | Guide | Runbook | Code | You will build |
| --- | --- | --- | --- | --- |
| 1 Docker | [POC-1-Guide-Docker.md](guides/POC-1-Guide-Docker.md) | [POC-1-Runbook-Docker.md](runbooks/POC-1-Runbook-Docker.md) | [01-docker-poc](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/01-docker-poc) | Images, Compose, registry, deploy + rollback |
| 2 DevOps | [POC-2-Guide-DevOps.md](guides/POC-2-Guide-DevOps.md) | [POC-2-Runbook-DevOps.md](runbooks/POC-2-Runbook-DevOps.md) | [02-devops-poc](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/02-devops-poc) | Local Git + CI gate, env config, Terraform, monitoring, K8s manifests |
| 3 Jenkins | [POC-3-Guide-Jenkins.md](guides/POC-3-Guide-Jenkins.md) | [POC-3-Runbook-Jenkins.md](runbooks/POC-3-Runbook-Jenkins.md) | [03-jenkins-poc](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/03-jenkins-poc) | Jenkins in Docker, Freestyle chain, local push hook (GitHub optional) |
| 4 CI/CD | [POC-4-Guide-CICD.md](guides/POC-4-Guide-CICD.md) | [POC-4-Runbook-CICD.md](runbooks/POC-4-Runbook-CICD.md) | [04-cicd-poc](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/04-cicd-poc) | 12-stage pipeline, registry, health checks, auto + manual rollback |

GitHub fallback for this index: [00-Start-Here.md](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/00-Start-Here.md).


# Prerequisites

- Windows 10/11 with Docker Desktop (WSL 2) and Git for Windows / Git Bash
- Export `MSYS_NO_PATHCONV=1` in Git Bash before path-heavy commands
- No prior Docker/Jenkins required for POC 1; each later POC assumes the previous one
- POC 4 needs Jenkins from POC 3 still running on http://localhost:8080


# Monorepo layout

```
devops-learning-series/
├── docs/00-Start-Here.md           ← you are here
├── docs/guides/POC-*-Guide-*.md
├── docs/runbooks/POC-*-Runbook-*.md
├── 01-docker-poc/ … 04-cicd-poc/   ← working code
└── tools/pdf-generator/            ← export_md.py / optional PDF build
```


# Optional: Jenkins Script Path in this monorepo

The learning path copies each POC to `devops-labs` so Script Path stays `Jenkinsfile`. If you point Jenkins at this monorepo instead, use Script Path `devops-learning-series/04-cicd-poc/Jenkinsfile` (and wrap pipeline work in `dir('devops-learning-series/04-cicd-poc')`), or the equivalent for POC 3.

> **CHECK:** Start with [POC 1 Guide](guides/POC-1-Guide-Docker.md) then [POC 1 Runbook](runbooks/POC-1-Runbook-Docker.md).
