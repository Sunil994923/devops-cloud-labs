# Complete implementation guide · from clone to CI/CD

> One beginner-friendly walkthrough of the whole series: what each repository folder implements, exact local setup, the step sequence for every POC, how the pieces connect, how to validate, and where every guide and runbook lives.

**Series:** DEVOPS LEARNING SERIES · COMPLETE IMPLEMENTATION GUIDE

- **Repository:** [https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series) (private monorepo)
- **Who this is for:** Someone cloning for the first time who wants to reproduce every hands-on POC locally
- **Lab workspace:** `C:\Sunil\devops-labs\` — copy each POC here; do **not** `git init` inside the monorepo for labs
- **Companion index:** [00-Start-Here.md](00-Start-Here.md) — short learning-path map
- **Cost / mode:** Fully local · free tools · no cloud required for the default path


## Related documents

- **Short index:** [00-Start-Here.md](00-Start-Here.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/00-Start-Here.md)
- **Start POC 1 Guide:** [guides/POC-1-Guide-Docker.md](guides/POC-1-Guide-Docker.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/guides/POC-1-Guide-Docker.md)
- **Series index:** [00-Start-Here.md](00-Start-Here.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/00-Start-Here.md)
- **Monorepo root:** [../](../) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series)

## Contents

- [1. How to use this document](#1-how-to-use-this-document)
- [2. Prerequisites and one-time local setup](#2-prerequisites-and-one-time-local-setup)
  - [2.1 Software to install](#21-software-to-install)
  - [2.2 Ports you will use](#22-ports-you-will-use)
- [3. Clone the monorepo and prepare lab folders](#3-clone-the-monorepo-and-prepare-lab-folders)
- [4. How everything works together](#4-how-everything-works-together)
- [5. Document map (guides, runbooks, modules)](#5-document-map-guides-runbooks-modules)
- [6. POC 1 · Docker — what was implemented](#6-poc-1-docker-what-was-implemented)
  - [6.1 Purpose](#61-purpose)
  - [6.2 What you build](#62-what-you-build)
  - [6.3 Step sequence](#63-step-sequence)
  - [6.4 Local setup commands](#64-local-setup-commands)
  - [6.5 Validation](#65-validation)
- [7. POC 2 · DevOps practices — what was implemented](#7-poc-2-devops-practices-what-was-implemented)
  - [7.1 Purpose](#71-purpose)
  - [7.2 What you build](#72-what-you-build)
  - [7.3 Step sequence](#73-step-sequence)
  - [7.4 Local setup commands](#74-local-setup-commands)
  - [7.5 Validation](#75-validation)
- [8. POC 3 · Jenkins + local Git — what was implemented](#8-poc-3-jenkins-local-git-what-was-implemented)
  - [8.1 Purpose](#81-purpose)
  - [8.2 What you build](#82-what-you-build)
  - [8.3 Step sequence](#83-step-sequence)
  - [8.4 Local setup commands](#84-local-setup-commands)
  - [8.5 Validation](#85-validation)
- [9. POC 4 · End-to-end CI/CD — what was implemented](#9-poc-4-end-to-end-cicd-what-was-implemented)
  - [9.1 Purpose](#91-purpose)
  - [9.2 What you build](#92-what-you-build)
  - [9.3 Step sequence](#93-step-sequence)
  - [9.4 Local setup commands](#94-local-setup-commands)
  - [9.5 Validation](#95-validation)
- [10. Full-series validation checklist](#10-full-series-validation-checklist)
- [11. Troubleshooting (series-wide)](#11-troubleshooting-series-wide)
- [12. Clean up](#12-clean-up)
- [13. What to open next](#13-what-to-open-next)


# 1. How to use this document

This guide is the **single entry point** for reproducing the DevOps Learning Series. The monorepo already contains four POC folders and eight deep-dive Markdown docs (four Guides + four Runbooks). Use this master guide for the big picture and the ordered checklist; open the linked Guide/Runbook when you need theory detail or screen-by-screen commands.

1. Read **section 2** and install prerequisites once.
2. Clone the monorepo (section 3), then **copy** each POC into `C:\Sunil\devops-labs` before working.
3. Complete POCs **1 → 2 → 3 → 4** in order. POC 4 needs Jenkins from POC 3 still running.
4. For each POC: skim purpose here → open the **Guide** for theory → follow the **Runbook** for commands → run the validation checklist.
5. If something fails, jump to **section 9 Troubleshooting**.

> **NOTE:** Archived standalone repos (`docker-hands-on-poc`, etc.) are read-only history. **All current work lives in** [https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series).


# 2. Prerequisites and one-time local setup


## 2.1 Software to install

| Tool | Why | Check |
| --- | --- | --- |
| Windows 10/11 | Target OS for these labs | — |
| Docker Desktop (WSL 2) | Containers, Compose, local registry, Jenkins image | `docker version` shows Client **and** Server |
| Git for Windows / Git Bash | All lab shells; LF line endings for scripts | `git --version` |
| Python 3.12+ (optional) | Run unit tests without Docker | `python --version` |

- Start **Docker Desktop** and wait until the engine is running before any lab.
- In **every** Git Bash session, stop path mangling:
- `export MSYS_NO_PATHCONV=1`
- Keep this export in your session (or add it to `~/.bashrc`).


## 2.2 Ports you will use

| Port | Service |
| --- | --- |
| 5000 | POC 1 single-container app (also used later by local registry — stop one before the other) |
| 8080 | POC 1 Compose nginx **or** POC 3/4 Jenkins (not both at once) |
| 8001 / 8002 / 8003 | POC 2 app in dev / qa / prod |
| 5001 | POC 3 Jenkins-deployed demo app |
| 5000 | POC 4 local Docker registry (`localhost:5000`) |
| 8000 | POC 4 pipeline-deployed app |
| 9090 / 3000 | POC 2 Prometheus / Grafana |
| 9091 | POC 4 optional Prometheus |

> **WATCH OUT:** Port clashes are the most common beginner failure. Before POC 3, stop the POC 1 Compose stack (`docker compose down`). Before POC 4 registry on `:5000`, stop any POC 1 app still bound to `:5000`.


# 3. Clone the monorepo and prepare lab folders

```
# PowerShell or Git Bash
git clone https://github.com/Sunil994923/devops-cloud-labs.git
cd devops-cloud-labs/devops-learning-series

