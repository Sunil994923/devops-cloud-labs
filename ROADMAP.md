# Learning Roadmap: devops-cloud-labs

This guide tells you **exactly what to open, in what order, and what to do with it** so you can learn this repository from zero and explain it confidently in an interview.

This repo already has many detailed guides and runbooks. **This roadmap doesn't replace them. It puts them in the right order** and tells you which one to open at each step, so you never have to guess.

Each stage has: **Before you start** (prerequisites), **Open these files, in this order**, **What to understand**, **Hands-on tasks**, and a **Milestone** checklist. Don't move on until every box is ticked.

Estimated total time: 8–10 weeks at 1–2 hours a day.

---

## 0. The big picture (read this first)

```
devops-cloud-labs/
├── devops-learning-series/      ← PART 1: everything runs on your laptop, free
│   ├── 01-docker-poc/           ← package an app into containers
│   ├── 02-devops-poc/           ← Git workflow, environments, Terraform, monitoring, Kubernetes
│   ├── 03-jenkins-poc/          ← an automation server that builds and tests code
│   ├── 04-cicd-poc/             ← all of it together: a 12-stage pipeline with rollback   ★ flagship
│   └── docs/                    ← guides (understand), runbooks (do), modules (deep notes + interview Q&A)
├── azure-learning-series/       ← PART 2: the same skills on Microsoft Azure (costs money)
│   ├── 01-azure-vm-poc/         ← a VM in Azure running a multi-container app, end to end
│   ├── enablement-kit/          ← 6 extra sections: Azure/AWS networking, AKS, Docker, monitoring, serverless
│   └── docs/                    ← start-here, glossary, cost rules, POC-1 guide + runbook
├── archive/standalone-repos/    ← old copies kept only for history. SKIP.
└── .github/workflows/           ← CI: runs each POC's tests on every push
```

### The one idea that connects everything: from code to running app

DevOps is the set of practices that take code from a developer's laptop to a running, monitored application, **automatically and repeatably**.

```mermaid
flowchart LR
    DEV([Developer<br/>code + tests]) -->|git push| GIT[(Git repo<br/>branch · PR)]
    GIT -->|trigger| CI["CI: Jenkins / GitHub Actions<br/>lint · test · scan · build image"]
    CI -->|push image:tag| REG[(Registry<br/>image + version tag)]
    REG -->|pull| CD["CD: deploy to Docker<br/>or Kubernetes (dev/qa/prod)"]
    CD --> HC{Health check<br/>passes?}
    HC -->|yes| OPS["Operate<br/>Prometheus · Grafana · alerts"]
    HC -->|no| RB[ROLLBACK to the<br/>previous tag]
    RB --> CD
```

### Repository architecture diagram

How the POCs build on each other (each arrow = "uses what you learned / built in"):

```mermaid
flowchart LR
    subgraph P1["Part 1 — devops-learning-series (local, free)"]
        D1[01 Docker<br/>images · Compose] --> D2[02 DevOps<br/>Git · envs · Terraform<br/>monitoring · Kubernetes]
        D2 --> D3[03 Jenkins<br/>controller · agents<br/>jobs · pipelines]
        D3 -->|same Jenkins on :8080| D4[04 CI/CD ★<br/>12-stage pipeline<br/>registry · deploy · rollback]
        DOCS1[docs/ guides · runbooks · modules] -.-> D1 & D2 & D3 & D4
    end
    subgraph P2["Part 2 — azure-learning-series (costs money)"]
        A1[POC-1 Azure VM<br/>network · VM · Docker · proxy<br/>backup · cost · teardown]
        KIT[enablement-kit<br/>6 sections × 5 labs]
        A2[POC-2…9 planned]
    end
    D1 -->|Docker + Compose| A1
    D2 -->|monitoring · security · IaC ideas| A1
    A1 -.-> A2
    CI[.github/workflows<br/>pytest per POC] -.-> P1 & P2
```

> **Viewing the diagrams:** the `mermaid` blocks render as pictures on GitHub. In VS Code, install the *Markdown Preview Mermaid Support* extension, then open the preview with `Ctrl+Shift+V`.

| POC | Which part of the picture it teaches |
|---|---|
| 01 Docker | The **artifact**: packaging the app as an image and running containers |
| 02 DevOps | **Source control** workflow, **environments** (dev/qa/prod), **infrastructure as code**, **operate** (monitoring), Kubernetes basics |
| 03 Jenkins | The **CI** server itself: jobs, pipelines, agents, credentials |
| 04 CI/CD | **The whole line, end to end**, including registry, deploy, health check and rollback |
| Azure POC-1 | Running the result on a **real cloud server** with networking, security, backup and cost control |

