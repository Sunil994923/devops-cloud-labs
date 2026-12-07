# POC 2 · DevOps practices, environments, monitoring and Kubernetes

> Git workflows with a local remote, a CI gate, build once / deploy many to dev, QA and prod, configuration and secrets, infrastructure as code, monitoring, troubleshooting and Kubernetes.

**Series:** DEVOPS LEARNING SERIES · POC 2 OF 4 · LOCAL HANDS-ON GUIDE

- **Working folder:** `C:\Sunil\devops-labs\02-devops-poc`  (+ `C:\Sunil\devops-labs\git-server`)
- **Prerequisites:** POC 1 completed (Docker basics); Docker Desktop and Git Bash installed
- **Mode:** Fully local. Git remote = a bare repository on your disk; Terraform runs in a container
- **Time:** About 7–9 hours across several sessions
- **Status:** Written 2026-11-24. Sections 6.1–6.6 were executed while writing this guide. The Kubernetes manifests were validated with kustomize and kubeconform; section 6.7 was not run on a live cluster.


## Related documents

- **Hands-on runbook (same POC):** [../runbooks/POC-2-Runbook-DevOps.md](../runbooks/POC-2-Runbook-DevOps.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/runbooks/POC-2-Runbook-DevOps.md)
- **Previous: POC 1:** [../guides/POC-1-Guide-Docker.md](../guides/POC-1-Guide-Docker.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/guides/POC-1-Guide-Docker.md)
- **Next: POC 3:** [../guides/POC-3-Guide-Jenkins.md](../guides/POC-3-Guide-Jenkins.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/guides/POC-3-Guide-Jenkins.md)
- **Series index:** [../00-Start-Here.md](../00-Start-Here.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/00-Start-Here.md)
- **Code folder:** [../../02-devops-poc/](../../02-devops-poc/) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/02-devops-poc)

## Contents

