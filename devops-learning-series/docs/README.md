# Documentation index

Everything you need to learn and reproduce the series lives in this `docs/` tree **and** in each POC folder. Use this page as the map.

**Monorepo:** [Sunil994923/devops-learning-series](https://github.com/Sunil994923/devops-learning-series)

---

## 1. Start with these PDFs

| Document | Path | What it is |
|----------|------|------------|
| **Complete Implementation Guide** | [00-Complete-Implementation-Guide.pdf](00-Complete-Implementation-Guide.pdf) | Full series how-to: setup, every POC, validation, troubleshooting |
| Short index | [00-Start-Here.pdf](00-Start-Here.pdf) | Learning-path overview (2–3 pages) |

### Guides (theory + every file explained)

| POC | Guide PDF |
|-----|-----------|
| 1 Docker | [guides/POC-1-Guide-Docker.pdf](guides/POC-1-Guide-Docker.pdf) |
| 2 DevOps | [guides/POC-2-Guide-DevOps.pdf](guides/POC-2-Guide-DevOps.pdf) |
| 3 Jenkins | [guides/POC-3-Guide-Jenkins.pdf](guides/POC-3-Guide-Jenkins.pdf) |
| 4 CI/CD | [guides/POC-4-Guide-CICD.pdf](guides/POC-4-Guide-CICD.pdf) |

### Runbooks (step-by-step execution)

| POC | Runbook PDF |
|-----|-------------|
| 1 Docker | [runbooks/POC-1-Runbook-Docker.pdf](runbooks/POC-1-Runbook-Docker.pdf) |
| 2 DevOps | [runbooks/POC-2-Runbook-DevOps.pdf](runbooks/POC-2-Runbook-DevOps.pdf) |
| 3 Jenkins | [runbooks/POC-3-Runbook-Jenkins.pdf](runbooks/POC-3-Runbook-Jenkins.pdf) |
| 4 CI/CD | [runbooks/POC-4-Runbook-CICD.pdf](runbooks/POC-4-Runbook-CICD.pdf) |

---

## 2. Module notes (Markdown) — all four POCs

These are the same learning notes that lived under each standalone repo’s `docs/` folder.  
They are mirrored here under `docs/modules/` for easy browsing, and still kept next to the code under `NN-*-poc/docs/`.

### POC 1 — Docker · [code](../01-docker-poc/) · [modules/01-docker](modules/01-docker/)

| File | Topic |
|------|--------|
| [requirements.md](modules/01-docker/requirements.md) | Requirements |
| [architecture.md](modules/01-docker/architecture.md) | Architecture |
| [troubleshooting.md](modules/01-docker/troubleshooting.md) | Troubleshooting |
| [interview-questions.md](modules/01-docker/interview-questions.md) | Interview questions |
| Labs | [01-docker-poc/labs/](../01-docker-poc/labs/) |

### POC 2 — DevOps · [code](../02-devops-poc/) · [modules/02-devops](modules/02-devops/)

| File | Topic |
|------|--------|
| [00-requirements.md](modules/02-devops/00-requirements.md) | Requirements |
| [01-devops-fundamentals.md](modules/02-devops/01-devops-fundamentals.md) | DevOps fundamentals |
| [02-git-github-workflows.md](modules/02-devops/02-git-github-workflows.md) | Git workflows (local + optional GitHub) |
| [03-build-and-deploy-automation.md](modules/02-devops/03-build-and-deploy-automation.md) | Build & deploy |
| [04-environments-and-configuration.md](modules/02-devops/04-environments-and-configuration.md) | Environments & config |
| [05-infrastructure-as-code.md](modules/02-devops/05-infrastructure-as-code.md) | Terraform / IaC |
| [06-monitoring-and-logging.md](modules/02-devops/06-monitoring-and-logging.md) | Monitoring & logging |
| [07-application-troubleshooting.md](modules/02-devops/07-application-troubleshooting.md) | Troubleshooting drills |
| [08-kubernetes-fundamentals.md](modules/02-devops/08-kubernetes-fundamentals.md) | Kubernetes |
| [architecture.md](modules/02-devops/architecture.md) | Architecture |
| [troubleshooting.md](modules/02-devops/troubleshooting.md) | Troubleshooting |
| [interview-questions.md](modules/02-devops/interview-questions.md) | Interview questions |

### POC 3 — Jenkins · [code](../03-jenkins-poc/) · [modules/03-jenkins](modules/03-jenkins/)

| File | Topic |
|------|--------|
| [00-requirements.md](modules/03-jenkins/00-requirements.md) | Requirements |
| [01-installation-and-setup.md](modules/03-jenkins/01-installation-and-setup.md) | Install Jenkins |
| [02-architecture-and-components.md](modules/03-jenkins/02-architecture-and-components.md) | Architecture |
| [03-jobs-agents-triggers.md](modules/03-jenkins/03-jobs-agents-triggers.md) | Jobs, agents, triggers |
| [04-github-credentials.md](modules/03-jenkins/04-github-credentials.md) | Credentials (Part B) |
| [05-webhooks-auto-trigger.md](modules/03-jenkins/05-webhooks-auto-trigger.md) | Webhooks (Part B) |
| [06-pull-request-builds.md](modules/03-jenkins/06-pull-request-builds.md) | PR builds (Part B) |
| [07-jenkinsfile-explained.md](modules/03-jenkins/07-jenkinsfile-explained.md) | Jenkinsfile |
| [08-build-test-deploy.md](modules/03-jenkins/08-build-test-deploy.md) | Build / test / deploy |
| [09-build-history-logs-troubleshooting.md](modules/03-jenkins/09-build-history-logs-troubleshooting.md) | Logs & troubleshooting |
| [interview-questions.md](modules/03-jenkins/interview-questions.md) | Interview questions |

### POC 4 — End-to-end CI/CD · [code](../04-cicd-poc/) · [modules/04-cicd](modules/04-cicd/)

| File | Topic |
|------|--------|
| [00-requirements.md](modules/04-cicd/00-requirements.md) | Requirements |
| [01-architecture.md](modules/04-cicd/01-architecture.md) | Architecture (four-POC flow) |
| [02-setup.md](modules/04-cicd/02-setup.md) | Setup (registry, Jenkins job, local Git) |
| [03-pipeline-stages.md](modules/04-cicd/03-pipeline-stages.md) | Twelve pipeline stages |
| [04-registry-and-tagging.md](modules/04-cicd/04-registry-and-tagging.md) | Registry & tagging |
| [05-deployment-docker-and-kubernetes.md](modules/04-cicd/05-deployment-docker-and-kubernetes.md) | Deploy Docker / Kubernetes |
| [06-health-checks-failure-rollback.md](modules/04-cicd/06-health-checks-failure-rollback.md) | Health, failure, rollback |
| [07-monitoring.md](modules/04-cicd/07-monitoring.md) | Monitoring |
| [08-github-actions-and-secrets.md](modules/04-cicd/08-github-actions-and-secrets.md) | Optional GitHub Actions |
| [troubleshooting.md](modules/04-cicd/troubleshooting.md) | Troubleshooting |
| [interview-questions.md](modules/04-cicd/interview-questions.md) | Interview questions |

---

## 3. Where the same files also live (next to code)

| POC | Path in monorepo |
|-----|------------------|
| 1 | [../01-docker-poc/docs/](../01-docker-poc/docs/) |
| 2 | [../02-devops-poc/docs/](../02-devops-poc/docs/) |
| 3 | [../03-jenkins-poc/docs/](../03-jenkins-poc/docs/) |
| 4 | [../04-cicd-poc/docs/](../04-cicd-poc/docs/) |

When you copy a POC to `C:\Sunil\devops-labs\`, those `docs/` folders go with it.

---

## 4. Suggested reading order

1. [00-Complete-Implementation-Guide.pdf](00-Complete-Implementation-Guide.pdf)  
2. For each POC 1→4: **Guide PDF** → **module markdown** (as needed) → **Runbook PDF** → run the lab  
3. Keep [03-jenkins-poc](../03-jenkins-poc/) Jenkins up while doing POC 4  

PDFs under `guides/` and `runbooks/` are the renamed series copies of the old per-repo PDFs (e.g. former `POC-4-End-to-End-CICD-Pipeline.pdf` → `guides/POC-4-Guide-CICD.pdf`).