# Create lab root once
mkdir -p /c/Sunil/devops-labs   # Git Bash
# mkdir C:\Sunil\devops-labs   # PowerShell
```

Browse the code on GitHub: [devops-learning-series](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series). Root README: [README.md](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/README.md).

> **CHECK:** You can open `docs/` and see this master guide plus `guides/` and `runbooks/`.


# 4. How everything works together

```text
Diagram (nodes):
  [clone] Monorepo / (source of truth)
  [lab] devops-labs / copies
  [d] 1 Docker
  [v] 2 DevOps
  [j] 3 Jenkins
  [c] 4 CI/CD
Edges:
  clone -> lab
  lab -> d
  d -> v
  v -> j
  j -> c
```
*Clone once → copy each POC to devops-labs → complete in order.*

- **Monorepo** = Markdown docs + validated code (+ optional `tools/pdf-generator`). Pull updates from GitHub here.
- **Lab copy** = where you `git init`, create bare remotes, and run deploys (avoids nesting remotes inside the monorepo).
- **POC 3 Jenkins** stays up and becomes the CI engine for **POC 4**.
- **Local Git server** (`../git-server/*.git` + post-receive hook) is the free local stand-in for GitHub webhooks.


# 5. Document map (guides, runbooks, modules)

Full hub on GitHub: [docs/README.md](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/README.md) — lists every guide, runbook, and Markdown module. Browse notes under [docs/modules/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/docs/modules) (same content as each POC’s `docs/` folder, gathered in one place).

| POC | Code folder | Guide (theory) | Runbook (do it) | Markdown modules |
| --- | --- | --- | --- | --- |
| 1 Docker | [01-docker-poc](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/01-docker-poc) | [POC-1-Guide-Docker.md](guides/POC-1-Guide-Docker.md) | [POC-1-Runbook-Docker.md](runbooks/POC-1-Runbook-Docker.md) | [01-docker/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/docs/modules/01-docker) |
| 2 DevOps | [02-devops-poc](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/02-devops-poc) | [POC-2-Guide-DevOps.md](guides/POC-2-Guide-DevOps.md) | [POC-2-Runbook-DevOps.md](runbooks/POC-2-Runbook-DevOps.md) | [02-devops/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/docs/modules/02-devops) |
| 3 Jenkins | [03-jenkins-poc](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/03-jenkins-poc) | [POC-3-Guide-Jenkins.md](guides/POC-3-Guide-Jenkins.md) | [POC-3-Runbook-Jenkins.md](runbooks/POC-3-Runbook-Jenkins.md) | [03-jenkins/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/docs/modules/03-jenkins) |
| 4 CI/CD | [04-cicd-poc](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/04-cicd-poc) | [POC-4-Guide-CICD.md](guides/POC-4-Guide-CICD.md) | [POC-4-Runbook-CICD.md](runbooks/POC-4-Runbook-CICD.md) | [04-cicd/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/docs/modules/04-cicd) |

Short index: [00-Start-Here.md](00-Start-Here.md). Example — the POC 4 notes you saw in the archived repo (`00-requirements.md` … `08-github-actions-and-secrets.md`) are here: [docs/modules/04-cicd/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/docs/modules/04-cicd).


# 6. POC 1 · Docker — what was implemented

Folder: [01-docker-poc](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/01-docker-poc). Guide: [POC-1-Guide-Docker.md](guides/POC-1-Guide-Docker.md). Runbook: [POC-1-Runbook-Docker.md](runbooks/POC-1-Runbook-Docker.md).


## 6.1 Purpose

Teach Docker from first principles: images vs containers, layers, volumes, networks, Compose, registries, multi-stage builds, and a deploy script with health check + automatic rollback.


## 6.2 What you build

- Flask API — [app/app.py](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/01-docker-poc/app/app.py)
- Dockerfiles basic / optimized / multi-stage — [app/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/01-docker-poc/app)
- Compose stack nginx + app replicas + Redis — [compose/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/01-docker-poc/compose)
- Deploy + rollback — [scripts/deploy.sh](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/01-docker-poc/scripts/deploy.sh)
- Eight labs — [labs/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/01-docker-poc/labs)


## 6.3 Step sequence

1. Copy folder to `C:\Sunil\devops-labs\01-docker-poc`.
2. Verify Docker: `docker version`, run `hello-world`.
3. Build `Dockerfile.basic` then optimized image; compare sizes.
4. Run on `:5000`, exercise lifecycle, volumes, networks.
5. Bring up Compose (`:8080`), scale, tear down.
6. Tag/push to a local registry (optional Docker Hub Part B).
7. Multi-stage build; `bash scripts/deploy.sh docker-poc:1.0`; simulate bad image and confirm rollback.


## 6.4 Local setup commands

```
export MSYS_NO_PATHCONV=1
cp -r /c/Sunil/my_github/devops-learning-series/01-docker-poc /c/Sunil/devops-labs/
cd /c/Sunil/devops-labs/01-docker-poc

docker build -t docker-poc:1.0 app
bash scripts/deploy.sh docker-poc:1.0
# wait until healthy, then:
curl.exe http://localhost:5000/

cd compose && docker compose up -d --build
curl.exe http://localhost:8080/visits
docker compose down -v
```


## 6.5 Validation

> **CHECK:** `docker inspect` shows **healthy**. Bad tag (`alpine` retagged) fails health and **rolls back**. Compose `/visits` increments.


# 7. POC 2 · DevOps practices — what was implemented

Folder: [02-devops-poc](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/02-devops-poc). Guide: [POC-2-Guide-DevOps.md](guides/POC-2-Guide-DevOps.md). Runbook: [POC-2-Runbook-DevOps.md](runbooks/POC-2-Runbook-DevOps.md).


## 7.1 Purpose

Practice the DevOps loop locally: Git with a bare remote, a pre-push CI gate, build-once/deploy-many across dev/qa/prod, secrets, Terraform, Prometheus/Grafana, troubleshooting drills, and Kubernetes manifests.


## 7.2 What you build

- Task Tracker API + config/metrics — [app/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/02-devops-poc/app)
- `scripts/ci.sh` + install-git-hooks — [scripts/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/02-devops-poc/scripts)
- Environments — [environments/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/02-devops-poc/environments)
- Terraform — [infra/terraform/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/02-devops-poc/infra/terraform)
- Monitoring — [monitoring/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/02-devops-poc/monitoring)
- Kubernetes base + overlays — [k8s/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/02-devops-poc/k8s)


## 7.3 Step sequence

1. Copy to `devops-labs/02-devops-poc` (+ `git-server`).
2. Init Git, create bare remote, install pre-push hook, push (CI must pass).
3. Prove a broken test is **blocked** by the hook.
4. `bash scripts/build.sh` then `deploy.sh` to dev and qa (same image tag).
5. Prod fails without real secret; set secret; redeploy; toggle feature flag.
6. Terraform init/plan/apply/drift/destroy via official Terraform image.
7. Start Prometheus + Grafana; trace a request in JSON logs.
8. Optional: render/validate Kubernetes with kustomize/kubeconform.


## 7.4 Local setup commands

```
export MSYS_NO_PATHCONV=1
cp -r /c/Sunil/my_github/devops-learning-series/02-devops-poc /c/Sunil/devops-labs/
mkdir -p /c/Sunil/devops-labs/git-server
cd /c/Sunil/devops-labs/02-devops-poc

bash scripts/build.sh
bash scripts/deploy.sh dev
bash scripts/smoke_test.sh http://localhost:8001
bash scripts/ci.sh
bash scripts/install-git-hooks.sh
```


## 7.5 Validation

> **CHECK:** Smoke test PASSED on `:8001`. Pre-push rejects a failing change. Terraform plan is empty after apply. `promtool` accepts config/rules when checked in the guide.


# 8. POC 3 · Jenkins + local Git — what was implemented

Folder: [03-jenkins-poc](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/03-jenkins-poc). Guide: [POC-3-Guide-Jenkins.md](guides/POC-3-Guide-Jenkins.md). Runbook: [POC-3-Runbook-Jenkins.md](runbooks/POC-3-Runbook-Jenkins.md).


## 8.1 Purpose

Run Jenkins in Docker with plugins as code, connect a **local bare Git repo** whose post-receive hook notifies Jenkins, and build a six-job Freestyle chain that deploys on every push. GitHub webhooks are optional Part B.


## 8.2 What you build

- Jenkins image — [jenkins/Dockerfile](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/jenkins/Dockerfile)
- Compose — [docker-compose.yml](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/docker-compose.yml)
- Local Git helper — [scripts/create-local-repo.sh](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/scripts/create-local-repo.sh)
- Six Freestyle scripts — [freestyle-jobs/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/03-jenkins-poc/freestyle-jobs)
- Declarative Jenkinsfile + pipeline examples — [Jenkinsfile](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/Jenkinsfile)


## 8.3 Step sequence

1. Copy to `devops-labs/03-jenkins-poc`. Free ports **8080** and **5001**.
2. `cp .env.example .env` → `docker compose up -d --build` → unlock Jenkins (plugins: None).
3. `bash scripts/create-local-repo.sh jenkins-poc` → `git remote add local …` → push.
4. Create Freestyle jobs 01→06 (Poll SCM empty on 01 only; each triggers the next).
5. Push a trivial commit; watch 01→06; `curl.exe http://localhost:5001/`.
6. Optionally create a Pipeline job from `Jenkinsfile`.
7. **Leave Jenkins running** for POC 4.


## 8.4 Local setup commands

```
export MSYS_NO_PATHCONV=1
cp -r /c/Sunil/my_github/devops-learning-series/03-jenkins-poc /c/Sunil/devops-labs/
cd /c/Sunil/devops-labs/03-jenkins-poc
cp .env.example .env
docker compose up -d --build
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
# Open http://localhost:8080

git init -b main && git add -A
git -c user.name=lab -c user.email=lab@local commit -m "initial"
bash scripts/create-local-repo.sh jenkins-poc
git remote add local ../git-server/jenkins-poc.git
git push -u local main
```


## 8.5 Validation

> **CHECK:** Push output includes `post-receive: Jenkins notified…`. Job 01 starts with *SCM change*. After 06: JSON on `:5001` with `Deployed by Jenkins!`.

> **NOTE:** If Jenkins checks out the **whole monorepo** instead of a lab copy, set Script Path to `devops-learning-series/03-jenkins-poc/Jenkinsfile` (learning path prefers the lab copy with Script Path `Jenkinsfile`).


# 9. POC 4 · End-to-end CI/CD — what was implemented

Folder: [04-cicd-poc](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/04-cicd-poc). Guide: [POC-4-Guide-CICD.md](guides/POC-4-Guide-CICD.md). Runbook: [POC-4-Runbook-CICD.md](runbooks/POC-4-Runbook-CICD.md).


## 9.1 Purpose

Capstone pipeline on **the same Jenkins**: dependencies → build → tests + coverage gate → quality gates → image → registry → deploy → health → automatic rollback. Prove a bad release rolls back and a manual `ROLLBACK_TO_TAG` works.


## 9.2 What you build

- 12-stage Jenkinsfile — [Jenkinsfile](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/Jenkinsfile)
- Local registry compose — [infra/docker-compose.registry.yml](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/infra/docker-compose.registry.yml)
- Deploy / health / rollback scripts — [scripts/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/04-cicd-poc/scripts)
- Optional K8s manifests — [k8s/](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/04-cicd-poc/k8s)


## 9.3 Step sequence

1. Confirm Jenkins from POC 3 at http://localhost:8080.
2. Copy to `devops-labs/04-cicd-poc`; start registry on `:5000`.
3. Create local Git remote `cicd-poc` (same hook pattern as POC 3).
4. New Pipeline job → SCM `file:///git/cicd-poc.git` → Script Path `Jenkinsfile` → Build Now.
5. Push a change; confirm green release on `:8000` and tags in the registry.
6. Build with `SIMULATE_BAD_RELEASE=true` → build FAILS, traffic stays on previous version.
7. Build with `ROLLBACK_TO_TAG=<good-tag>` → app serves that tag.
8. Optional: monitoring compose; optional Kubernetes target.


## 9.4 Local setup commands

```
export MSYS_NO_PATHCONV=1
cp -r /c/Sunil/my_github/devops-learning-series/04-cicd-poc /c/Sunil/devops-labs/
cd /c/Sunil/devops-labs/04-cicd-poc
cp .env.example .env
docker compose -f infra/docker-compose.registry.yml up -d

git init -b main && git add -A
git -c user.name=lab -c user.email=lab@local commit -m "initial"
bash scripts/create-local-repo.sh cicd-poc
git remote add local ../git-server/cicd-poc.git
git push -u local main

# After the Jenkins job exists:
curl.exe http://localhost:8000/
curl.exe http://localhost:5000/v2/cicd-demo-app/tags/list
```


## 9.5 Validation

> **CHECK:** Console shows coverage ≥ 80 % and quality Valid: 4. Healthy deploy on `:8000`. Bad release rolls back. Manual rollback tag matches `curl` JSON `version`.


# 10. Full-series validation checklist

| # | Check | Pass when |
| --- | --- | --- |
| 1 | Docker deploy + rollback | Healthy app; bad image restores previous |
| 2 | DevOps CI gate | Failing test cannot push; build/deploy/smoke OK |
| 3 | Jenkins Freestyle | Push → 01…06 → `:5001` shows commit |
| 4 | CI/CD pipeline | Green release; auto-rollback; manual tag rollback |

```
# Optional automated suite (from monorepo, Git Bash):
# Stop anything on 8080/5000 first.
bash tools/validate_all.sh /c/Sunil/devops-learning-series/_validate_scratch
```


# 11. Troubleshooting (series-wide)

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| `Bind … port is already allocated` | Compose/Jenkins/registry clash | Identify with `docker ps`; `compose down` or stop the other stack |
| Docker: no Server version | Desktop not running | Start Docker Desktop; retry |
| Git Bash rewrites `/git/...` paths | MSYS path conversion | `export MSYS_NO_PATHCONV=1` |
| Push: could not reach Jenkins | Jenkins down | `docker compose up -d` in POC 3 lab folder |
| Hook notified but job idle | Poll SCM / wrong URL | Job 01: Poll SCM empty; URL `file:///git/<name>.git` |
| `permission denied` on docker.sock | GID mismatch | Set `DOCKER_GID=0` in `.env` (Docker Desktop), recreate |
| Registry connection refused | Registry not up | Start `infra/docker-compose.registry.yml` |
| Health check HTTP 000 | App not reachable from Jenkins | Confirm host port; scripts use `host.docker.internal` |
| LF/CRLF script failures | Line endings | Respect `.gitattributes` (LF for `*.sh`, Dockerfiles, YAML) |


# 12. Clean up

```
# POC 4
docker rm -f cicd-demo-app 2>/dev/null
docker compose -f /c/Sunil/devops-labs/04-cicd-poc/infra/docker-compose.registry.yml down -v

# POC 3 (when finished with Jenkins)
cd /c/Sunil/devops-labs/03-jenkins-poc && docker compose down -v
docker rm -f jenkins-demo-app 2>/dev/null

# POC 2 / 1
docker compose -p devops-dev down 2>/dev/null
cd /c/Sunil/devops-labs/01-docker-poc/compose && docker compose down -v
```


# 13. What to open next

- Short map: [00-Start-Here.md](00-Start-Here.md)
- Begin hands-on: [POC 1 Runbook](runbooks/POC-1-Runbook-Docker.md) (theory: [POC 1 Guide](guides/POC-1-Guide-Docker.md))
- Series README: [README.md](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/README.md)
- Regenerate Markdown docs: [tools/pdf-generator](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/tools/pdf-generator) → `python export_md.py`

> **CHECK:** You can clone the monorepo, copy POC folders to `devops-labs`, and complete POCs 1–4 using only this guide plus the linked Guides and Runbooks — no external course required.