### Words you must know

| Word | Simple meaning |
|---|---|
| **Image / container** | Image = a packaged app with everything it needs (a recipe). Container = a running copy of it |
| **Dockerfile** | The instructions to build an image |
| **Docker Compose** | One YAML file that starts several containers together (app + database + proxy) |
| **Registry** | A place that stores images (Docker Hub, or a local registry) |
| **CI** | Continuous Integration: every push is automatically built and tested |
| **CD** | Continuous Delivery/Deployment: tested builds are automatically deployed |
| **Pipeline / stage** | The ordered steps of CI/CD (checkout → test → build → deploy …) |
| **IaC (Terraform)** | Infrastructure as Code: describe servers/networks in files instead of clicking |
| **Kubernetes** | A system that runs and heals many containers across machines |
| **Health check** | A URL like `/health` that says "I'm alive" |
| **Rollback** | Going back to the last version that worked |

---

## Stage 1: Orientation (1 day)

**Open these files, in this order:**
1. [README.md](README.md): the two series.
2. [devops-learning-series/README.md](devops-learning-series/README.md): read **Start here** and **Learning path**. Note the important rule: **copy each POC to `C:\Sunil\devops-labs\` before doing the labs**; don't run the labs inside this repo.
3. [devops-learning-series/docs/00-Start-Here.md](devops-learning-series/docs/00-Start-Here.md)
4. [devops-learning-series/docs/00-Complete-Implementation-Guide.md](devops-learning-series/docs/00-Complete-Implementation-Guide.md): read §1–2 only now (overview and prerequisites). You'll come back to the rest.

**Install (all free):** Git, Python 3.11+, Docker Desktop, VS Code. Later: `kubectl` + a local cluster (Docker Desktop's Kubernetes or kind), Terraform.

**Hands-on:**
- `docker run hello-world` works.
- Draw the "code to running app" picture above from memory.

**Milestone:**
- [ ] I can explain CI vs CD in one sentence each.
- [ ] I know the 4 POCs must be done **in order**.

---

## Stage 2: Docker, POC-01 (1.5–2 weeks)

**Folder:** `devops-learning-series/01-docker-poc/` (copy it to `C:\Sunil\devops-labs\01-docker-poc` first)

**Before you start:** basic command line; what a process and a port are.

### 2.0 Architecture (the Compose stack you build by Lab 06)

```mermaid
flowchart LR
    B([Browser]) -->|"localhost:8080<br/>(NGINX_PORT)"| NG
    subgraph FE["network: frontend"]
        NG["nginx<br/>reverse proxy<br/>nginx.conf (bind mount, read-only)"]
    end
    subgraph BE["network: backend"]
        RD[("redis<br/>visit counter<br/>health check: redis-cli ping")]
    end
    WEB["web — Flask app/app.py<br/>no published port<br/>on BOTH networks"]
    NG -->|http://web| WEB
    WEB -->|"REDIS_HOST=redis (DNS by service name)"| RD
    WEB --- V1[(volume notes-data → /data)]
    RD --- V2[(volume redis-data → /data)]