- [1. Introduction and objectives](#1-introduction-and-objectives)
  - [1.1 What this POC is about](#11-what-this-poc-is-about)
  - [1.2 What you will build](#12-what-you-will-build)
  - [1.3 Final demonstration](#13-final-demonstration)
  - [1.4 Learning objectives](#14-learning-objectives)
- [2. Theoretical concepts](#2-theoretical-concepts)
  - [2.1 What DevOps is (and is not)](#21-what-devops-is-and-is-not)
  - [2.2 The DevOps lifecycle](#22-the-devops-lifecycle)
  - [2.3 Git and source code management](#23-git-and-source-code-management)
  - [2.4 Continuous integration and delivery](#24-continuous-integration-and-delivery)
  - [2.5 Environments, configuration and secrets](#25-environments-configuration-and-secrets)
  - [2.6 Infrastructure as Code with Terraform](#26-infrastructure-as-code-with-terraform)
  - [2.7 Observability: metrics, logs and alerts](#27-observability-metrics-logs-and-alerts)
  - [2.8 Kubernetes fundamentals](#28-kubernetes-fundamentals)
- [3. Prerequisites and environment setup](#3-prerequisites-and-environment-setup)
  - [3.1 Hardware](#31-hardware)
  - [3.2 Software](#32-software)
  - [3.3 Create the folders](#33-create-the-folders)
  - [3.4 Ports used](#34-ports-used)
  - [3.5 Cost](#35-cost)
- [4. Architecture and workflow](#4-architecture-and-workflow)
  - [4.1 How development and operations work together here](#41-how-development-and-operations-work-together-here)
  - [4.2 Runtime topology with Docker Compose](#42-runtime-topology-with-docker-compose)
  - [4.3 Kubernetes topology](#43-kubernetes-topology)
  - [4.4 Folder structure](#44-folder-structure)
- [5. Step-by-step hands-on implementation](#5-step-by-step-hands-on-implementation)
  - [5.1 Application: configuration, logging and metrics](#51-application-configuration-logging-and-metrics)
  - [5.2 Environments and Compose](#52-environments-and-compose)
  - [5.3 Automation scripts](#53-automation-scripts)
  - [5.4 Infrastructure as code](#54-infrastructure-as-code)
  - [5.5 Monitoring](#55-monitoring)
  - [5.6 Kubernetes manifests](#56-kubernetes-manifests)
  - [5.7 Repository files](#57-repository-files)
- [6. Execution and validation](#6-execution-and-validation)
  - [6.1 Git workflow with a local remote and a CI gate](#61-git-workflow-with-a-local-remote-and-a-ci-gate)
  - [6.2 Build once, deploy many](#62-build-once-deploy-many)
  - [6.3 Environments, configuration and secrets](#63-environments-configuration-and-secrets)
  - [6.4 Infrastructure as Code with Terraform](#64-infrastructure-as-code-with-terraform)
  - [6.5 Monitoring and logging](#65-monitoring-and-logging)
  - [6.6 Troubleshooting drills](#66-troubleshooting-drills)
  - [6.7 Kubernetes](#67-kubernetes)
  - [6.8 Final validation checklist](#68-final-validation-checklist)
- [7. Troubleshooting](#7-troubleshooting)
  - [7.1 Scripts, Git and Compose](#71-scripts-git-and-compose)
  - [7.2 Terraform and monitoring](#72-terraform-and-monitoring)
  - [7.3 Kubernetes](#73-kubernetes)
- [8. Real-world use cases](#8-real-world-use-cases)
- [9. Learning outcomes](#9-learning-outcomes)
  - [9.1 Interview questions this POC prepares you for](#91-interview-questions-this-poc-prepares-you-for)


# 1. Introduction and objectives


## 1.1 What this POC is about

DevOps is how development and operations work together so that software is delivered **quickly, often and reliably**. Instead of a developer handing code to an operations team, both work through the same automated, version-controlled workflow: every change goes through Git, is built and tested automatically, is deployed with scripts, and is watched by monitoring.

In this POC you take a small *Task Tracker* API and run it through that complete workflow on your own machine. The application is designed for operations practice: it validates its configuration at startup, writes structured JSON logs with request IDs, exposes Prometheus metrics and health probes, and can simulate failures so that you can practise troubleshooting.


## 1.2 What you will build

| Area | What you build | Practice it teaches |
| --- | --- | --- |
| Source control | Local Git server (bare repo), feature branches, merges, tags | Branching strategies, code review flow |
| Continuous integration | `scripts/ci.sh` + a pre-push hook that blocks red builds | Automated quality gates |
| Build & deploy | `build.sh` (one immutable image) and `deploy.sh <env>` | Build once, deploy many |
| Environments | dev, QA and prod side by side from one Compose file | Config vs code vs secrets, feature flags |
| Infrastructure | Terraform code that provisions containers and a network | Infrastructure as Code, state, drift |
| Observability | Prometheus, alert rules, Grafana dashboard, JSON logs | Metrics, logs, alerts, tracing a request |
| Operations | Six incident drills and a post-mortem | Systematic troubleshooting |
| Kubernetes | Kustomize base + dev/QA/prod overlays | Clusters, nodes, Pods, Deployments, Services |


## 1.3 Final demonstration

One image `devops-poc-app:1.0.0-<sha>` runs in three environments with different behaviour; prod refuses to start until a real secret is configured; a push containing a failing test is rejected before it leaves your machine; Grafana shows request rate, errors and latency while Prometheus fires an alert; Terraform recreates a container that someone deleted by hand; and the same app runs on Kubernetes with self-healing and rollback.


## 1.4 Learning objectives

1. Explain the DevOps lifecycle, the CALMS principles and the four DORA metrics, and map each phase to files.
2. Use Git like a team: branches, merges, conflicts, tags, safe undo, and a remote repository.
3. Automate CI (lint, tests, image build, smoke test) and use it as a gate before code is shared.
4. Apply build once / deploy many with immutable, traceable image tags.
5. Separate code, configuration and secrets; validate configuration at startup; use feature flags.
6. Manage infrastructure with Terraform: init, plan, apply, idempotency, drift, destroy.
7. Instrument and monitor a service (RED metrics, alerts, structured logs, request IDs).
8. Troubleshoot incidents with a method, not guesses, and write a blameless post-mortem.
9. Explain and use the core Kubernetes objects: cluster, node, Pod, ReplicaSet, Deployment, Service, ConfigMap, Secret, probes, rolling updates and rollback.

> **NOTE:** POC 2 of 4. It reuses the Dockerfile patterns from POC 1; POCs 3 and 4 run the same build / test / deploy / verify ideas from Jenkins.


# 2. Theoretical concepts


## 2.1 What DevOps is (and is not)

DevOps is a **culture plus practices plus tools**. It is not a job title or a single tool. Its goal is short, safe feedback loops between writing code and running it in production.

| Before DevOps | With DevOps |
| --- | --- |
| Developers throw code over the wall to operations | One team owns a service from code to production |
| Large, risky releases every few months | Small, frequent, low-risk releases |
| Manual server setup and deploy checklists | Everything automated and versioned in Git |
| Works on my machine | The same image runs in every environment |
| Customers report outages | Monitoring and alerts detect problems first |
| Blame after incidents | Blameless post-mortems and continuous improvement |


## 2.2 The DevOps lifecycle

```text
Diagram (nodes):
  [plan] Plan / issues, priorities
  [code] Code / branch, review
  [build] Build / image
  [test] Test / lint + unit
  [release] Release / version + tag
  [deploy] Deploy / dev → qa → prod
  [operate] Operate / config, infra
  [monitor] Monitor / metrics, logs, alerts
Edges:
  plan -> code
  code -> build
  build -> test
  test -> release
  release -> deploy
  deploy -> operate
  operate -> monitor
  monitor -> plan (feedback)
```
*Figure 1. The DevOps loop: monitoring feeds the next round of planning.*

| Phase | Where in this POC |
| --- | --- |
| Plan | Issues / the PR template in `.github/` (optional), branch names |
| Code | Feature branches pushed to the local Git server (6.1) |
| Build | `scripts/build.sh`, multi-stage `app/Dockerfile` |
| Test | flake8 + pytest inside the build; `scripts/ci.sh`; pre-push hook |
| Release | `VERSION` file + image tag `1.0.0-<git sha>`; Git tags |
| Deploy | `scripts/deploy.sh dev\|qa\|prod`, `kubectl apply -k` |
| Operate | `environments/*.env`, Terraform in `infra/terraform` |
| Monitor | Prometheus, alert rules, Grafana, JSON logs (`monitoring/`) |


### CALMS and DORA

| Principle | Meaning |
| --- | --- |
| Culture | Shared ownership, blameless learning |
| Automation | If you do it twice, script it |
| Lean | Small batches, remove waiting |
| Measurement | Measure flow and stability |
| Sharing | Knowledge lives in the repository: docs, runbooks, code |

| DORA metric | Meaning | Elite level |
| --- | --- | --- |
| Deployment frequency | How often you release to production | On demand, several per day |
| Lead time for changes | Commit → running in production | Less than one day |
| Change failure rate | Share of releases causing incidents | 0–15 % |
| Time to restore service | How fast you recover | Less than one hour |


## 2.3 Git and source code management

Git records every change as a **commit**: a snapshot of the project plus author, time, message and parent commit(s), identified by a SHA hash. A **branch** is only a movable pointer to a commit, so creating one is instant. A **remote** is another copy of the repository (GitHub, GitLab, or in this POC a *bare* repository on your disk) that the team pushes to and pulls from.

```text
Diagram (nodes):
  [wd] Working directory / your files
  [idx] Staging area / index
  [local] Local repository / .git/
  [remote] Remote repository / git-server/*.git
Edges:
  wd -> idx (git add)
  idx -> local (git commit)
  local -> remote (git push)
  remote -> wd (git pull / clone)
```
*Figure 2. The three local areas of Git and the remote.*

| Strategy | How it works | Best for |
| --- | --- | --- |
| GitHub Flow (used here) | `main` always deployable; short-lived `feature/*` branches merged after review + CI | Most teams practising continuous delivery |
| Git Flow | `main`, `develop`, `feature/*`, `release/*`, `hotfix/*` | Versioned products with planned releases |
| Trunk-based | Everyone integrates into `main` at least daily, unfinished work behind feature flags | High-performing teams with strong CI |

**Merge** joins histories with a merge commit; **rebase** replays commits on a new base (rewrites hashes; never rebase shared branches). **revert** undoes a commit with a new commit (safe on shared branches); **reset** moves the branch pointer (only for unpushed work). Conventions used here: `feature/<topic>` branches, Conventional Commit messages (`feat: ...`, `fix: ...`), and SemVer tags (`v1.1.0`).


## 2.4 Continuous integration and delivery

| Term | Meaning | In this POC |
| --- | --- | --- |
| Continuous Integration (CI) | Every change is built and tested automatically | `scripts/ci.sh`, pre-push hook |
| Continuous Delivery | Every green build can be released with one command | `scripts/deploy.sh <env>` |
| Continuous Deployment | Every green build is released automatically | Jenkins pipeline in POC 4 |
| Quality gate | A check that stops the pipeline when it fails | flake8, pytest, smoke test |
| Build once, deploy many | One immutable artifact promoted through environments | Tag `1.0.0-<sha>` in dev, qa, prod |


## 2.5 Environments, configuration and secrets

Following the **12-factor app** rule, configuration lives in environment variables, not in code. The same image therefore runs in **dev** (developers, verbose logs, experimental features), **QA** (testers, production-like) and **prod** (real users, strict settings). Only the environment differs.

| Kind | Examples | Stored in |
| --- | --- | --- |
| Code | `app.py` | Git, baked into the image |
| Configuration | `LOG_LEVEL`, `MAX_TASKS`, feature flags | `environments/<env>.env`, Kubernetes ConfigMap |
| Secrets | `SECRET_KEY`, passwords, tokens | Git-ignored env files, Kubernetes Secret, a vault; never Git |

**Fail fast:** `config.py` validates the configuration at startup. A prod container with a missing or placeholder secret refuses to start, which is far better than running with a weak secret. **Feature flags** (`FEATURE_NEW_GREETING`) switch behaviour per environment without a new build.


## 2.6 Infrastructure as Code with Terraform

Infrastructure (servers, networks, containers, DNS, databases) is described in declarative files kept in Git. A tool compares the files with reality and makes the changes. Terraform's **providers** talk to APIs (AWS, Azure, or, here, the Docker Engine, so it costs nothing). Terraform records what it created in a **state** file. `plan` shows the difference between code and reality; `apply` executes it; running `apply` twice changes nothing (**idempotency**); manual changes outside Terraform are **drift**, detected by the next plan.

```text
Diagram (nodes):
  [tf] *.tf files / desired state
  [state] terraform.tfstate / what was created
  [plan] terraform plan / shows + create, ~ change, - destroy
  [apply] terraform apply / executes the plan
  [real] Real infrastructure / Docker containers + network
Edges:
  tf -> plan
  state -> plan
  plan -> apply
  apply -> real (API calls)
```
*Figure 3. Terraform compares desired state (code), recorded state and reality (refreshed before every plan), then applies the difference through the provider.*


## 2.7 Observability: metrics, logs and alerts

| Pillar | Answers | Here |
| --- | --- | --- |
| Metrics | How much? How fast? How often? | `/metrics` → Prometheus → Grafana |
| Logs | What exactly happened? | JSON lines on stdout with `request_id` |
| Traces | Where did the time go across services? | Request ID as a first step (`X-Request-ID`) |

For services, measure **RED**: **R**ate (`http_requests_total`), **E**rrors (status `5xx`), **D**uration (`http_request_duration_seconds` histogram → p95). Prometheus **pulls** (`scrapes`) `/metrics` every 10 s and evaluates **alert rules** in PromQL. A **counter** only increases, a **gauge** goes up and down, a **histogram** counts observations in buckets so percentiles can be computed.


## 2.8 Kubernetes fundamentals

Kubernetes is a **container orchestrator**. You declare the desired state (for example *three replicas of this image behind one address*) and controllers continuously make reality match it: they restart crashed containers, replace failed nodes and roll out new versions gradually.

```text
Diagram (nodes):
  [kubectl] kubectl apply -k
  [api] kube-apiserver / validates, front door
  [etcd] etcd / cluster state
  [sched] scheduler / picks a node
  [cm] controller manager / reconcile loops
  [kubelet] kubelet / runs Pods, probes
  [proxy] kube-proxy / Service routing
  [pods] Pods / containers
Edges:
  kubectl -> api (REST)
  api -> etcd
  sched -> api (watch)
  kubelet -> api (watch / report)
  kubelet -> pods
```
*Figure 4. Control plane and worker node components. kubectl talks to the API server over REST; the scheduler and kubelets watch the API server for work.*

| Object | What it is | File |
| --- | --- | --- |
| Cluster / Node | Control plane + machines that run Pods | Docker Desktop: one node `docker-desktop` |
| Namespace | Virtual cluster for isolation | `devops-dev`, `devops-qa`, `devops-prod` |
| Pod | Smallest unit: one or more containers sharing network/storage | created by the Deployment |
| ReplicaSet | Keeps N identical Pods running | created by the Deployment |
| Deployment | Declarative updates: rolling update, rollback | `k8s/base/deployment.yaml` |
| Service | Stable IP + DNS name, load-balances to **ready** Pods | `k8s/base/service.yaml` (NodePort) |
| ConfigMap / Secret | Configuration / sensitive configuration | `configmap.yaml` / created with kubectl |
| Liveness probe | Failing → container is restarted | `/health` |
| Readiness probe | Failing → Pod removed from the Service, not restarted | `/ready` |
| Kustomize | Base YAML + per-environment overlays, built into kubectl | `k8s/overlays/<env>` |

| Service type | Reachable from | Use |
| --- | --- | --- |
| ClusterIP | Inside the cluster only | Internal services |
| NodePort | `<node>:30000-32767` | Local labs (30081/30082/30083 here) |
| LoadBalancer | A cloud load balancer IP | Production in the cloud (costs money) |


# 3. Prerequisites and environment setup


## 3.1 Hardware

| Resource | Minimum | Recommended | Why |
| --- | --- | --- | --- |
| CPU | 4 cores | 6+ cores | Three environments + Prometheus + Grafana + Kubernetes |
| RAM | 8 GB | 16 GB | Docker Desktop VM ~4 GB, Kubernetes adds 1–2 GB |
| Disk | 20 GB free | 40 GB free | Images (~2 GB), Kubernetes system images (~1 GB), metrics |


## 3.2 Software

| Tool | Needed for | Install / note |
| --- | --- | --- |
| Docker Desktop + Compose v2 | All sections | From POC 1 |
| Git for Windows (Git Bash) | All sections; scripts are bash | From POC 1 |
| Terraform | 6.4 | **No install needed**: runs from the official `hashicorp/terraform:1.9` image |
| kubectl | 6.7 | Bundled with Docker Desktop (`kubectl version --client`) |
| Local Kubernetes cluster | 6.7 | Docker Desktop → Settings → Kubernetes → *Enable Kubernetes* |
| Python 3.11–3.13 | Optional | Run tests outside Docker |
| jq | Optional (6.5) | `winget install jqlang.jq` for filtering JSON logs |

```
docker version && docker compose version && git --version
kubectl version --client            # needed only for section 6.7
```


## 3.3 Create the folders

**Git Bash**

```
export MSYS_NO_PATHCONV=1                                       # see WATCH OUT below
mkdir -p /c/Sunil/devops-labs/git-server                        # your local "GitHub"
mkdir -p /c/Sunil/devops-labs/02-devops-poc
cd /c/Sunil/devops-labs/02-devops-poc
mkdir -p app/tests environments scripts infra/terraform \
  monitoring/prometheus monitoring/grafana/provisioning/datasources \
  monitoring/grafana/provisioning/dashboards monitoring/grafana/dashboards \
  k8s/base k8s/overlays/dev k8s/overlays/qa k8s/overlays/prod .github/workflows
```

> **WATCH OUT:** **Git Bash path conversion:** Git Bash rewrites arguments that start with `/` into Windows paths (`/data` becomes `C:/Program Files/Git/data`), which breaks commands such as `docker exec web cat /tmp/x`. Run `export MSYS_NO_PATHCONV=1` in every new Git Bash window (or add that line to `~/.bashrc`), and use `$(pwd -W)` instead of `$PWD` in volume mounts.


## 3.4 Ports used

| Port | Service |
| --- | --- |
| 8001 / 8002 / 8003 | App in dev / qa / prod (Compose) |
| 8099 | Throwaway container of `ci.sh` |
| 9090 / 3000 | Prometheus / Grafana |
| 9101+ | Containers created by Terraform |
| 30081 / 30082 / 30083 | App in Kubernetes dev / qa / prod (NodePort) |


## 3.5 Cost

Everything is free and local: no GitHub, no cloud, no paid tools. (Docker Desktop licensing note: see POC 1.)


# 4. Architecture and workflow


## 4.1 How development and operations work together here

```text
Diagram (nodes):
  [dev] Developer / feature branch
  [hook] pre-push hook / scripts/ci.sh
  [git] Local Git server / devops-poc.git
  [build] build.sh / image 1.0.0-<sha>
  [dev_env] dev :8001
  [qa_env] qa :8002
  [prod_env] prod :8003
  [k8s] Kubernetes / k8s/overlays
  [tf] Terraform / infra/terraform
  [prom] Prometheus / + Grafana
Edges:
  dev -> hook
  hook -> git
  git -> build
  build -> dev_env (deploy dev)
  build -> qa_env (promote)
  build -> prod_env
  build -> k8s
  prod_env -> prom
  prom -> dev (alerts / feedback)
```
*Figure 5. Developer and operations activities: push → pre-push CI gate → local Git server → merge to main → one image built → deployed to dev and promoted unchanged to qa and prod (or Kubernetes); Terraform manages infrastructure; Prometheus scrapes /metrics and alerts feed back to the developer.*


## 4.2 Runtime topology with Docker Compose

```text
Diagram (nodes):
  [d] devops-dev-app-1 / alias app-dev
  [q] devops-qa-app-1 / alias app-qa
  [p] devops-prod-app-1 / alias app-prod
  [prom] prometheus :9090 / scrape every 10 s
  [graf] grafana :3000 / dashboard
  [user] Browser / curl
Edges:
  prom -> d
  prom -> q
  prom -> p
  graf -> prom (PromQL)
  user -> d (:8001)
```
*Figure 6. Three environments and the monitoring stack share one Docker network.*


## 4.3 Kubernetes topology

```text
Diagram (nodes):
  [u] Client / localhost:3008x
  [svc_d] Service :30081
  [pod_d] Pod (1 replica)
  [cm_d] ConfigMap / DEBUG, flags on
  [svc_p] Service :30083
  [pod_p] Pods (3 replicas)
  [cm_p] ConfigMap / WARNING, flags off
  [sec] Secret / SECRET_KEY
Edges:
  u -> svc_d
  u -> svc_p
  svc_d -> pod_d
  svc_p -> pod_p
  cm_d -> pod_d
  cm_p -> pod_p
  sec -> cm_p
```
*Figure 7. One base, different overlays per namespace (qa = 2 replicas, NodePort 30082).*


## 4.4 Folder structure

**folder structure**

```
devops-labs/
├── git-server/devops-poc.git        # bare repository = your local "GitHub" (section 6.1)
└── 02-devops-poc/
    ├── app/                         # Task Tracker API: app.py config.py logging_config.py metrics.py
    │   ├── tests/                   # test_app.py test_config.py (17 tests)
    │   ├── Dockerfile               # multi-stage: lint + tests inside the build
    │   └── requirements*.txt  pytest.ini  .dockerignore
    ├── environments/                # dev / qa / prod .env.example (real .env files are git-ignored)
    ├── docker-compose.yml           # one file, three environments
    ├── scripts/                     # build, deploy, smoke_test, status, ci, install-git-hooks
    ├── infra/terraform/             # main.tf variables.tf outputs.tf terraform.tfvars.example
    ├── monitoring/                  # Prometheus, alert rules, Grafana provisioning + dashboard
    ├── k8s/base + k8s/overlays/     # Kustomize: Deployment, Service, ConfigMap; dev/qa/prod
    ├── .github/                     # optional GitHub Actions workflow + PR template (not run locally)
    ├── VERSION  .gitignore  .gitattributes
```


# 5. Step-by-step hands-on implementation

Create the following files in `C:\Sunil\devops-labs\02-devops-poc`. Save scripts, YAML and Dockerfiles with LF line endings.


## 5.1 Application: configuration, logging and metrics

`config.py` reads every setting from environment variables, converts types and validates them. In prod it requires a real `SECRET_KEY` and forbids the debug endpoints.

**02-devops-poc/app/config.py  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/app/config.py**

```
"""
Configuration management - the "12-factor app" way.

* ALL configuration comes from environment variables, so the SAME image runs
  in dev, qa and prod - only the environment changes (see environments/*.env.example).
* Configuration is VALIDATED at startup ("fail fast"): a mis-configured
  production container refuses to start instead of misbehaving later.
* Secrets (SECRET_KEY) are never logged or returned by the API.
"""

import os

VALID_ENVS = ("dev", "qa", "prod")
VALID_LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR")


class ConfigError(RuntimeError):
    """Raised when the configuration is invalid."""


def _as_bool(value: str) -> bool:
    return str(value).strip().lower() in ("1", "true", "yes", "on")


class Config:
    def __init__(self, environ=None):
        env = os.environ if environ is None else environ
        self.app_env = env.get("APP_ENV", "dev").lower()
        self.app_version = env.get("APP_VERSION", "1.0.0")
        self.log_level = env.get("LOG_LEVEL", "INFO").upper()
        self.log_format = env.get("LOG_FORMAT", "json").lower()  # json | text
        self.feature_new_greeting = _as_bool(env.get("FEATURE_NEW_GREETING", "false"))
        self.enable_debug_endpoints = _as_bool(env.get("ENABLE_DEBUG_ENDPOINTS", "false"))
        self.max_tasks = int(env.get("MAX_TASKS", "100"))
        self.secret_key = env.get("SECRET_KEY", "")

    def validate(self) -> "Config":
        errors = []
        if self.app_env not in VALID_ENVS:
            errors.append(f"APP_ENV must be one of {VALID_ENVS}, got '{self.app_env}'")
        if self.log_level not in VALID_LOG_LEVELS:
            errors.append(f"LOG_LEVEL must be one of {VALID_LOG_LEVELS}, got '{self.log_level}'")
        if self.max_tasks < 1:
            errors.append("MAX_TASKS must be >= 1")
        if self.app_env == "prod":
            if len(self.secret_key) < 16 or self.secret_key.startswith("change-me"):
                errors.append("SECRET_KEY must be set to a real value (>= 16 chars) in prod")
            if self.enable_debug_endpoints:
                errors.append("ENABLE_DEBUG_ENDPOINTS must be false in prod")
        if errors:
            raise ConfigError("Invalid configuration: " + "; ".join(errors))
        return self

    def public_dict(self) -> dict:
        """Configuration that is safe to show (no secret values)."""
        return {
            "app_env": self.app_env,
            "app_version": self.app_version,
            "log_level": self.log_level,
            "log_format": self.log_format,
            "feature_new_greeting": self.feature_new_greeting,
            "enable_debug_endpoints": self.enable_debug_endpoints,
            "max_tasks": self.max_tasks,
            "secret_key_set": bool(self.secret_key),
        }
```

`logging_config.py` writes one JSON object per log line to stdout, the format log platforms (Loki, ELK, Splunk) index best.

**02-devops-poc/app/logging_config.py  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/app/logging_config.py**

```
"""
Structured logging.

In production, logs are collected by tools (Loki, ELK, CloudWatch, Splunk) that
search and filter JSON fields much better than free text. Every request log
line carries a request_id so one request can be traced across log lines.
"""

import json
import logging
import sys
from datetime import datetime, timezone


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        # extra={...} fields passed to logger calls
        for key in ("request_id", "method", "path", "status", "duration_ms", "app_env", "version"):
            if hasattr(record, key):
                entry[key] = getattr(record, key)
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry)


def setup_logging(level: str = "INFO", fmt: str = "json") -> logging.Logger:
    handler = logging.StreamHandler(sys.stdout)  # containers log to stdout/stderr
    if fmt == "json":
        handler.setFormatter(JsonFormatter())
    else:
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)-7s %(name)s - %(message)s"))
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level)
    logging.getLogger("werkzeug").setLevel(logging.WARNING)
    return logging.getLogger("devops-poc")
```

**02-devops-poc/app/metrics.py  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/app/metrics.py**

```
"""
Prometheus metrics (the "RED" method: Rate, Errors, Duration).

Prometheus scrapes GET /metrics every few seconds and stores the numbers as
time series. Grafana then draws dashboards and Prometheus can raise alerts.
"""

from prometheus_client import Counter, Gauge, Histogram, Info

REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)
LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["endpoint"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1, 2, 5),
)
TASKS = Gauge("app_tasks_total", "Number of tasks currently stored")
APP_INFO = Info("app", "Application build information")
```


### The API

Hooks around every request measure the duration, count the request, log it with a request ID and return that ID in the `X-Request-ID` header. Failure-simulation endpoints exist only when `ENABLE_DEBUG_ENDPOINTS=true`.

**02-devops-poc/app/app.py  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/app/app.py**

```
"""
DevOps Hands-On POC - "Task Tracker" API.

Endpoints
    GET  /                       app name, version, environment
    GET  /health                 LIVENESS  - is the process alive?          (k8s livenessProbe)
    GET  /ready                  READINESS - can it take traffic right now? (k8s readinessProbe)
    GET  /metrics                Prometheus metrics
    GET  /api/config             non-secret runtime configuration
    GET  /api/tasks              list tasks
    POST /api/tasks              create a task  {"title": "..."}

Failure simulation (only when ENABLE_DEBUG_ENDPOINTS=true, never in prod)
    GET  /api/simulate/error     raises an exception -> HTTP 500 + stack trace in logs
    GET  /api/simulate/slow?seconds=2   slow response (latency investigation)
    POST /api/simulate/not-ready toggles readiness (watch k8s remove the pod from the Service)
"""

import os
import socket
import time
import uuid

from flask import Flask, g, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from werkzeug.exceptions import HTTPException

from config import Config
from logging_config import setup_logging
from metrics import APP_INFO, LATENCY, REQUESTS, TASKS


def create_app(config: Config = None) -> Flask:
    config = (config or Config()).validate()  # fail fast on bad configuration
    log = setup_logging(config.log_level, config.log_format)

    app = Flask(__name__)
    app.config["APP"] = config
    app.config["READY"] = True
    tasks = []

    APP_INFO.info({"version": config.app_version, "environment": config.app_env})

    # ------------------------------------------------------------------ hooks
    @app.before_request
    def start_timer():
        g.start = time.perf_counter()
        # Re-use the caller's request id (e.g. from a load balancer) or create one
        g.request_id = request.headers.get("X-Request-ID", uuid.uuid4().hex[:12])

    @app.after_request
    def record(response):
        duration = time.perf_counter() - g.get("start", time.perf_counter())
        endpoint = request.url_rule.rule if request.url_rule else "unknown"
        if endpoint != "/metrics":
            REQUESTS.labels(request.method, endpoint, response.status_code).inc()
            LATENCY.labels(endpoint).observe(duration)
            log.info(
                "request completed",
                extra={
                    "request_id": g.get("request_id"),
                    "method": request.method,
                    "path": request.path,
                    "status": response.status_code,
                    "duration_ms": round(duration * 1000, 2),
                },
            )
        response.headers["X-Request-ID"] = g.get("request_id", "")
        return response

    @app.errorhandler(Exception)
    def unhandled(exc):
        if isinstance(exc, HTTPException):  # 404, 405 ... are not server errors
            return exc
        log.exception("unhandled error", extra={"request_id": g.get("request_id")})
        return jsonify(error="internal server error", request_id=g.get("request_id")), 500

    # ------------------------------------------------------------- endpoints
    @app.get("/")
    def index():
        greeting = "Welcome to the NEW Task Tracker!" if config.feature_new_greeting else "Task Tracker API"
        return jsonify(
            message=greeting,
            version=config.app_version,
            environment=config.app_env,
            hostname=socket.gethostname(),
        )

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.get("/ready")
    def ready():
        if app.config["READY"]:
            return jsonify(status="ready")
        return jsonify(status="not ready"), 503

    @app.get("/metrics")
    def metrics():
        return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

    @app.get("/api/config")
    def show_config():
        return jsonify(config.public_dict())

    @app.get("/api/tasks")
    def list_tasks():
        return jsonify(tasks=tasks, count=len(tasks))

    @app.post("/api/tasks")
    def create_task():
        body = request.get_json(silent=True) or {}
        title = str(body.get("title", "")).strip()
        if not title:
            return jsonify(error='JSON body {"title": "..."} is required'), 400
        if len(tasks) >= config.max_tasks:
            log.warning("task limit reached", extra={"request_id": g.request_id})
            return jsonify(error=f"task limit ({config.max_tasks}) reached"), 409
        task = {"id": len(tasks) + 1, "title": title, "done": False}
        tasks.append(task)
        TASKS.set(len(tasks))
        return jsonify(task), 201

    # ------------------------------------------------ failure simulation
    if config.enable_debug_endpoints:

        @app.get("/api/simulate/error")
        def simulate_error():
            raise ValueError("Simulated failure for troubleshooting practice")

        @app.get("/api/simulate/slow")
        def simulate_slow():
            seconds = min(float(request.args.get("seconds", "2")), 10.0)
            time.sleep(seconds)
            return jsonify(slept_seconds=seconds)

        @app.post("/api/simulate/not-ready")
        def toggle_ready():
            app.config["READY"] = not app.config["READY"]
            log.warning("readiness toggled", extra={"request_id": g.request_id})
            return jsonify(ready=app.config["READY"])

    log.info(
        "application started",
        extra={"app_env": config.app_env, "version": config.app_version},
    )
    return app


# gunicorn entry point:  gunicorn "app:create_app()"
if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
```


### Tests and dependencies

**02-devops-poc/app/tests/test_config.py  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/app/tests/test_config.py**

```
import pytest

from config import Config, ConfigError


def test_defaults_are_valid():
    cfg = Config({}).validate()
    assert cfg.app_env == "dev"
    assert cfg.enable_debug_endpoints is False


def test_invalid_env_rejected():
    with pytest.raises(ConfigError, match="APP_ENV"):
        Config({"APP_ENV": "staging"}).validate()


def test_prod_requires_secret_key():
    with pytest.raises(ConfigError, match="SECRET_KEY"):
        Config({"APP_ENV": "prod"}).validate()


def test_prod_rejects_placeholder_secret():
    with pytest.raises(ConfigError, match="SECRET_KEY"):
        Config({"APP_ENV": "prod", "SECRET_KEY": "change-me-to-a-generated-value"}).validate()


def test_prod_forbids_debug_endpoints():
    env = {"APP_ENV": "prod", "SECRET_KEY": "x" * 32, "ENABLE_DEBUG_ENDPOINTS": "true"}
    with pytest.raises(ConfigError, match="DEBUG"):
        Config(env).validate()


def test_valid_prod_config():
    cfg = Config({"APP_ENV": "prod", "SECRET_KEY": "x" * 32}).validate()
    assert cfg.public_dict()["secret_key_set"] is True
    assert "x" * 32 not in str(cfg.public_dict())  # secret never exposed
```

**02-devops-poc/app/tests/test_app.py  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/app/tests/test_app.py**

```
import pytest

from app import create_app
from config import Config


def make_client(**env):
    base = {"APP_ENV": "dev", "LOG_FORMAT": "text"}
    base.update(env)
    app = create_app(Config(base))
    app.config["TESTING"] = True
    return app.test_client()


@pytest.fixture()
def client():
    return make_client(ENABLE_DEBUG_ENDPOINTS="true", MAX_TASKS="2")


def test_index(client):
    body = client.get("/").get_json()
    assert body["message"] == "Task Tracker API"
    assert body["environment"] == "dev"


def test_feature_flag_changes_greeting():
    body = make_client(FEATURE_NEW_GREETING="true").get("/").get_json()
    assert "NEW" in body["message"]


def test_health_and_ready(client):
    assert client.get("/health").status_code == 200
    assert client.get("/ready").status_code == 200


def test_request_id_header_propagated(client):
    resp = client.get("/health", headers={"X-Request-ID": "abc123"})
    assert resp.headers["X-Request-ID"] == "abc123"


def test_create_and_list_tasks(client):
    assert client.post("/api/tasks", json={"title": "learn k8s"}).status_code == 201
    body = client.get("/api/tasks").get_json()
    assert body["count"] == 1 and body["tasks"][0]["title"] == "learn k8s"


def test_task_validation_and_limit(client):
    assert client.post("/api/tasks", json={}).status_code == 400
    client.post("/api/tasks", json={"title": "a"})
    client.post("/api/tasks", json={"title": "b"})
    assert client.post("/api/tasks", json={"title": "c"}).status_code == 409


def test_metrics_endpoint(client):
    client.get("/")
    text = client.get("/metrics").get_data(as_text=True)
    assert "http_requests_total" in text


def test_simulated_error_returns_500(client):
    resp = client.get("/api/simulate/error")
    assert resp.status_code == 500
    assert "request_id" in resp.get_json()


def test_readiness_toggle(client):
    client.post("/api/simulate/not-ready")
    assert client.get("/ready").status_code == 503


def test_debug_endpoints_absent_by_default():
    assert make_client().get("/api/simulate/error").status_code == 404


def test_config_endpoint_hides_secret():
    body = make_client(SECRET_KEY="super-secret-value-123").get("/api/config").get_json()
    assert body["secret_key_set"] is True
    assert "super-secret-value-123" not in str(body)
```

**02-devops-poc/app/pytest.ini  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/app/pytest.ini**

```
[pytest]
pythonpath = .
testpaths = tests
```

**02-devops-poc/app/requirements.txt  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/app/requirements.txt**

```
flask==3.1.2
gunicorn==23.0.0
prometheus-client==0.23.1
```

**02-devops-poc/app/requirements-dev.txt  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/app/requirements-dev.txt**

```
-r requirements.txt
pytest==8.4.2
flake8==7.3.0
```


### Container image

Stage `test` runs flake8 and pytest; if either fails, no image is built. The runtime uses **one gunicorn worker with threads** because `prometheus_client` keeps metrics in process memory.

**02-devops-poc/app/Dockerfile  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/app/Dockerfile**

```
# Same pattern as docker-hands-on-poc Lab 08: tests run inside the build.
ARG PYTHON_VERSION=3.12

FROM python:${PYTHON_VERSION}-slim AS test
WORKDIR /src
COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt
COPY . .
RUN flake8 --max-line-length 120 . && python -m pytest -q

FROM python:${PYTHON_VERSION}-slim AS runtime
ARG APP_VERSION=1.0.0
ARG GIT_COMMIT=unknown
LABEL org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.revision="${GIT_COMMIT}" \
      org.opencontainers.image.title="devops-hands-on-poc"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 APP_VERSION=${APP_VERSION}
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 1000 appuser
COPY --from=test --chown=appuser:appuser /src/app.py /src/config.py /src/logging_config.py /src/metrics.py ./
USER appuser
EXPOSE 5000
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:5000/health', timeout=2)"
# 1 worker + threads: prometheus_client keeps metrics in process memory, so a single
# process keeps /metrics consistent (multi-process needs PROMETHEUS_MULTIPROC_DIR).
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "app:create_app()"]
```

**02-devops-poc/app/.dockerignore  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/app/.dockerignore**

```
__pycache__/
*.pyc
.pytest_cache/
.venv/
venv/
.env
*.env
Dockerfile
.dockerignore
```


## 5.2 Environments and Compose

**02-devops-poc/environments/dev.env.example  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/environments/dev.env.example**

```
# DEV - developers' playground: verbose logs, debug endpoints, new features on.
# Copy to environments/dev.env (git-ignored). scripts/deploy.sh does this for you.
APP_ENV=dev
HOST_PORT=8001
LOG_LEVEL=DEBUG
LOG_FORMAT=json
FEATURE_NEW_GREETING=true
ENABLE_DEBUG_ENDPOINTS=true
MAX_TASKS=1000
# Secrets are optional in dev. Never reuse a real secret here.
SECRET_KEY=
```

**02-devops-poc/environments/qa.env.example  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/environments/qa.env.example**

```
# QA - testers verify the release: production-like, but debug endpoints allowed
# so testers can reproduce failures.
APP_ENV=qa
HOST_PORT=8002
LOG_LEVEL=INFO
LOG_FORMAT=json
FEATURE_NEW_GREETING=true
ENABLE_DEBUG_ENDPOINTS=true
MAX_TASKS=500
SECRET_KEY=
```

**02-devops-poc/environments/prod.env.example  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/environments/prod.env.example**

```
# PROD - real users: quiet logs, no debug endpoints, feature flag OFF until approved.
# SECRET_KEY is REQUIRED - the app refuses to start without it (fail fast).
# Generate one:  python -c "import secrets; print(secrets.token_hex(32))"
APP_ENV=prod
HOST_PORT=8003
LOG_LEVEL=WARNING
LOG_FORMAT=json
FEATURE_NEW_GREETING=false
ENABLE_DEBUG_ENDPOINTS=false
MAX_TASKS=100
SECRET_KEY=change-me-to-a-generated-value
```

One Compose file serves all environments. `--env-file` fills the `${...}` placeholders, `env_file:` injects variables into the container, and `-p devops-<env>` keeps the projects apart.

**02-devops-poc/docker-compose.yml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/docker-compose.yml**

```
# One Compose file, three environments. The environment is selected at run time:
#
#   docker compose -p devops-dev  --env-file environments/dev.env  up -d
#   docker compose -p devops-qa   --env-file environments/qa.env   up -d
#   docker compose -p devops-prod --env-file environments/prod.env up -d
#
# --env-file  -> values used to fill ${...} placeholders in THIS file
# env_file:   -> variables injected INTO the container
# -p          -> project name, keeps the three environments separate
# (scripts/deploy.sh wraps these commands.)

services:
  app:
    image: devops-poc-app:${IMAGE_TAG:-latest}
    build:
      context: ./app
      args:
        APP_VERSION: ${APP_VERSION:-1.0.0}
    env_file:
      - environments/${APP_ENV:-dev}.env
    environment:
      APP_VERSION: ${APP_VERSION:-1.0.0}
    ports:
      - "${HOST_PORT:-8001}:5000"
    networks:
      devops-net:
        aliases: ["app-${APP_ENV:-dev}"]   # Prometheus scrapes app-dev / app-qa / app-prod
    restart: unless-stopped
    logging:                              # rotate container logs (avoid filling the disk)
      driver: json-file
      options: { max-size: "10m", max-file: "3" }

networks:
  devops-net:
    external: true      # shared with the monitoring stack; created by scripts/deploy.sh
```

**02-devops-poc/VERSION  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/VERSION**

```
1.0.0
```


## 5.3 Automation scripts

`build.sh` builds **one** image per commit with three tags; `deploy.sh` runs a given tag in an environment and smoke-tests it; `status.sh` shows what runs where.

**02-devops-poc/scripts/build.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/scripts/build.sh**

```
#!/usr/bin/env bash
# =============================================================================
# build.sh - BUILD ONCE: test + build an immutable, traceable image.
#
#   ./scripts/build.sh
#
# Produces three tags for the same image:
#   devops-poc-app:<version>-<git-sha>   immutable, used for deployments
#   devops-poc-app:<version>
#   devops-poc-app:latest                convenience only
# =============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."

VERSION="$(tr -d '[:space:]' < VERSION)"
GIT_SHA="$(git rev-parse --short HEAD 2>/dev/null || echo nogit)"
TAG="${VERSION}-${GIT_SHA}"
IMAGE="devops-poc-app"

echo "==> Building ${IMAGE}:${TAG} (lint + unit tests run inside the build)"
docker build \
  --build-arg APP_VERSION="${VERSION}" \
  --build-arg GIT_COMMIT="${GIT_SHA}" \
  -t "${IMAGE}:${TAG}" -t "${IMAGE}:${VERSION}" -t "${IMAGE}:latest" \
  app

echo "${TAG}" > .last-build-tag
echo "==> Built ${IMAGE}:${TAG}"
echo "    Deploy it with:  bash scripts/deploy.sh dev ${TAG}"
```

**02-devops-poc/scripts/deploy.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/scripts/deploy.sh**

```
#!/usr/bin/env bash
# =============================================================================
# deploy.sh - DEPLOY MANY: run a given image tag in dev, qa or prod.
#
#   ./scripts/deploy.sh <dev|qa|prod> [image-tag]
#
# The image is NOT rebuilt - the exact image tested in dev is promoted to qa/prod.
# Only the environment file changes.
# =============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."

ENVIRONMENT="${1:?Usage: $0 <dev|qa|prod> [image-tag]}"
TAG="${2:-$(cat .last-build-tag 2>/dev/null || echo latest)}"
ENV_FILE="environments/${ENVIRONMENT}.env"

case "$ENVIRONMENT" in dev|qa|prod) ;; *) echo "Unknown environment: $ENVIRONMENT" >&2; exit 2 ;; esac

if [[ ! -f "$ENV_FILE" ]]; then
  cp "environments/${ENVIRONMENT}.env.example" "$ENV_FILE"
  echo "==> Created ${ENV_FILE} from the example. Review it (git-ignored, never committed)."
fi

if [[ "$ENVIRONMENT" == "prod" ]] && grep -q "SECRET_KEY=change-me" "$ENV_FILE"; then
  echo "!!  ${ENV_FILE} still has the placeholder SECRET_KEY."
  echo "    Generate one: python -c \"import secrets; print(secrets.token_hex(32))\""
  echo "    The app will refuse to start in prod until you set it (that's the point)."
fi

if ! docker image inspect "devops-poc-app:${TAG}" >/dev/null 2>&1; then
  echo "Image devops-poc-app:${TAG} not found. Run bash scripts/build.sh first." >&2
  exit 1
fi

docker network inspect devops-net >/dev/null 2>&1 || docker network create devops-net >/dev/null

echo "==> Deploying devops-poc-app:${TAG} to ${ENVIRONMENT}"
IMAGE_TAG="$TAG" APP_VERSION="${TAG%%-*}" \
  docker compose -p "devops-${ENVIRONMENT}" --env-file "$ENV_FILE" up -d --no-build

PORT="$(grep -E '^HOST_PORT=' "$ENV_FILE" | cut -d= -f2)"
bash scripts/smoke_test.sh "http://localhost:${PORT}"
```

**02-devops-poc/scripts/smoke_test.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/scripts/smoke_test.sh**

```
#!/usr/bin/env bash
# =============================================================================
# smoke_test.sh - quick post-deployment verification.
#   ./scripts/smoke_test.sh http://localhost:8001
# Exit code 0 = healthy, 1 = failed (CI/CD pipelines use the exit code).
# =============================================================================
set -uo pipefail
BASE_URL="${1:?Usage: $0 <base-url>}"
RETRIES="${RETRIES:-20}"

echo "==> Smoke testing ${BASE_URL}"
for i in $(seq 1 "$RETRIES"); do
  if curl -fsS -m 2 "${BASE_URL}/health" >/dev/null 2>&1; then
    break
  fi
  [[ "$i" == "$RETRIES" ]] && { echo "FAIL: /health never became healthy"; exit 1; }
  sleep 1
done

fail=0
check() {  # check <path> <expected-http-code>
  code="$(curl -s -o /dev/null -w '%{http_code}' -m 5 "${BASE_URL}$1")"
  if [[ "$code" == "$2" ]]; then echo "  PASS  $1 -> $code"; else echo "  FAIL  $1 -> $code (expected $2)"; fail=1; fi
}
check /health 200
check /ready 200
check /api/tasks 200
check /metrics 200
curl -s -m 5 "${BASE_URL}/" ; echo

[[ "$fail" == 0 ]] && echo "==> Smoke test PASSED" || echo "==> Smoke test FAILED"
exit "$fail"
```

**02-devops-poc/scripts/status.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/scripts/status.sh**

```
#!/usr/bin/env bash
# status.sh - show which version runs in every environment (a mini "release dashboard").
for env in dev qa prod; do
  f="environments/${env}.env"
  [[ -f "$f" ]] || { printf "%-5s not deployed\n" "$env"; continue; }
  port="$(grep -E '^HOST_PORT=' "$f" | cut -d= -f2)"
  info="$(curl -s -m 2 "http://localhost:${port}/" || true)"
  printf "%-5s :%s  %s\n" "$env" "$port" "${info:-DOWN}"
done
```


### Local CI and the pre-push gate

`ci.sh` performs the same checks a CI server would; `install-git-hooks.sh` makes Git run it before every push and rejects the push if it fails, the local equivalent of a required status check.

**02-devops-poc/scripts/ci.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/scripts/ci.sh**

```
#!/usr/bin/env bash
# =============================================================================
# ci.sh - LOCAL Continuous Integration: the checks a CI server runs on every push.
#
#   bash scripts/ci.sh
#
#   1. lint (flake8) + unit tests (pytest)  -> Docker "test" stage, no local Python needed
#   2. build the runtime image
#   3. start a throwaway container
#   4. smoke test it, then remove it
# Exit code 0 = green build, anything else = red build (used by the pre-push hook).
# =============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."

NAME=devops-ci
PORT="${CI_PORT:-8099}"

echo "==> [1/4] Lint + unit tests (Docker build target 'test')"
docker build --target test -t devops-poc-app:ci-test app

echo "==> [2/4] Build runtime image"
docker build -q -t devops-poc-app:ci app >/dev/null

echo "==> [3/4] Start a throwaway container (APP_ENV=qa) on port ${PORT}"
docker rm -f "$NAME" >/dev/null 2>&1 || true
trap 'docker rm -f "$NAME" >/dev/null 2>&1 || true' EXIT
docker run -d --name "$NAME" -p "${PORT}:5000" -e APP_ENV=qa devops-poc-app:ci >/dev/null

echo "==> [4/4] Smoke test"
bash scripts/smoke_test.sh "http://localhost:${PORT}"

echo "==> CI PASSED"
```

**02-devops-poc/scripts/install-git-hooks.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/scripts/install-git-hooks.sh**

```
#!/usr/bin/env bash
# =============================================================================
# install-git-hooks.sh - installs a pre-push hook that runs scripts/ci.sh.
# A red CI blocks the push: the local equivalent of a "required status check"
# (branch protection) on GitHub/GitLab.
#
#   bash scripts/install-git-hooks.sh
#   git push --no-verify     # emergency bypass (avoid!)
# =============================================================================
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

cat > .git/hooks/pre-push <<'HOOK'
#!/bin/sh
echo "pre-push: running local CI (scripts/ci.sh) ..."
if bash scripts/ci.sh > .git/last-ci.log 2>&1; then
  echo "pre-push: CI PASSED - pushing"
else
  echo "pre-push: CI FAILED - push blocked. Last lines of .git/last-ci.log:"
  tail -15 .git/last-ci.log
  exit 1
fi
HOOK
chmod +x .git/hooks/pre-push
echo "Installed .git/hooks/pre-push -> scripts/ci.sh"
```


## 5.4 Infrastructure as code

**02-devops-poc/infra/terraform/main.tf  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/infra/terraform/main.tf**

```
# =============================================================================
# Infrastructure as Code (IaC) with Terraform - 100% local and free.
# The "infrastructure" here is a Docker network + container, managed through the
# Docker provider. The workflow (init -> plan -> apply -> destroy, state, drift)
# is IDENTICAL to managing AWS/Azure/GCP resources - without any cloud cost.
# =============================================================================

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {
  # Empty = provider default (unix socket on Linux/macOS).
  # Windows Docker Desktop: set docker_host = "npipe:////./pipe/docker_engine" in terraform.tfvars
  host = var.docker_host != "" ? var.docker_host : null
}

resource "docker_network" "app" {
  name = "devops-iac-${var.environment}"
}

# References an image already built locally by scripts/build.sh
resource "docker_image" "app" {
  name         = "devops-poc-app:${var.image_tag}"
  keep_locally = true # don't delete the image on `terraform destroy`
}

resource "docker_container" "app" {
  count = var.replicas
  name  = "devops-iac-${var.environment}-${count.index + 1}"
  image = docker_image.app.image_id

  env = [
    "APP_ENV=${var.environment}",
    "APP_VERSION=${var.image_tag}",
    "LOG_LEVEL=${var.log_level}",
  ]

  ports {
    internal = 5000
    external = var.base_port + count.index
  }

  networks_advanced {
    name = docker_network.app.name
  }

  healthcheck {
    test = ["CMD", "python", "-c",
    "import urllib.request as u; u.urlopen('http://127.0.0.1:5000/health', timeout=2)"]
    interval = "15s"
    timeout  = "3s"
    retries  = 3
    # must match the image HEALTHCHECK, otherwise every plan shows a change (drift)
    start_period = "5s"
  }

  restart = "unless-stopped"
}
```

**02-devops-poc/infra/terraform/variables.tf  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/infra/terraform/variables.tf**

```
variable "docker_host" {
  description = "Docker daemon address. Empty = provider default. Windows: npipe:////./pipe/docker_engine"
  type        = string
  default     = ""
}

variable "environment" {
  description = "Environment name (dev, qa, prod)"
  type        = string
  default     = "dev"
  validation {
    condition     = contains(["dev", "qa"], var.environment)
    error_message = "This IaC lab only provisions dev or qa (prod needs SECRET_KEY handling)."
  }
}

variable "image_tag" {
  description = "Tag of the locally built devops-poc-app image"
  type        = string
  default     = "1.0.0"
}

variable "replicas" {
  description = "Number of containers"
  type        = number
  default     = 2
}

variable "base_port" {
  description = "First host port; replica N listens on base_port + N - 1"
  type        = number
  default     = 9101
}

variable "log_level" {
  type    = string
  default = "INFO"
}
```

**02-devops-poc/infra/terraform/outputs.tf  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/infra/terraform/outputs.tf**

```
output "urls" {
  description = "URLs of the provisioned containers"
  value       = [for c in docker_container.app : "http://localhost:${c.ports[0].external}"]
}

output "network" {
  value = docker_network.app.name
}
```

**02-devops-poc/infra/terraform/terraform.tfvars.example  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/infra/terraform/terraform.tfvars.example**

```
# Copy to terraform.tfvars (git-ignored) and adjust.

# Terraform running in the hashicorp/terraform container (as in the guide):
docker_host = "unix:///var/run/docker.sock"
# A locally installed terraform.exe on Windows talks to Docker Desktop through a named pipe:
# docker_host = "npipe:////./pipe/docker_engine"

environment = "dev"
image_tag   = "1.0.0"
replicas    = 2
base_port   = 9101
```


## 5.5 Monitoring

**02-devops-poc/monitoring/docker-compose.monitoring.yml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/monitoring/docker-compose.monitoring.yml**

```
# Monitoring stack: Prometheus (metrics database + alert rules) and Grafana (dashboards).
#
#   docker network create devops-net    # once (deploy.sh also does this)
#   docker compose -f monitoring/docker-compose.monitoring.yml up -d
#
#   Prometheus: http://localhost:9090   (Status -> Targets shows app-dev/qa/prod)
#   Grafana:    http://localhost:3000   (login from monitoring/.env, default admin/admin -> change on first login)

name: devops-monitoring

services:
  prometheus:
    image: prom/prometheus:v2.55.1
    command:
      - --config.file=/etc/prometheus/prometheus.yml
      - --storage.tsdb.retention.time=7d       # keep disk usage small
    ports: ["9090:9090"]
    volumes:
      - ./prometheus/prometheus.yml:/etc/prometheus/prometheus.yml:ro
      - ./prometheus/alert-rules.yml:/etc/prometheus/alert-rules.yml:ro
      - prometheus-data:/prometheus
    networks: [devops-net]
    restart: unless-stopped

  grafana:
    image: grafana/grafana-oss:11.3.0
    ports: ["3000:3000"]
    environment:
      GF_SECURITY_ADMIN_USER: ${GRAFANA_ADMIN_USER:-admin}
      GF_SECURITY_ADMIN_PASSWORD: ${GRAFANA_ADMIN_PASSWORD:-admin}
    volumes:
      - ./grafana/provisioning:/etc/grafana/provisioning:ro
      - ./grafana/dashboards:/var/lib/grafana/dashboards:ro
      - grafana-data:/var/lib/grafana
    networks: [devops-net]
    depends_on: [prometheus]
    restart: unless-stopped

networks:
  devops-net:
    external: true

volumes:
  prometheus-data:
  grafana-data:
```

**02-devops-poc/monitoring/prometheus/prometheus.yml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/monitoring/prometheus/prometheus.yml**

```
global:
  scrape_interval: 10s        # how often Prometheus pulls /metrics
  evaluation_interval: 10s    # how often alert rules are evaluated

rule_files:
  - /etc/prometheus/alert-rules.yml

scrape_configs:
  - job_name: devops-poc-app
    metrics_path: /metrics
    static_configs:
      # DNS aliases set in docker-compose.yml (networks.devops-net.aliases)
      - targets: ["app-dev:5000"]
        labels: { environment: dev }
      - targets: ["app-qa:5000"]
        labels: { environment: qa }
      - targets: ["app-prod:5000"]
        labels: { environment: prod }

  - job_name: prometheus
    static_configs:
      - targets: ["localhost:9090"]
```

**02-devops-poc/monitoring/prometheus/alert-rules.yml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/monitoring/prometheus/alert-rules.yml**

```
groups:
  - name: devops-poc-app
    rules:
      - alert: AppDown
        expr: up{job="devops-poc-app"} == 0
        for: 30s
        labels: { severity: critical }
        annotations:
          summary: "{{ $labels.environment }} instance is down"
          description: "Prometheus cannot scrape {{ $labels.instance }} for 30 seconds."

      - alert: HighErrorRate
        # share of 5xx responses over the last 2 minutes
        expr: |
          sum by (environment) (rate(http_requests_total{status=~"5.."}[2m]))
            /
          sum by (environment) (rate(http_requests_total[2m])) > 0.05
        for: 1m
        labels: { severity: warning }
        annotations:
          summary: "More than 5% of requests fail in {{ $labels.environment }}"

      - alert: SlowResponses
        expr: |
          histogram_quantile(0.95, sum by (le, environment) (rate(http_request_duration_seconds_bucket[2m]))) > 1
        for: 1m
        labels: { severity: warning }
        annotations:
          summary: "p95 latency above 1s in {{ $labels.environment }}"
```

**02-devops-poc/monitoring/grafana/provisioning/datasources/prometheus.yml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/monitoring/grafana/provisioning/datasources/prometheus.yml**

```
apiVersion: 1
datasources:
  - name: Prometheus
    uid: prometheus
    type: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
```

**02-devops-poc/monitoring/grafana/provisioning/dashboards/dashboards.yml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/monitoring/grafana/provisioning/dashboards/dashboards.yml**

```
apiVersion: 1
providers:
  - name: devops-poc
    folder: DevOps POC
    type: file
    options:
      path: /var/lib/grafana/dashboards
```

The dashboard is provisioned from JSON, so it exists as soon as Grafana starts (dashboards as code):

**02-devops-poc/monitoring/grafana/dashboards/devops-poc-app.json  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/monitoring/grafana/dashboards/devops-poc-app.json**

```
{
  "uid": "devops-poc-app",
  "title": "DevOps POC - Task Tracker (RED metrics)",
  "schemaVersion": 39,
  "time": {
    "from": "now-15m",
    "to": "now"
  },
  "refresh": "10s",
  "templating": {
    "list": [
      {
        "name": "environment",
        "type": "custom",
        "query": "dev,qa,prod",
        "current": {
          "text": "dev",
          "value": "dev"
        },
        "options": []
      }
    ]
  },
  "panels": [
    {
      "id": 1,
      "type": "stat",
      "title": "Instance up",
      "gridPos": {
        "x": 0,
        "y": 0,
        "w": 6,
        "h": 5
      },
      "datasource": {
        "type": "prometheus",
        "uid": "prometheus"
      },
      "targets": [
        {
          "refId": "A",
          "expr": "up{job=\"devops-poc-app\", environment=\"$environment\"}"
        }
      ]
    },
    {
      "id": 2,
      "type": "timeseries",
      "title": "Request rate (req/s) by endpoint",
      "gridPos": {
        "x": 6,
        "y": 0,
        "w": 18,
        "h": 8
      },
      "datasource": {
        "type": "prometheus",
        "uid": "prometheus"
      },
      "targets": [
        {
          "refId": "A",
          "expr": "sum by (endpoint) (rate(http_requests_total{environment=\"$environment\"}[1m]))",
          "legendFormat": "{{endpoint}}"
        }
      ]
    },
    {
      "id": 3,
      "type": "timeseries",
      "title": "Error rate (5xx req/s)",
      "gridPos": {
        "x": 0,
        "y": 8,
        "w": 12,
        "h": 8
      },
      "datasource": {
        "type": "prometheus",
        "uid": "prometheus"
      },
      "targets": [
        {
          "refId": "A",
          "expr": "sum(rate(http_requests_total{environment=\"$environment\", status=~\"5..\"}[1m]))",
          "legendFormat": "5xx"
        }
      ]
    },
    {
      "id": 4,
      "type": "timeseries",
      "title": "Latency p95 (seconds)",
      "gridPos": {
        "x": 12,
        "y": 8,
        "w": 12,
        "h": 8
      },
      "datasource": {
        "type": "prometheus",
        "uid": "prometheus"
      },
      "targets": [
        {
          "refId": "A",
          "expr": "histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket{environment=\"$environment\"}[1m])))",
          "legendFormat": "p95"
        }
      ]
    },
    {
      "id": 5,
      "type": "stat",
      "title": "Tasks stored",
      "gridPos": {
        "x": 0,
        "y": 5,
        "w": 6,
        "h": 3
      },
      "datasource": {
        "type": "prometheus",
        "uid": "prometheus"
      },
      "targets": [
        {
          "refId": "A",
          "expr": "app_tasks_total{environment=\"$environment\"}"
        }
      ]
    }
  ]
}
```

**02-devops-poc/monitoring/.env.example  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/monitoring/.env.example**

```
# Copy to monitoring/.env (git-ignored) and set your own Grafana admin password.
GRAFANA_ADMIN_USER=admin
GRAFANA_ADMIN_PASSWORD=choose-a-local-password
```

**02-devops-poc/monitoring/generate_traffic.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/monitoring/generate_traffic.sh**

```
#!/usr/bin/env bash
# Generate some traffic (incl. errors and slow calls) so the dashboards have data.
#   ./monitoring/generate_traffic.sh http://localhost:8001 60
BASE_URL="${1:-http://localhost:8001}"
SECONDS_TO_RUN="${2:-60}"
end=$((SECONDS + SECONDS_TO_RUN))
echo "Sending traffic to ${BASE_URL} for ${SECONDS_TO_RUN}s (Ctrl+C to stop)"
while (( SECONDS < end )); do
  curl -s -o /dev/null "${BASE_URL}/"
  curl -s -o /dev/null "${BASE_URL}/api/tasks"
  curl -s -o /dev/null -X POST -H "Content-Type: application/json" -d '{"title":"load"}' "${BASE_URL}/api/tasks"
  (( RANDOM % 5 == 0 )) && curl -s -o /dev/null "${BASE_URL}/api/simulate/error"
  (( RANDOM % 10 == 0 )) && curl -s -o /dev/null "${BASE_URL}/api/simulate/slow?seconds=1.5"
  sleep 0.2
done
echo "done"
```


## 5.6 Kubernetes manifests

The **base** holds what every environment shares; each **overlay** sets the namespace, replica count, NodePort and configuration values with small JSON patches.

**02-devops-poc/k8s/base/kustomization.yaml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/k8s/base/kustomization.yaml**

```
# Kustomize (built into kubectl: `kubectl apply -k`) composes YAML without templates:
# a shared BASE + small per-environment OVERLAYS.
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - configmap.yaml
  - deployment.yaml
  - service.yaml
```

**02-devops-poc/k8s/base/deployment.yaml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/k8s/base/deployment.yaml**

```
# Deployment = desired state for a set of identical Pods.
# Kubernetes continuously reconciles reality with this spec: if a Pod dies,
# the ReplicaSet created by this Deployment starts a new one.
apiVersion: apps/v1
kind: Deployment
metadata:
  name: devops-poc-app
  labels:
    app: devops-poc-app
spec:
  replicas: 1                       # overridden per environment by the overlays
  revisionHistoryLimit: 5           # old ReplicaSets kept for `kubectl rollout undo`
  selector:
    matchLabels:
      app: devops-poc-app           # which Pods belong to this Deployment
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0             # never go below desired capacity during an update
      maxSurge: 1                   # create at most 1 extra Pod at a time
  template:                         # ---- the Pod template ----
    metadata:
      labels:
        app: devops-poc-app
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000             # numeric UID of "appuser" in the image (kubelet can verify it)
      containers:
        - name: app
          image: devops-poc-app:1.0.0       # tag replaced per overlay (images:)
          imagePullPolicy: IfNotPresent      # use the locally built image
          ports:
            - name: http
              containerPort: 5000
          envFrom:
            - configMapRef:
                name: devops-poc-config     # non-secret configuration
          env:
            - name: SECRET_KEY
              valueFrom:
                secretKeyRef:
                  name: devops-poc-secrets
                  key: SECRET_KEY
                  optional: true            # dev/qa run without it; prod fails fast (see docs/08)
          resources:
            requests: { cpu: 50m, memory: 64Mi }    # used by the scheduler to place the Pod
            limits:   { cpu: 250m, memory: 192Mi }  # hard ceiling (OOMKilled above memory limit)
          livenessProbe:                    # failing -> container is RESTARTED
            httpGet: { path: /health, port: http }
            initialDelaySeconds: 5
            periodSeconds: 10
          readinessProbe:                   # failing -> Pod removed from Service endpoints
            httpGet: { path: /ready, port: http }
            initialDelaySeconds: 2
            periodSeconds: 5
            failureThreshold: 2
```

**02-devops-poc/k8s/base/service.yaml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/k8s/base/service.yaml**

```
# Service = stable virtual IP + DNS name in front of a changing set of Pods.
# It load-balances to every READY Pod whose labels match the selector.
apiVersion: v1
kind: Service
metadata:
  name: devops-poc-app
  labels:
    app: devops-poc-app
spec:
  type: NodePort          # ClusterIP (internal only) + a port on every node (30000-32767)
  selector:
    app: devops-poc-app
  ports:
    - name: http
      port: 80            # Service port (inside the cluster: http://devops-poc-app)
      targetPort: http    # container port name from the Deployment
      # nodePort is set per environment in the overlays
```

**02-devops-poc/k8s/base/configmap.yaml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/k8s/base/configmap.yaml**

```
# ConfigMap = non-secret configuration, injected as environment variables.
# Values here are defaults; each overlay patches them for its environment.
apiVersion: v1
kind: ConfigMap
metadata:
  name: devops-poc-config
data:
  APP_ENV: dev
  LOG_LEVEL: INFO
  LOG_FORMAT: json
  FEATURE_NEW_GREETING: "false"
  ENABLE_DEBUG_ENDPOINTS: "false"
  MAX_TASKS: "100"
```

**02-devops-poc/k8s/overlays/dev/kustomization.yaml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/k8s/overlays/dev/kustomization.yaml**

```
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: devops-dev
resources:
  - namespace.yaml
  - ../../base
images:
  - name: devops-poc-app
    newTag: 1.0.0
labels:
  - pairs: { environment: dev }
patches:
  - target: { kind: ConfigMap, name: devops-poc-config }
    patch: |-
      - op: replace
        path: /data/APP_ENV
        value: dev
      - op: replace
        path: /data/LOG_LEVEL
        value: DEBUG
      - op: replace
        path: /data/FEATURE_NEW_GREETING
        value: "true"
      - op: replace
        path: /data/ENABLE_DEBUG_ENDPOINTS
        value: "true"
  - target: { kind: Service, name: devops-poc-app }
    patch: |-
      - op: add
        path: /spec/ports/0/nodePort
        value: 30081
```

**02-devops-poc/k8s/overlays/dev/namespace.yaml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/k8s/overlays/dev/namespace.yaml**

```
apiVersion: v1
kind: Namespace
metadata:
  name: devops-dev
```

**02-devops-poc/k8s/overlays/qa/kustomization.yaml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/k8s/overlays/qa/kustomization.yaml**

```
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: devops-qa
resources:
  - namespace.yaml
  - ../../base
images:
  - name: devops-poc-app
    newTag: 1.0.0
labels:
  - pairs: { environment: qa }
replicas:
  - name: devops-poc-app
    count: 2
patches:
  - target: { kind: ConfigMap, name: devops-poc-config }
    patch: |-
      - op: replace
        path: /data/APP_ENV
        value: qa
      - op: replace
        path: /data/FEATURE_NEW_GREETING
        value: "true"
      - op: replace
        path: /data/ENABLE_DEBUG_ENDPOINTS
        value: "true"
  - target: { kind: Service, name: devops-poc-app }
    patch: |-
      - op: add
        path: /spec/ports/0/nodePort
        value: 30082
```

**02-devops-poc/k8s/overlays/qa/namespace.yaml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/k8s/overlays/qa/namespace.yaml**

```
apiVersion: v1
kind: Namespace
metadata:
  name: devops-qa
```

**02-devops-poc/k8s/overlays/prod/kustomization.yaml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/k8s/overlays/prod/kustomization.yaml**

```
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: devops-prod
resources:
  - namespace.yaml
  - ../../base
images:
  - name: devops-poc-app
    newTag: 1.0.0
labels:
  - pairs: { environment: prod }
replicas:
  - name: devops-poc-app
    count: 3
patches:
  - target: { kind: ConfigMap, name: devops-poc-config }
    patch: |-
      - op: replace
        path: /data/APP_ENV
        value: prod
      - op: replace
        path: /data/LOG_LEVEL
        value: WARNING
  - target: { kind: Service, name: devops-poc-app }
    patch: |-
      - op: add
        path: /spec/ports/0/nodePort
        value: 30083
# The prod Secret is NOT in Git. Create it before applying (see docs/08-kubernetes-fundamentals.md):
#   kubectl create secret generic devops-poc-secrets -n devops-prod \
#     --from-literal=SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
```

**02-devops-poc/k8s/overlays/prod/namespace.yaml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/k8s/overlays/prod/namespace.yaml**

```
apiVersion: v1
kind: Namespace
metadata:
  name: devops-prod
```


## 5.7 Repository files

**02-devops-poc/.gitignore  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/.gitignore**

```
# Secrets & real environment files (only *.example files are committed)
.env
*.env
!*.env.example
*.pem
*.key
kubeconfig*
secret*.yaml

# Build/deploy artifacts
.last-build-tag

# Terraform
.terraform/
*.tfstate
*.tfstate.*
*.tfvars
!*.tfvars.example
crash.log

# Python
__pycache__/
*.py[cod]
.pytest_cache/
.venv/
venv/
.coverage

# IDE / OS
.vscode/
.idea/
.DS_Store
Thumbs.db
```

**02-devops-poc/.gitattributes  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/.gitattributes**

```
* text=auto
*.sh text eol=lf
Dockerfile text eol=lf
*.yml text eol=lf
*.yaml text eol=lf
*.tf text eol=lf
*.env.example text eol=lf
```


### Optional: files for a hosted Git service

These two files do nothing locally. They show how the same CI would run on GitHub Actions and how a pull request template guides reviews. Keep them for reference or skip them.

**02-devops-poc/.github/workflows/ci.yml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/.github/workflows/ci.yml**

```
# Continuous Integration with GitHub Actions.
# Runs on every push / pull request to main or develop:
#   lint -> unit tests -> Docker image build (not pushed)
#
# Cost: private repos on the GitHub Free plan include 2,000 Actions minutes/month.
#   This workflow takes ~1-2 minutes. With the default $0 spending limit GitHub
#   stops running workflows instead of charging you when the quota is used up.
name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]
  workflow_dispatch: {}

permissions:
  contents: read

concurrency:              # cancel older runs of the same branch to save minutes
  group: ci-${{ github.ref }}
  cancel-in-progress: true

jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    defaults:
      run:
        working-directory: app
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
          cache-dependency-path: app/requirements-dev.txt
      - name: Install dependencies
        run: pip install -r requirements-dev.txt
      - name: Lint (flake8)
        run: flake8 --max-line-length 120 .
      - name: Unit tests
        run: python -m pytest -v

  docker-build:
    needs: test
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v4
      - name: Build image (tests run again inside the multi-stage build)
        run: |
          docker build \
            --build-arg APP_VERSION="$(cat VERSION)" \
            --build-arg GIT_COMMIT="${GITHUB_SHA::7}" \
            -t devops-poc-app:ci app
      - name: Smoke test the image
        run: |
          docker run -d --name app -p 5000:5000 -e APP_ENV=qa devops-poc-app:ci
          ./scripts/smoke_test.sh http://localhost:5000
```

**02-devops-poc/.github/pull_request_template.md  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/02-devops-poc/.github/pull_request_template.md**

```
## What does this change?
<!-- One or two sentences. Link the issue: Closes #123 -->

## Type
- [ ] feat (new feature)  - [ ] fix (bug fix)  - [ ] docs  - [ ] chore / refactor  - [ ] ci / infra

## How was it tested?
- [ ] `python -m pytest` passes locally
- [ ] `./scripts/build.sh` and `./scripts/deploy.sh dev` work
- [ ] Smoke test passed in dev

## Deployment notes
<!-- New environment variables? Config changes per environment? Rollback plan? -->

## Checklist
- [ ] No secrets, passwords, tokens or `.env` files committed
- [ ] Docs / `.env.example` updated if configuration changed
```

> **CHECK:** `find . -type f | sort` lists 48 files and matches section 4.4.


# 6. Execution and validation

All commands run in Git Bash from `C:\Sunil\devops-labs\02-devops-poc` unless noted.


## 6.1 Git workflow with a local remote and a CI gate


### Step 1: create the local Git server and the first commit

```
git init -b main
git add -A
git commit -m "feat: initial DevOps POC"

git init --bare --initial-branch=main ../git-server/devops-poc.git   # the "remote" (an empty GitHub repo)
git remote add origin ../git-server/devops-poc.git
bash scripts/install-git-hooks.sh                  # pre-push -> scripts/ci.sh
git push -u origin main
```

**expected output**

```
Installed .git/hooks/pre-push -> scripts/ci.sh
pre-push: running local CI (scripts/ci.sh) ...
pre-push: CI PASSED - pushing
 * [new branch]      main -> main
```


### Step 2: a feature branch that breaks a test is rejected

```
git switch -c feature/break-greeting
sed -i 's/"Task Tracker API"/"Broken"/' app/app.py
git commit -am "feat: change greeting"
git push origin feature/break-greeting
```

**expected output (recorded while validating)**

```
pre-push: running local CI (scripts/ci.sh) ...
pre-push: CI FAILED - push blocked. Last lines of .git/last-ci.log:
FAILED tests/test_app.py::test_index - AssertionError: assert 'Broken' == 'Ta...
1 failed, 16 passed in 0.25s
error: failed to push some refs to '../git-server/devops-poc.git'
```

```
git ls-remote origin              # only refs/heads/main exists on the server
git switch main
git branch -D feature/break-greeting
```


### Step 3: a proper feature branch, review and merge

```
git switch -c feature/more-tasks
sed -i 's/^MAX_TASKS=1000/MAX_TASKS=2000/' environments/dev.env.example
git commit -am "feat: allow 2000 tasks in dev"
git push -u origin feature/more-tasks          # CI runs and passes
git diff main...feature/more-tasks             # "review" the change
git switch main
git merge --no-ff feature/more-tasks -m "merge: feature/more-tasks"
git push origin main
git branch -d feature/more-tasks && git push origin --delete feature/more-tasks
git log --oneline --graph -5
```


### Step 4: resolve a merge conflict

```
git switch -c practice/a && sed -i 's/^MAX_TASKS=500/MAX_TASKS=600/' environments/qa.env.example \
  && git commit -qam "chore: a"
git switch main && git switch -c practice/b \
  && sed -i 's/^MAX_TASKS=500/MAX_TASKS=700/' environments/qa.env.example && git commit -qam "chore: b"
git merge practice/a          # CONFLICT (content): Merge conflict in environments/qa.env.example
```

Open the file: Git shows both versions between `<<<<<<<`, `=======` and `>>>>>>>`. Keep one line, delete the markers, then `git add environments/qa.env.example && git commit -m "merge: resolve conflict"`. Finally `git switch main && git branch -D practice/a practice/b`.


### Step 5: release tag and safe undo

```
git tag -a v1.0.0 -m "First release" && git push origin v1.0.0
git revert --no-edit HEAD        # undo the last commit with a NEW commit (safe when pushed)
git revert --no-edit HEAD        # ...and undo the undo
git log --oneline -4
```

> **CHECK:** The broken branch never reached the server; a reviewed branch was merged with a merge commit; you resolved a conflict; `git ls-remote --tags origin` shows `v1.0.0`.


## 6.2 Build once, deploy many

```
bash scripts/build.sh
bash scripts/deploy.sh dev
bash scripts/deploy.sh qa
bash scripts/status.sh
docker ps --format '{{.Names}}  {{.Image}}'
```

**expected output (sha and ids differ)**

```
==> Built devops-poc-app:1.0.0-84142bd
==> Smoke testing http://localhost:8001
  PASS  /health -> 200
  PASS  /ready -> 200
  PASS  /api/tasks -> 200
  PASS  /metrics -> 200
{"environment":"dev","hostname":"09f5b31ab88d","message":"Welcome to the NEW Task Tracker!","version":"1.0.0"}
==> Smoke test PASSED
```

> **CHECK:** `docker ps` shows the **same** image tag for `devops-dev-app-1` and `devops-qa-app-1`: one build, two deployments.


## 6.3 Environments, configuration and secrets

```
RETRIES=8 bash scripts/deploy.sh prod      # EXPECTED to fail
docker logs devops-prod-app-1 2>&1 | grep ConfigError
docker ps --filter name=devops-prod --format '{{.Status}}'      # Restarting
```

**expected output**

```
config.ConfigError: Invalid configuration: SECRET_KEY must be set to a real value (>= 16 chars) in prod
```

```
KEY=$(python -c "import secrets; print(secrets.token_hex(32))")  # or: openssl rand -hex 32
sed -i "s/^SECRET_KEY=.*/SECRET_KEY=$KEY/" environments/prod.env
bash scripts/deploy.sh prod
bash scripts/status.sh
curl -s localhost:8003/api/config ; echo                  # "secret_key_set": true, value never shown
curl -s -o /dev/null -w "%{http_code}\n" localhost:8003/api/simulate/error   # 404 in prod
curl -s -o /dev/null -w "%{http_code}\n" localhost:8001/api/simulate/error   # 500 in dev
```

**expected output of status.sh**

```
dev   :8001  {"environment":"dev", ... "message":"Welcome to the NEW Task Tracker!", ...}
qa    :8002  {"environment":"qa",  ... "message":"Welcome to the NEW Task Tracker!", ...}
prod  :8003  {"environment":"prod", ... "message":"Task Tracker API", ...}
```


### Toggle a feature flag in prod without a rebuild

```
sed -i 's/^FEATURE_NEW_GREETING=false/FEATURE_NEW_GREETING=true/' environments/prod.env
bash scripts/deploy.sh prod && curl -s localhost:8003/
```

> **CHECK:** Prod refused to start with the placeholder secret, started with a generated one, never exposed it, and changed behaviour through a flag without a new image. `environments/*.env` are git-ignored (`git status` does not list them).


## 6.4 Infrastructure as Code with Terraform

Define a shell helper that runs Terraform from its official image, with the project folder and the Docker socket mounted (`pwd -W` gives the Windows path Docker Desktop understands):

```
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
tf() { MSYS_NO_PATHCONV=1 docker run --rm -v "$(pwd -W):/w" -w /w \
        -v /var/run/docker.sock:/var/run/docker.sock hashicorp/terraform:1.9 "$@"; }
tf init
tf fmt -check && tf validate
tf plan
```

**expected output**

```
- Installed kreuzwerker/docker v3.9.0 (self-signed, key ID 0DCE698927DAF8EC)
Terraform has been successfully initialized!
Success! The configuration is valid.
Plan: 4 to add, 0 to change, 0 to destroy.
```

```
tf apply -auto-approve
curl -s localhost:9101/ ; echo
tf plan                                   # No changes. Your infrastructure matches the configuration.
docker rm -f devops-iac-dev-1             # someone "fixes" something by hand -> drift
tf plan                                   # Plan: 1 to add
tf apply -auto-approve                    # desired state restored
tf apply -auto-approve -var replicas=3    # scale through code
tf destroy -auto-approve
cd ../..
```

> **NOTE:** While writing this guide the second `plan` first showed `2 to change` because the image's HEALTHCHECK sets `start_period = 5s` and the Terraform code did not. Declaring it (see `main.tf`) made the plan idempotent. That is a real example of drift between code and reality.

> **CHECK:** The second plan reported **No changes**, the deleted container was recreated, and `destroy` removed the containers and network (the image stays: `keep_locally = true`).


## 6.5 Monitoring and logging

```
cp monitoring/.env.example monitoring/.env          # set your own Grafana password
docker compose -f monitoring/docker-compose.monitoring.yml up -d
bash monitoring/generate_traffic.sh http://localhost:8001 120
```

- Prometheus http://localhost:9090 → **Status → Targets**: `app-dev`, `app-qa`, `app-prod` are **UP**.
- Query: `sum by (environment) (rate(http_requests_total[1m]))` and `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket{environment="dev"}[1m])))`.
- Grafana http://localhost:3000 → Dashboards → *DevOps POC* → *Task Tracker (RED metrics)*; switch the `environment` variable.
- Prometheus → **Alerts**: `HighErrorRate` (dev) fires after about a minute of traffic; stop prod (`docker stop devops-prod-app-1`) to see `AppDown` fire after 30 s, then start it again.


### Trace one request through the logs

```
curl -s -H "X-Request-ID: trace-me-123" localhost:8001/api/simulate/error ; echo
docker logs devops-dev-app-1 2>&1 | grep trace-me-123
```

**expected output (shortened)**

```
{"error":"internal server error","request_id":"trace-me-123"}
{"timestamp": "...", "level": "ERROR", "logger": "devops-poc", "message": "unhandled error",
 "request_id": "trace-me-123", "exception": "Traceback ... ValueError: Simulated failure ..."}
{"timestamp": "...", "level": "INFO", "logger": "devops-poc", "message": "request completed",
 "request_id": "trace-me-123", "method": "GET", "path": "/api/simulate/error", "status": 500, ...}
```

> **CHECK:** All three targets were UP, the dashboard showed rate, errors and p95 latency, `HighErrorRate` fired, and one request was followed through the logs by its ID.


## 6.6 Troubleshooting drills

For each drill: break it, observe the symptom, diagnose with logs / health / metrics, fix, verify. Try before reading the diagnosis.

| # | Break it | Symptom | Diagnosis and fix |
| --- | --- | --- | --- |
| 1 | `curl -i localhost:8001/api/simulate/error` | HTTP 500 with a `request_id` | `docker logs devops-dev-app-1 2>&1 \| grep <id>` → stack trace points to the code line |
| 2 | `time curl "localhost:8001/api/simulate/slow?seconds=3"` | Slow response | Logs: `duration_ms` ≈ 3000 for one endpoint only → code path, not CPU (`docker stats`) |
| 3 | `sed -i 's/^LOG_LEVEL=.*/LOG_LEVEL=VERBOSE/' environments/dev.env` + deploy dev | Smoke test fails, container `Restarting` | `docker logs` → `LOG_LEVEL must be one of ...`; restore `DEBUG` |
| 4 | `curl -X POST localhost:8001/api/simulate/not-ready` | `/health` 200, `/ready` 503 | Alive but not ready: Kubernetes would stop routing traffic without restarting; POST again to restore |
| 5 | `docker run -d --name squatter -p 8002:80 nginx:alpine` + deploy qa | `port is already allocated` | `docker ps --filter publish=8002` → `docker rm -f squatter` |
| 6 | `docker run --name oom --memory 20m python:3.12-slim python -c "x=bytearray(100_000_000)"` | Container exits | `docker inspect oom --format '{{.State.ExitCode}} {{.State.OOMKilled}}'` → `137 true` |


### Blameless post-mortem template (write one for drill 3)

```
## Incident: <title>              Date: <yyyy-mm-dd>      Severity: <1-4>
Impact:        who/what was affected and for how long
Timeline:      detection -> mitigation -> resolution (with times)
Root cause:    the technical cause (not a person)
What went well / what did not
Action items:  owner + due date (for example: "validate LOG_LEVEL in CI")
```


### Clean up sections 6.2–6.6

```
docker compose -f monitoring/docker-compose.monitoring.yml down
for e in dev qa prod; do docker compose -p devops-$e --env-file environments/$e.env down; done
docker rm -f squatter oom 2>/dev/null
```


## 6.7 Kubernetes

> **WATCH OUT:** This section was **not executed on a live cluster** while writing the guide (no cluster was available). The manifests render with `kubectl kustomize` and pass `kubeconform -strict` (12 resources valid). Expect small differences in output; the troubleshooting table in 7.3 covers the usual first-run problems.


### Step 0: enable a cluster and check it

Docker Desktop → Settings → **Kubernetes** → *Enable Kubernetes* → Apply & restart (first start takes a few minutes). It creates a one-node cluster whose node can use images you built locally.

```
kubectl config use-context docker-desktop
kubectl get nodes -o wide            # docker-desktop   Ready   control-plane
```


### Step 1: build the image the manifests reference, preview and deploy dev

```
docker build -t devops-poc-app:1.0.0 --build-arg APP_VERSION=1.0.0 app
kubectl kustomize k8s/overlays/dev           # read the rendered YAML
kubectl apply -k k8s/overlays/dev
kubectl get all -n devops-dev
curl -s localhost:30081/ ; echo
```

**expected output (names differ)**

```
NAME                                  READY   STATUS    RESTARTS   AGE
pod/devops-poc-app-7c9d8f6b5d-x2x4k   1/1     Running   0          20s
NAME                     TYPE       CLUSTER-IP     PORT(S)        AGE
service/devops-poc-app   NodePort   10.96.120.15   80:30081/TCP   20s
NAME                             READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/devops-poc-app   1/1     1            1           20s
```


### Step 2: inspect, self-healing and scaling

```
kubectl describe pod -n devops-dev -l app=devops-poc-app      # events, probes, image
kubectl logs -n devops-dev -l app=devops-poc-app --tail 5
kubectl exec -n devops-dev deploy/devops-poc-app -- printenv APP_ENV LOG_LEVEL
kubectl delete pod -n devops-dev -l app=devops-poc-app       # self-healing: a new Pod appears
kubectl get pods -n devops-dev
kubectl scale deployment devops-poc-app -n devops-dev --replicas=3
for i in 1 2 3 4 5 6; do curl -s localhost:30081/ | grep -o '"hostname":"[^"]*"'; done
```


### Step 3: readiness probe in action

```
kubectl port-forward -n devops-dev deploy/devops-poc-app 9999:5000 &   # talks to ONE Pod
sleep 2; curl -s -X POST localhost:9999/api/simulate/not-ready
kubectl get pods -n devops-dev                   # that Pod: READY 0/1, RESTARTS unchanged
kubectl get endpoints -n devops-dev devops-poc-app   # its IP left the Service
curl -s -X POST localhost:9999/api/simulate/not-ready; kill %1
```


### Step 4: rolling update and rollback

```
docker build -t devops-poc-app:1.1.0 --build-arg APP_VERSION=1.1.0 app
kubectl set image deployment/devops-poc-app app=devops-poc-app:1.1.0 -n devops-dev
kubectl rollout status deployment/devops-poc-app -n devops-dev
curl -s localhost:30081/ ; echo                      # "version":"1.1.0"
kubectl set image deployment/devops-poc-app app=devops-poc-app:9.9.9 -n devops-dev   # does not exist
kubectl get pods -n devops-dev        # new Pod ErrImageNeverPull/ErrImagePull; old Pods keep serving
kubectl rollout undo deployment/devops-poc-app -n devops-dev
kubectl rollout history deployment/devops-poc-app -n devops-dev
```


### Step 5: qa and prod (Secret required)

```
kubectl apply -k k8s/overlays/qa
kubectl apply -k k8s/overlays/prod
kubectl get pods -n devops-prod                    # CrashLoopBackOff: why?
kubectl logs -n devops-prod -l app=devops-poc-app --tail 3     # ConfigError: SECRET_KEY ...
kubectl create secret generic devops-poc-secrets -n devops-prod \
  --from-literal=SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
kubectl rollout restart deployment/devops-poc-app -n devops-prod
kubectl get pods -n devops-prod                    # 3/3 Running
curl -s localhost:30083/ ; echo
```

> **NOTE:** Secrets are only base64-encoded: `kubectl get secret devops-poc-secrets -n devops-prod -o jsonpath='{.data.SECRET_KEY}' | base64 -d`. Real clusters add encryption at rest, RBAC and an external secret store.

**clean up**

```
kubectl delete -k k8s/overlays/dev; kubectl delete -k k8s/overlays/qa; kubectl delete -k k8s/overlays/prod
```


## 6.8 Final validation checklist

| # | Check | Evidence |
| --- | --- | --- |
| 1 | CI gate | Broken branch rejected by pre-push; only good refs on the local server |
| 2 | Git workflow | Merge commit, resolved conflict, tag `v1.0.0` on the remote |
| 3 | Build once / deploy many | Same image tag in dev and qa |
| 4 | Config & secrets | Prod fails fast without a secret; flag changes behaviour |
| 5 | IaC | Idempotent plan, drift repaired, destroy clean |
| 6 | Observability | Targets UP, dashboard data, alert fired, request traced |
| 7 | Operations | All six drills diagnosed; one post-mortem written |
| 8 | Kubernetes | Self-healing, scaling, readiness, rollout + undo, prod secret |


# 7. Troubleshooting


## 7.1 Scripts, Git and Compose

| Symptom | Root cause | Solution |
| --- | --- | --- |
| `$'\r': command not found` | CRLF line endings | Save as LF; `.gitattributes` keeps them LF in Git |
| `network devops-net declared as external, but could not be found` | Network not created yet | `bash scripts/deploy.sh dev` creates it, or `docker network create devops-net` |
| `Image devops-poc-app:<tag> not found` | Not built yet | `bash scripts/build.sh` |
| Two environments overwrite each other | Compose run without `-p` | Always use `deploy.sh` (it passes `-p`) |
| Push hangs or fails in the hook | Docker not running; port 8099 busy | Start Docker; `CI_PORT=8098 git push` |
| `! [rejected] main -> main (fetch first)` | Remote has commits you don't have | `git pull`, resolve, push |
| `fatal: '../git-server/devops-poc.git' does not appear to be a git repository` | Bare repo missing / wrong path | Run from the project folder; create it with `git init --bare` (6.1) |
| Committed to `main` by mistake (not pushed) | - | `git switch -c feature/x`, then reset `main` to `origin/main` |


## 7.2 Terraform and monitoring

| Symptom | Root cause | Solution |
| --- | --- | --- |
| `Error pinging Docker server` | Wrong `docker_host` for how Terraform runs | Container: `unix:///var/run/docker.sock`; local `terraform.exe`: `npipe:////./pipe/docker_engine` |
| `unable to pull image devops-poc-app:1.0.0 ... pull access denied` | Image not built locally | `bash scripts/build.sh` (tags `1.0.0`), then apply again |
| Every plan shows `~ update in-place` | Attribute set by the image but not in code (drift) | Declare it in `main.tf` (see the `start_period` note) |
| `Error acquiring the state lock` | Another run is active or crashed | Wait; `tf force-unlock <id>` if stuck |
| Prometheus target DOWN `no such host` | That environment is not running | Deploy it or ignore it |
| Grafana *No data* | No traffic yet or wrong time range | Run `generate_traffic.sh`; last 15 minutes |
| Grafana login fails | Password set at first start from `monitoring/.env` | `down -v` resets it (lab only) |


## 7.3 Kubernetes

| Status / error | Meaning | Fix |
| --- | --- | --- |
| `ImagePullBackOff` / `ErrImagePull` | Node cannot find the image | Build the exact tag; on kind/minikube load it into the cluster (`kind load docker-image ...`) |
| `CrashLoopBackOff` | Container starts and crashes repeatedly | `kubectl logs <pod> --previous`: usually config |
| `Pending` | No node has enough CPU/memory | `kubectl describe pod` → Events |
| `CreateContainerConfigError` | Referenced ConfigMap/Secret key missing | Create it or mark `optional: true` |
| `container has runAsNonRoot and image has non-numeric user` | kubelet cannot verify non-root | `runAsUser: 1000` (already set) |
| `provided port is already allocated` | NodePort used by another Service | Change `nodePort` in the overlay |
| `The connection to the server ... was refused` | Cluster stopped or wrong context | Start Kubernetes; `kubectl config use-context docker-desktop` |
| `READY 0/1` | Readiness probe failing | `kubectl describe pod` → probe failures in Events |


# 8. Real-world use cases

| Practice | How it appears in real projects |
| --- | --- |
| Branching + required checks | GitHub/GitLab protect `main`: merges need a review and a green pipeline, exactly what the pre-push gate simulates |
| Build once, deploy many | Container images promoted from dev to prod by tag in Jenkins, GitLab CI, Azure DevOps or Argo CD |
| Environment configuration | ConfigMaps / Parameter Store / Key Vault hold per-environment values; images stay identical |
| Fail-fast config + feature flags | Services refuse bad config at startup; flags (LaunchDarkly, Unleash) enable gradual rollouts and instant kill switches |
| Infrastructure as Code | Terraform provisions VPCs, Kubernetes clusters, databases; changes are reviewed as pull requests and applied by pipelines |
| Observability | Prometheus + Grafana (or Datadog, CloudWatch) dashboards per service; alerts page the on-call engineer; logs searched by request ID |
| Incident management | On-call rotations, runbooks, blameless post-mortems with action items |
| Kubernetes | EKS, AKS, GKE and OpenShift run most microservice platforms with the same objects you used |


# 9. Learning outcomes

- You can explain DevOps, its lifecycle, CALMS and the DORA metrics with concrete examples from this POC.
- You can run a team Git workflow: branches, merges, conflicts, tags, revert vs reset, remotes.
- You can build a CI gate and explain CI, continuous delivery and continuous deployment.
- You can promote one immutable image through dev, QA and prod and explain why that matters.
- You can separate code, configuration and secrets and design fail-fast configuration.
- You can manage infrastructure with Terraform and explain state, idempotency and drift.
- You can instrument a service (RED metrics, JSON logs, request IDs), build dashboards and alert rules.
- You can troubleshoot methodically and write a blameless post-mortem.
- You can deploy to Kubernetes and explain Pods, ReplicaSets, Deployments, Services, probes, rolling updates, rollback, ConfigMaps and Secrets.


## 9.1 Interview questions this POC prepares you for

- **What is DevOps?** Culture + practices + tools that unite development and operations for fast, reliable delivery through automation, shared ownership and measurement.
- **CI vs continuous delivery vs continuous deployment?** Build+test every change / always releasable / automatically released.
- **Merge vs rebase, reset vs revert?** See section 2.3; never rewrite shared history.
- **Why build once, deploy many?** The tested artifact is exactly what runs in production.
- **Where do secrets go?** Never in Git or images: secret stores, Kubernetes Secrets (plus encryption/RBAC).
- **What is Terraform state and drift?** The mapping of code to real resources; differences caused by changes outside Terraform, shown by `plan`.
- **Metrics vs logs vs traces; RED method?** Section 2.7.
- **The app is slow, what do you do?** Scope it, check recent changes, metrics (p95, saturation), logs; mitigate (rollback/scale), then fix the root cause.
- **Liveness vs readiness?** Restart the container vs remove it from the Service.
- **Pod vs ReplicaSet vs Deployment; Service types?** Section 2.8.
- **Zero-downtime deployment in Kubernetes?** RollingUpdate with readiness probes and `maxUnavailable: 0`; `rollout status`; `rollout undo`.

> **CHECK:** **Done when:** every row of the checklist in 6.8 is ticked (row 8 requires a local cluster). Continue with POC 3 (Jenkins and Git integration).
