# ⚙️ DevOps Hands-On POC

> **Repo 2 of 4** in a practical learning journey from Docker basics to a complete automated CI/CD workflow.
> Learn how development and operations work together – by doing it. Local-only, free tools.

```mermaid
flowchart LR
    A[App Development] --> B[Dockerization] --> C["⚙️ DevOps Practices<br/><b>THIS REPO</b>"] --> D[Jenkins + GitHub] --> E[Automated CI/CD] --> F[Deployment] --> G[Monitoring]
    style C fill:#f39c12,color:#fff
```

| # | Repository | Focus |
|---|---|---|
| 1 | docker-hands-on-poc | Images, containers, volumes, networks, Compose, registries |
| **2** | **devops-hands-on-poc** (you are here) | Git workflows, environments, config, IaC, monitoring, troubleshooting, Kubernetes |
| 3 | jenkins-github-integration-poc | Jenkins, webhooks, PR builds, Jenkinsfile |
| 4 | end-to-end-cicd-pipeline-poc | Push → test → image → registry → deploy → health check → rollback |

---

## 🎯 Learning objectives
1. Explain the DevOps lifecycle, CALMS and DORA metrics, and map each phase to real files.
2. Work with Git like a team: branching strategies, PRs, conflicts, tags, safe undo.
3. Automate build → test → deploy → verify with "build once, deploy many".
4. Run **dev, QA and prod** from one image using environment-based configuration, secrets and feature flags.
5. Manage infrastructure as code with Terraform (locally, no cloud).
6. Monitor with Prometheus + Grafana, use alerts, and trace requests through JSON logs.
7. Troubleshoot realistic incidents and write a blameless post-mortem.
8. Deploy to Kubernetes: clusters, nodes, Pods, Deployments, Services, probes, scaling, rollback.

## 🧩 The sample application – "Task Tracker" API
[`app/`](app) is a Flask API designed for operations practice:

| Feature | Endpoint / file | Used in |
|---|---|---|
| Env-based config with fail-fast validation | [`config.py`](app/config.py) | Module 04 |
| Feature flag | `FEATURE_NEW_GREETING` → `GET /` | Module 04 |
| Liveness / readiness | `GET /health`, `GET /ready` | Modules 03, 07, 08 |
| Prometheus metrics (RED) | `GET /metrics` – [`metrics.py`](app/metrics.py) | Module 06 |
| JSON logs with request IDs | [`logging_config.py`](app/logging_config.py), header `X-Request-ID` | Modules 06, 07 |
| Business API | `GET/POST /api/tasks` | all |
| Failure simulation (non-prod only) | `/api/simulate/error`, `/slow`, `/not-ready` | Module 07 |

## 🗺️ Modules (in order)
| # | Module | Hands-on |
|---|---|---|
| 00 | [Requirements & cost](docs/00-requirements.md) | Check your machine first |
| 01 | [DevOps fundamentals & lifecycle](docs/01-devops-fundamentals.md) | One change from developer to operations |
| 02 | [Git & GitHub workflows, branching](docs/02-git-github-workflows.md) | Feature branch, PR, conflict, release tag |
| 03 | [Build & deployment automation](docs/03-build-and-deploy-automation.md) | `build.sh`, `deploy.sh`, smoke tests, GitHub Actions CI |
| 04 | [Environments & configuration management](docs/04-environments-and-configuration.md) | dev/qa/prod side by side, fail-fast prod config |
| 05 | [Infrastructure as Code](docs/05-infrastructure-as-code.md) | Terraform plan/apply/drift/destroy |
| 06 | [Monitoring & logging](docs/06-monitoring-and-logging.md) | Prometheus, Grafana dashboard, alerts, log tracing |
| 07 | [Application troubleshooting](docs/07-application-troubleshooting.md) | Six incident drills + post-mortem |
| 08 | [Kubernetes fundamentals](docs/08-kubernetes-fundamentals.md) | Pods, Deployments, Services, probes, scaling, rollback |

---

## ⚡ Quick start (Git Bash / Linux / macOS)
```bash
git clone https://github.com/Sunil994923/devops-hands-on-poc.git
cd devops-hands-on-poc

./scripts/build.sh            # lint + tests inside the Docker build -> devops-poc-app:1.0.0-<sha>
./scripts/deploy.sh dev       # http://localhost:8001
./scripts/deploy.sh qa        # http://localhost:8002 - same image, different config
./scripts/status.sh

docker compose -f monitoring/docker-compose.monitoring.yml up -d
#   Prometheus http://localhost:9090   Grafana http://localhost:3000
```
**Expected:**
```
==> Smoke testing http://localhost:8001
  PASS  /health -> 200
  PASS  /ready -> 200
  PASS  /api/tasks -> 200
  PASS  /metrics -> 200
==> Smoke test PASSED
```
Run unit tests without Docker: `cd app && pip install -r requirements-dev.txt && python -m pytest -v`

## 🏗️ Architecture
```mermaid
flowchart LR
    DEV["Developer"] -->|"branch + PR"| GH[("GitHub")] -->|push| CI["GitHub Actions CI"]
    CI -->|"green main"| B["build.sh<br/>image 1.0.0-sha"]
    B --> E1["dev :8001"] & E2["qa :8002"] & E3["prod :8003"]
    B --> K["Kubernetes<br/>k8s/overlays/*"]
    E1 & E2 & E3 -->|/metrics| P["Prometheus"] --> G["Grafana"]
    P -. alerts .-> DEV
```
Details and more diagrams: [docs/architecture.md](docs/architecture.md)

## 📁 Structure
```
.github/workflows/ci.yml   GitHub Actions CI          k8s/base + k8s/overlays/{dev,qa,prod}   Kustomize
app/                       Flask app, tests, Dockerfile  monitoring/                          Prometheus + Grafana
environments/*.env.example per-environment config     infra/terraform/                        IaC (Docker provider)
docker-compose.yml         one file, 3 environments   scripts/                                build, deploy, smoke test, status
docs/                      modules 00-08, architecture, troubleshooting, interview questions
```

## 🔐 Security practices
- Real `environments/*.env`, `monitoring/.env`, `terraform.tfvars`, Terraform state and kubeconfigs are **git-ignored**; only `*.example` files are committed.
- Prod refuses to start without a real `SECRET_KEY`; the API never returns secret values.
- Kubernetes: non-root containers, resource limits, Secrets created with `kubectl` (never in Git).
- CI token has `contents: read` only. In later repos credentials live in **Jenkins Credentials / GitHub Secrets**.

## 💰 Cost
All local and free. The only GitHub feature used is **Actions on the free plan** (2,000 min/month for private repos; this CI uses ~2 min/run). No cloud resources. See [docs/00-requirements.md](docs/00-requirements.md).

## 🛠️ Troubleshooting & interview prep
- [docs/07-application-troubleshooting.md](docs/07-application-troubleshooting.md) – incident drills
- [docs/troubleshooting.md](docs/troubleshooting.md) – tooling problems
- [docs/interview-questions.md](docs/interview-questions.md) – 36 questions with answers

## ➡️ Next step
**Repo 3 – `jenkins-github-integration-poc`**: run Jenkins locally and trigger pipelines automatically from GitHub pushes and pull requests.