```
`web` has no port of its own: the only way in is through nginx. `redis` is only on `backend`, so nginx can't reach it. That's network isolation.

### 2.1 Understand the app first
1. `01-docker-poc/README.md`
2. `app/app.py`: a tiny Flask app. Read the docstring at the top: `/`, `/health`, `/info`, `/visits` (Redis), `/notes` (file storage). Each endpoint exists to teach one Docker idea.
3. `app/requirements.txt`, `app/tests/test_app.py`

### 2.2 Then the guide, then the labs in order
4. `docs/guides/POC-1-Guide-Docker.md` (understand) → `docs/runbooks/POC-1-Runbook-Docker.md` (do)
5. The 8 labs, **in number order**, each `README.md` under `labs/`:

| Lab | File to compare with | You learn |
|---|---|---|
| 01 fundamentals | (none) | `docker run`, `ps`, `logs`, `exec` |
| 02 images & Dockerfiles | `app/Dockerfile.basic` → `app/Dockerfile` → `app/Dockerfile.multistage`, `.dockerignore` | Layers, caching, small and secure images |
| 03 container lifecycle | `app/Dockerfile` (`HEALTHCHECK`) | start/stop/restart policies, health |
| 04 volumes & storage | `/notes` endpoint | Data that survives a container being deleted |
| 05 networking | `/` shows the hostname | Container DNS, port mapping |
| 06 Docker Compose | `compose/docker-compose.yml` (web + redis), `compose/nginx/nginx.conf` | Multi-container apps, `/visits` counter |
| 07 registry & publishing | (none) | Tagging and pushing images |
| 08 build & deploy | `scripts/deploy.sh` | Deploying a version and rolling back |

6. Deep notes: `devops-learning-series/docs/modules/01-docker/architecture.md` → `troubleshooting.md` → `interview-questions.md`

**Hands-on (beyond the labs):**
- Build all three Dockerfiles and compare image sizes with `docker images`. Explain why multistage is smaller.
- Delete the container and show that notes survive only when a volume is used.
- Scale `web` to 3 in Compose and refresh `/` to see different hostnames.

**Milestone:**
- [ ] I can write a Dockerfile for a Python app from memory.
- [ ] I can explain image vs container, volume vs bind mount, and how containers find each other by name.
- [ ] I can answer every question in `modules/01-docker/interview-questions.md`.

---

## Stage 3: DevOps practices, POC-02 (2 weeks)

**Folder:** `devops-learning-series/02-devops-poc/`

**Before you start:** Stage 2 done. Git basics: commit, branch, merge, pull request.

**Architecture:**

```mermaid
flowchart TB
    subgraph SRC["Source control (module 02)"]
        BR[feature branch] -->|PR template · git hooks| MAIN[main]
        MAIN --> GHA[".github/workflows/ci.yml<br/>scripts/ci.sh: lint + tests"]
    end
    subgraph BUILD["Build + deploy (modules 03–04)"]
        BLD["scripts/build.sh<br/>image tagged with VERSION"] --> DEP["scripts/deploy.sh &lt;env&gt;"]
        ENV["environments/<br/>dev · qa · prod .env"] -.->|same image,<br/>different config| DEP
        DEP --> SMK[scripts/smoke_test.sh] --> STAT[scripts/status.sh]
    end
    subgraph RUN["Where the app runs"]
        APP["app container<br/>app.py · config.py<br/>metrics.py → /metrics<br/>logging_config.py → JSON logs"]
        K8S["Kubernetes (module 08)<br/>k8s/base: Deployment · Service · ConfigMap<br/>k8s/overlays/dev · qa · prod (Kustomize)"]
        TF["Terraform (module 05)<br/>docker provider: network · image · container"]
    end
    subgraph MON["Monitoring (module 06) — monitoring/"]
        PROM[(Prometheus :9090<br/>scrape + alert-rules.yml)] --> GRAF[Grafana :3000<br/>provisioned dashboard]
    end
    MAIN --> BLD
    DEP --> APP
    BLD -.->|kubectl apply -k| K8S
    TF -.->|terraform apply| APP
    APP -->|/metrics| PROM
```

**Read the theory and do the matching files side by side.** Follow the modules in `devops-learning-series/docs/modules/02-devops/` in number order:

| # | Module to read | Files to open in `02-devops-poc/` | Hands-on |
|---|---|---|---|
| 00 | `00-requirements.md` | `README.md` | Install tools |
| 01 | `01-devops-fundamentals.md` | (none) | Write the DevOps lifecycle in your own words |
| 02 | `02-git-github-workflows.md` | `.github/pull_request_template.md`, `scripts/install-git-hooks.sh`, `.github/workflows/ci.yml`, `VERSION` | Make a feature branch, a PR and a version bump |
| 03 | `03-build-and-deploy-automation.md` | `scripts/build.sh` → `ci.sh` → `deploy.sh` → `smoke_test.sh` → `status.sh` | Run the scripts in this order |
| 04 | `04-environments-and-configuration.md` | `environments/dev|qa|prod.env.example`, `app/config.py`, `app/tests/test_config.py` | Deploy the same image to dev and prod with different config |
| 05 | `05-infrastructure-as-code.md` | `infra/terraform/variables.tf` → `main.tf` → `outputs.tf` → `terraform.tfvars.example` | `terraform init`, `plan`, `apply`, `destroy` |
| 06 | `06-monitoring-and-logging.md` | `app/metrics.py`, `app/logging_config.py`, `monitoring/prometheus/prometheus.yml`, `alert-rules.yml`, `monitoring/grafana/…`, `monitoring/generate_traffic.sh` | Start the monitoring stack, generate traffic, watch the Grafana dashboard, trigger an alert |
| 07 | `07-application-troubleshooting.md` | `docker-compose.yml` | Break something on purpose and find it from logs/metrics |
| 08 | `08-kubernetes-fundamentals.md` | `k8s/base/deployment.yaml` → `service.yaml` → `configmap.yaml` → `kustomization.yaml` → `k8s/overlays/dev|qa|prod/` | `kubectl apply -k k8s/overlays/dev`; kill a pod and watch it come back |

Then: `modules/02-devops/architecture.md`, `troubleshooting.md`, `interview-questions.md`.

**Milestone:**
- [ ] I can explain "build once, deploy many" (one image, different config per environment).
- [ ] I can explain what Terraform `plan` shows and why it's safe.
- [ ] I can explain Deployment, Pod, Service and ConfigMap, and what Kustomize overlays do.
- [ ] I can explain the path of a metric: app → Prometheus → Grafana → alert.

---

## Stage 4: Jenkins, POC-03 (1.5 weeks)

**Folder:** `devops-learning-series/03-jenkins-poc/`

**Before you start:** Stages 2–3 done. Jenkins runs **in Docker** here, on port 8080. Keep it running; POC-04 uses it.

**Architecture** (from `docker-compose.yml` and `scripts/create-local-repo.sh`):

```mermaid
flowchart LR
    DEV([You: git push local main]) --> BARE[("../git-server/&lt;name&gt;.git<br/>bare repo = your local 'GitHub'")]
    BARE -->|"hooks/post-receive<br/>notifies Jenkins (local webhook)"| CTRL
    subgraph COMPOSE["docker compose — project jenkins-lab"]
        CTRL["jenkins controller :8080<br/>UI · schedules jobs<br/>jenkins_home volume = ALL state"]
        AG["agent (profile: agent)<br/>runs builds, connects by WebSocket"]
        SMEE["smee (profile: webhook)<br/>relays GitHub webhooks — Part B"]
    end
    CTRL -->|"reads /git (read-only mount)"| BARE
    CTRL --> AG
    CTRL -->|/var/run/docker.sock| DOCKER[(Docker on your PC<br/>builds + runs app images)]
    GH[(GitHub, optional)] -.-> SMEE -.-> CTRL
```

**The freestyle job chain** (each job triggers the next):

```mermaid
flowchart LR
    J1[01 validate<br/>and lint] --> J2[02 unit<br/>testing] --> J3[03 code<br/>coverage] --> J4[04 documentation] --> J5[05 build<br/>image] --> J6[06 deploy<br/>and verify]
```

**Open these files, in this order:**
1. `03-jenkins-poc/README.md` → `docs/guides/POC-3-Guide-Jenkins.md` → `docs/runbooks/POC-3-Runbook-Jenkins.md`
2. `jenkins/Dockerfile` + `jenkins/plugins.txt`: Jenkins built as an image with plugins pre-installed.
3. `jenkins/agent/Dockerfile`: a build agent (a worker machine for Jenkins).
4. `docker-compose.yml`: starts Jenkins (and agent).
5. `scripts/create-local-repo.sh`: makes a **local Git server**, so you don't need GitHub.
6. **Freestyle jobs**, in order: `freestyle-jobs/01-validate-and-lint.sh` → `02-unit-testing.sh` → `03-code-coverage.sh` → `04-documentation.sh` → `05-build-image.sh` → `06-deploy-and-verify.sh`. These are chained jobs (one triggers the next).
7. **Pipeline scripts**, in order: `pipelines/01-hello-world.groovy` → `02-parameters-and-environment.groovy` → `03-agents-and-labels.groovy` → `04-parallel-retry-post.groovy` → `05-credentials.groovy` → `06-manual-approval.groovy`
8. `Jenkinsfile`: the same as a "pipeline as code" file stored in the repo.

Module notes to read alongside: `docs/modules/03-jenkins/01` → `09` in order, then `interview-questions.md`. (`04`–`06` cover GitHub webhooks and PR builds: optional "Part B".)

**Hands-on:**
- Create each freestyle job and chain them.
- Paste each `.groovy` file into a new pipeline job and run it. For each, write one sentence: "this teaches …".
- Make a test fail on purpose and read the console log to find it.

**Milestone:**
- [ ] I can explain Freestyle job vs Pipeline vs Jenkinsfile.
- [ ] I can explain controller vs agent, and why credentials must never be printed.
- [ ] I can write a 4-stage declarative Jenkinsfile from memory.

---

## Stage 5: End-to-end CI/CD, POC-04 (2 weeks) ★

**Folder:** `devops-learning-series/04-cicd-poc/`. This is the flagship. Lead with it in interviews.

**Before you start:** Jenkins from Stage 4 running on `:8080`; Docker; a local Kubernetes cluster.

### 5.1 The pipeline (from `Jenkinsfile`)

```mermaid
flowchart TB
    TRIG(["git push → post-receive hook (or GitHub webhook)"]) --> S1[1 Checkout]
    S1 --> S2[2 Install Dependencies] --> S3[3 Build] --> S4[4 Unit Tests]
    S4 --> Q
    subgraph Q["5 Code Quality — in parallel"]
        direction LR
        Q1[flake8<br/>lint] ~~~ Q2[bandit<br/>security] ~~~ Q3[hadolint<br/>Dockerfile] ~~~ Q4[kubeconform<br/>K8s manifests]
    end
    Q --> S6[6 Docker Build] --> S7["7 Docker Tag<br/>VERSION-build-gitSHA<br/>e.g. 1.0.0-7-a1b2c3d"]
    S7 --> BR{main branch<br/>and not a PR?}
    BR -->|no| STOP([stop after image build])
    BR -->|yes| S8["8 Push Image<br/>registry localhost:5000"]
    S8 --> S9{"9 Deploy<br/>DEPLOY_TARGET"}
    S9 -->|docker| DK["scripts/deploy_docker.sh<br/>app on :8000"]
    S9 -->|kubernetes| KS["scripts/deploy_k8s.sh<br/>NodePort :30090"]
    DK --> S10
    KS --> S10
    S10{"10 Health Check<br/>scripts/health_check.sh"}
    S10 -->|pass| OK([SUCCESS: deployed + verified])
    S10 -->|fail| S11["11 Failure handling<br/>post { failure }"]
    S9 -.->|deploy fails| S11
    S11 --> S12["12 Rollback<br/>rollback_docker.sh / rollback_k8s.sh<br/>→ previous tag, re-check health"]
    MAN(["Manual rollback:<br/>ROLLBACK_TO_TAG=&lt;old tag&gt;"]) -.-> S9
```

### 5.2 Files, in this order

| # | File | What to understand |
|---|---|---|
| 1 | `README.md` | Goal and the 12 stages |
| 2 | `docs/modules/04-cicd/01-architecture.md` → `02-setup.md` | The design and setup |
| 3 | `app/app.py`, `app/tests/test_app.py`, `app/setup.cfg` | The app under test; lint config |
| 4 | `VERSION` | Where the version number comes from |
| 5 | `Jenkinsfile` | **The main file.** Read it with `modules/04-cicd/03-pipeline-stages.md` open |
| 6 | `infra/docker-compose.registry.yml` + module `04-registry-and-tagging.md` | Local registry; tag = version + build number + git SHA |
| 7 | `scripts/deploy_docker.sh` → `scripts/deploy_k8s.sh` + module `05-deployment-docker-and-kubernetes.md` | Two deploy targets |
| 8 | `k8s/namespace.yaml` → `configmap.yaml` → `deployment.yaml` → `service.yaml` | What gets deployed to Kubernetes |
| 9 | `scripts/health_check.sh` → `rollback_docker.sh` → `rollback_k8s.sh` + module `06-health-checks-failure-rollback.md` | How failure is detected and undone |
| 10 | `monitoring/` + module `07-monitoring.md` | Prometheus after deploy |
| 11 | `.github/workflows/publish-dockerhub.yml` + module `08-github-actions-and-secrets.md` | The same idea in GitHub Actions, with secrets (optional) |

### 5.3 Hands-on
- Run the full pipeline green.
- Change the app, bump `VERSION`, push to the local repo, watch a new image deploy.
- **Break it:** run the job with the parameter `SIMULATE_BAD_RELEASE = true` (it builds an image whose `/health` fails). Watch the health check fail and the rollback restore the previous version. This is your best interview story.
- **Manual rollback:** run the job with `ROLLBACK_TO_TAG` set to an older tag. It skips the build and redeploys that tag.
- Add a new parallel stage (e.g. `pip-audit` for dependency vulnerabilities).

**Milestone:**
- [ ] I can draw all 12 stages from memory and say why each exists.
- [ ] I triggered and explained an automatic rollback.
- [ ] I can compare Jenkins with GitHub Actions.
- [ ] I can answer every question in `modules/04-cicd/interview-questions.md`.

---

## Stage 6: Azure fundamentals (3–4 days, still free)

**Folder:** `azure-learning-series/`

**Open these files, in this order:**
1. [azure-learning-series/README.md](azure-learning-series/README.md): note the **status**: everything local was tested, but the Azure steps haven't been run against a live subscription yet. Your first run is that test.
2. `azure-learning-series/docs/00-Start-Here.md`
3. `azure-learning-series/docs/00-Azure-Glossary.md`: subscription, resource group, region, VNet, subnet, NSG, public IP.
4. `azure-learning-series/docs/conventions/cost-guardrails.md`: **read before creating anything. Azure is not free.**
5. `azure-learning-series/docs/conventions/naming-and-tagging.md`

**Milestone:**
- [ ] I can explain subscription → resource group → resources.
- [ ] I know the cost rules: auto-shutdown, budget alert, one-command teardown.

---

## Stage 7: Azure VM end to end, POC-1 (2–3 weeks)

**Folder:** `azure-learning-series/01-azure-vm-poc/`

### 7.1 Architecture: 4 layers

| Layer | Folder | What it is |
|---|---|---|
| 1 | `infra/` | Azure resources: resource group, VNet, NSG, VM, auto-shutdown, alerts, snapshot |
| 2 | `host/` | The VM's operating system: Docker, SSH hardening, OS updates, swap |
| 3 | `platform/` | Caddy reverse proxy (the **only** container with public ports), HTTP or HTTPS |
| 4 | `sample-app/` | web (Flask + gunicorn) + worker + queue (Redis) + db (PostgreSQL) |

Layers 1–3 are reusable for **any** app (`docs/bring-your-own-app.md`).

**Architecture diagram** (names from `infra/azure-cli/vars.env.example`, `03-nsg.sh` and the compose files):

```mermaid
flowchart TB
    YOU([You + teammates<br/>browser · SSH]) --> PIP
    LE([Let's Encrypt]) -.->|HTTP-01 challenge :80| PIP
    subgraph AZ["Azure subscription"]
        subgraph RG["Resource group (LAYER 1 — infra/azure-cli/)"]
            PIP["Public IP + DNS label"]
            NSG{{"NSG rules<br/>300: SSH 22 — your IP only<br/>310: app port (HTTP 8080) — your IP only<br/>320/330: 80 + 443 — HTTPS mode only"}}
            subgraph VNET["VNet"]
                subgraph SAPP["subnet snet-app 10.10.1.0/24"]
                    subgraph VM["Ubuntu VM (LAYER 2 — host/: Docker, SSH hardening, updates, swap)"]
                        subgraph EDGE["docker network: edge"]
                            PX["proxy — Caddy (LAYER 3)<br/>only container with host ports"]
                        end
                        WEB["web — Flask + gunicorn<br/>(on edge + backend)"]
                        subgraph BACK["docker network: backend (internal: no internet)"]
                            Q[(queue — Redis)]
                            DB[(db — PostgreSQL)]
                            WK["worker (no port)"]
                        end
                    end
                end
                SDATA["subnet snet-data 10.10.2.0/24<br/>reserved for later POCs"]
            end
            MON["Monitoring alerts · auto-shutdown<br/>disk snapshot"]
        end
    end
    PIP --> NSG --> PX
    PX --> WEB
    WEB -->|enqueue job| Q
    WEB --> DB
    Q --> WK
    WK --> DB
    MON -.-> VM
```

### 7.2 Step A: run everything locally first (free)

1. `README.md` → `docs/architecture.md`
2. `sample-app/sampleapp/web.py` → `jobqueue.py` → `worker.py` → `processing.py` → `store.py` → `config.py`. Follow one job: submitted on the web page → queued in Redis → picked up by the worker → saved in PostgreSQL.
3. `sample-app/Dockerfile`, `gunicorn.conf.py`, `compose.app.yaml`
4. `platform/compose.proxy.yaml` → `compose.http.yaml` → `caddy/http.Caddyfile` → `caddy/common.caddy`
5. `ops/compose.ps1` (how the compose files are combined), `ops/smoke-test.sh`, `ops/status.sh`

```powershell
cd azure-learning-series\01-azure-vm-poc
Copy-Item .env.example .env     # set the two passwords
.\ops\compose.ps1 up -d --build --wait
```
- Submit jobs in the browser. Stop the worker; jobs pile up in the queue. Start it; they drain.
- Run `ops/backup.sh`, delete data, run `ops/restore.sh`.

### 7.3 Step B: build it in Azure

Follow `azure-learning-series/docs/guides/POC-1-Guide-Azure-VM.md` (understand) and `docs/runbooks/POC-1-Runbook-Azure-VM.md` (do). The scripts run **in number order**, and each has a matching doc:

| Script (`infra/azure-cli/`) | Doc (`docs/`) |
|---|---|
| `vars.env.example`, `_common.sh`, `shared/scripts/az-preflight.sh` | `00-requirements.md` |
| `01-resource-group.sh` | `01-subscription-and-resource-group.md` |
| `02-network.sh`, `03-nsg.sh`, `update-my-ip.sh` | `02-networking.md` |
| `04-vm.sh`, `infra/cloud-init/docker-host.yaml` | `03-vm-provisioning-and-sizing.md` |
| `host/harden-ssh.sh`, `os-updates.sh`, `swap.sh` | `04-os-and-ssh.md` |
| `host/install-docker.sh` | `05-docker-on-the-vm.md` |
| `ops/package.ps1`, `ops/sync.ps1`, `ops/deploy.sh`, `ops/install-release.sh` | `06-deployment-and-reverse-proxy.md` |
| `platform/compose.https.yaml`, `caddy/https.Caddyfile` | `07-domain-and-https.md` |
| (compose networks `edge` / `backend`) | `08-container-networking.md`, `09-multi-user-access.md` |
| `06-monitoring-alerts.sh`, `ops/status.sh` | `10-monitoring-logging-health.md` |
| `ops/backup.sh`, `ops/restore.sh`, `08-snapshot.sh` | `11-backup-recovery-storage.md` |
| (all layers) | `12-security-best-practices.md` |
| `05-auto-shutdown.sh`, `07-lifecycle.sh`, `shared/scripts/billing-check.sh` | `13-cost-and-vm-lifecycle.md` |
| `/api/slow` endpoint | `14-troubleshooting-and-performance.md` |
| `99-teardown.sh`, `shared/scripts/cleanup-rg.sh` | `15-cleanup-and-decommission.md` |

**Always run `99-teardown.sh` when you finish a session**, or at least deallocate the VM.

Then read `docs/case-study-multi-container-app.md` and `docs/reference/azure-vm-beginner-guide.md` (a real deployment, anonymised), and `docs/interview-questions.md`.

**Milestone:**
- [ ] The app runs locally and passes the smoke test.
- [ ] I built the VM in Azure, reached the app from my browser, and **tore it all down**.
- [ ] I can explain why only Caddy has public ports and why the NSG allows only my IP.
- [ ] I recorded the first live run in the runbook checklist.

---

## Stage 8: Enablement kit (optional, 3–4 weeks)

**Folder:** `azure-learning-series/enablement-kit/`. Start with `enablement-kit/README.md` and `enablement-kit/docs/DevOps-Learning-Map.pdf`.

Suggested order (builds on what you know): **04 Docker** → **03 AKS** → **01 Azure Networking** → **05 Azure Monitoring & Storage** → **02 AWS Networking** → **06 Serverless**. For each: study guide PDF → 5 scenario runbooks → Interview Q&A PDF. Track progress in the table in `enablement-kit/README.md`.

---

## Final milestone: interview readiness

You're ready when you can do all of these **without looking**:

- [ ] Draw "code to running app" and point to the POC that implements each box.
- [ ] Walk through the 12-stage pipeline and explain the rollback story with a real example.
- [ ] Explain Docker image layers, multistage builds, volumes and container networking.
- [ ] Explain Kubernetes Deployment/Service/ConfigMap and how self-healing works.
- [ ] Explain the 4-layer Azure VM design, its security (NSG, SSH hardening, reverse proxy) and its cost controls.
- [ ] Answer: *"How do you deploy safely?"*, *"What happens when a deployment fails?"*, *"How do you manage config across dev/qa/prod?"*, *"How do you keep secrets out of the pipeline?"*, *"How do you monitor an app after release?"*
