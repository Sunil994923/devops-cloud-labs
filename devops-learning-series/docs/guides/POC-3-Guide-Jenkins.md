# POC 3 · Jenkins and Git integration

> Jenkins as code, a local Git server, and a git push that automatically lints, tests, builds, deploys and verifies the app. Branch builds, credentials, agents and triggers; GitHub optional.

**Series:** DEVOPS LEARNING SERIES · POC 3 OF 4 · LOCAL HANDS-ON GUIDE

- **Working folder:** `C:\Sunil\devops-labs\03-jenkins-poc`  (+ `C:\Sunil\devops-labs\git-server`)
- **Prerequisites:** POC 1 (Docker) completed; POC 2 recommended. Docker Desktop and Git Bash
- **Mode:** Fully local by default: a bare Git repository with a post-receive hook replaces GitHub webhooks. Part B (optional) connects a GitHub repository
- **Time:** About 5–7 hours
- **Status:** Written 2026-11-24. The Jenkins image, the push-triggered pipeline and local branch builds were executed while writing; all Jenkinsfiles pass the Jenkins declarative linter. The agent and the GitHub part were not executed.


## Related documents

- **Hands-on runbook (same POC):** [../runbooks/POC-3-Runbook-Jenkins.md](../runbooks/POC-3-Runbook-Jenkins.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/runbooks/POC-3-Runbook-Jenkins.md)
- **Previous: POC 2:** [../guides/POC-2-Guide-DevOps.md](../guides/POC-2-Guide-DevOps.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/guides/POC-2-Guide-DevOps.md)
- **Next: POC 4:** [../guides/POC-4-Guide-CICD.md](../guides/POC-4-Guide-CICD.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/guides/POC-4-Guide-CICD.md)
- **Series index:** [../00-Start-Here.md](../00-Start-Here.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/00-Start-Here.md)
- **Code folder:** [../../03-jenkins-poc/](../../03-jenkins-poc/) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/03-jenkins-poc)

## Contents

- [1. Introduction and objectives](#1-introduction-and-objectives)
  - [1.1 What this POC is about](#11-what-this-poc-is-about)
  - [1.2 What you will build](#12-what-you-will-build)
  - [1.3 Final demonstration](#13-final-demonstration)
  - [1.4 Learning objectives](#14-learning-objectives)
- [2. Theoretical concepts](#2-theoretical-concepts)
  - [2.1 Continuous integration and the role of Jenkins](#21-continuous-integration-and-the-role-of-jenkins)
  - [2.2 Jenkins architecture](#22-jenkins-architecture)
  - [2.3 Job types](#23-job-types)
  - [2.4 Declarative pipelines](#24-declarative-pipelines)
  - [2.5 How Git integration and triggers work](#25-how-git-integration-and-triggers-work)
  - [2.6 Credentials and security](#26-credentials-and-security)
- [3. Prerequisites and environment setup](#3-prerequisites-and-environment-setup)
  - [3.1 Create the folders](#31-create-the-folders)
- [4. Architecture and workflow](#4-architecture-and-workflow)
  - [4.1 Components and how they interact](#41-components-and-how-they-interact)
  - [4.2 The main pipeline](#42-the-main-pipeline)
  - [4.3 Folder structure](#43-folder-structure)
- [5. Step-by-step hands-on implementation](#5-step-by-step-hands-on-implementation)
  - [5.1 Jenkins as code](#51-jenkins-as-code)
  - [5.2 The sample application](#52-the-sample-application)
  - [5.3 The main Jenkinsfile](#53-the-main-jenkinsfile)
  - [5.4 Scripts](#54-scripts)
  - [5.5 Practice pipelines](#55-practice-pipelines)
  - [5.6 Repository files](#56-repository-files)
- [6. Execution and validation](#6-execution-and-validation)
  - [6.1 Start Jenkins and complete the setup wizard](#61-start-jenkins-and-complete-the-setup-wizard)
  - [6.2 Create the local Git repository and push the project](#62-create-the-local-git-repository-and-push-the-project)
  - [6.3 Jobs, agents and triggers](#63-jobs-agents-and-triggers)
  - [6.4 The main pipeline: triggered by git push](#64-the-main-pipeline-triggered-by-git-push)
  - [6.5 Build results, history and logs](#65-build-results-history-and-logs)
  - [6.6 Branch builds (local pull-request validation)](#66-branch-builds-local-pull-request-validation)
  - [6.7 Backup and restore Jenkins](#67-backup-and-restore-jenkins)
  - [6.8 Part B (optional): GitHub integration](#68-part-b-optional-github-integration)
- [7. Troubleshooting](#7-troubleshooting)
  - [7.1 Jenkins and Git integration](#71-jenkins-and-git-integration)
  - [7.2 Where to look](#72-where-to-look)
- [8. Real-world use cases](#8-real-world-use-cases)
- [9. Learning outcomes](#9-learning-outcomes)
  - [9.1 Interview questions this POC prepares you for](#91-interview-questions-this-poc-prepares-you-for)


# 1. Introduction and objectives


## 1.1 What this POC is about

**Jenkins** is an open-source automation server. Its main job in most companies is **continuous integration**: whenever someone changes the code in a Git repository, Jenkins fetches the change, builds it, runs the tests and reports the result, and often deploys it. The connection between the Git server and Jenkins is what makes this automatic.

In this POC you run Jenkins in Docker with all plugins defined as code, create a Git server on your own disk, and wire them together so that `git push` triggers a pipeline within seconds. The pipeline is defined in a `Jenkinsfile` stored next to the application code.


## 1.2 What you will build

| Part | What you build | Concept |
| --- | --- | --- |
| Jenkins as code | Custom Jenkins image (Python, Docker CLI, kubectl, plugins) + Compose file | Installation, architecture, reproducibility |
| Practice pipelines | Six small pipelines (parameters, agents, parallel, credentials, approval) | Jobs, executors, Declarative syntax |
| Local Git server | Bare repository with a `post-receive` hook that notifies Jenkins | Push-triggered builds without internet |
| Main pipeline | `Jenkinsfile`: checkout → venv → lint → tests (JUnit) → image → deploy → verify | Automated build, test and basic deployment |
| Branch builds | Multibranch Pipeline: every branch built and tested, only `main` deployed | Pull-request-style validation |
| Part B (optional) | GitHub repo, fine-grained token, webhook via smee.io, PR status checks | GitHub credentials, webhooks, PR builds |


## 1.3 Final demonstration

You change one line of the app, run `git commit` and `git push`. The push output prints `post-receive: Jenkins notified`, a build appears in Jenkins with the cause **Started by an SCM change**, the stages turn green, and `curl localhost:5001` returns JSON containing the commit you just pushed. Pushing a feature branch builds and tests it but does **not** deploy.


## 1.4 Learning objectives

1. Install and configure Jenkins reproducibly (Docker, plugins as code, persistent volume, backup).
2. Explain Jenkins architecture: controller, agents, executors, labels, jobs, builds, plugins, credentials.
3. Create Freestyle, Pipeline and Multibranch jobs; use manual, polling, cron and push triggers.
4. Connect Jenkins to a Git repository and trigger builds automatically on every push.
5. Write and explain a Declarative Jenkinsfile for automated build, test and deployment.
6. Build branches (and pull requests) without deploying them.
7. Store and use credentials safely; understand masking.
8. Read build history, console logs and test reports to troubleshoot failures.

> **NOTE:** POC 3 of 4. The Jenkins you build here is reused by POC 4 (end-to-end CI/CD), so keep it after finishing.


# 2. Theoretical concepts


## 2.1 Continuous integration and the role of Jenkins

**Continuous integration (CI)** means every change is merged often and verified automatically. A CI server watches the repository, runs the pipeline for each change and reports pass/fail back to the developer, ideally within minutes. Jenkins, GitHub Actions, GitLab CI and Azure Pipelines are CI servers; Jenkins is self-hosted and extended through about 2,000 plugins.


## 2.2 Jenkins architecture

```text
Diagram (nodes):
  [git] Git server / bare repo / GitHub
  [ui] Web UI + REST API / /git/notifyCommit
  [queue] Build queue
  [sched] Scheduler / labels → nodes
  [cred] Credentials / encrypted
  [home] JENKINS_HOME / jobs, builds, logs
  [exec0] Built-in node / 2 executors
  [agent] Agent / executor + workspace
  [docker] Docker host / images, app :5001
Edges:
  git -> ui (notify / webhook)
  ui -> queue
  queue -> sched
  sched -> agent (WebSocket)
  sched -> exec0
  exec0 -> docker (docker.sock)
```
*Figure 1. The controller schedules work; executors on nodes run it.*

| Component | What it is |
| --- | --- |
| Controller | The Jenkins server: UI, configuration, scheduling, storing results (formerly *master*) |
| Agent / node | A machine or container that runs build steps (formerly *slave*); the controller's own *built-in node* is also a node |
| Executor | One build slot on a node; N executors = N parallel builds |
| Label | Tag on a node (`python`, `linux`) used to choose where a stage runs |
| Workspace | Directory on the node where a build checks out and works on code |
| Job / project | Configured task: Freestyle, Pipeline, Multibranch Pipeline, Organization Folder |
| Build | One run of a job (#1, #2 ...) with console log, test results, artifacts |
| Pipeline / Jenkinsfile | The job's steps as Groovy-based code stored in the repository |
| Plugin | Extension that adds SCMs, steps, reports (Git, JUnit, Pipeline ...) |
| Credentials | Encrypted secrets referenced by ID and masked in logs |
| Trigger | What starts a build: manual, SCM change, cron, upstream job, API call |


## 2.3 Job types

| Type | Configured in | Use |
| --- | --- | --- |
| Freestyle | Web forms | Legacy simple jobs (not versioned) |
| Pipeline | Jenkinsfile (inline or from SCM) | One branch, one pipeline (Part A) |
| Multibranch Pipeline | Jenkinsfile in each branch | One sub-job per branch and pull request (Part A, 6.6) |
| Organization Folder | Scans a whole GitHub/GitLab organization | Every repo with a Jenkinsfile becomes a job |


## 2.4 Declarative pipelines

```
pipeline {                          // the whole pipeline
    agent any                       // where: any free executor
    options { timeout(time: 20, unit: 'MINUTES') }
    triggers { pollSCM('') }        // when: on SCM notification
    environment { APP_NAME = 'demo' }
    stages {
        stage('Test') {             // a named phase, shown in the UI
            steps { sh 'pytest' }   // what: steps run on the executor
            post { always { junit 'reports/*.xml' } }
        }
        stage('Deploy') {
            when { branch 'main' }  // condition
            steps { sh './deploy.sh' }
        }
    }
    post { failure { echo 'notify the team' } }
}
```

The Jenkinsfile is executed by the controller in a sandboxed **CPS** engine (so pipelines survive controller restarts); steps like `sh` run on the executor. **Declarative** syntax (above) is structured and validated before running; **Scripted** syntax (`node { ... }`) is plain Groovy. Quoting rule: `sh 'echo $VAR'` lets the shell expand variables (use this for secrets); `sh "echo ${env.VAR}"` lets Groovy interpolate first.


## 2.5 How Git integration and triggers work

| Trigger | Mechanism | Notes |
| --- | --- | --- |
| Manual | Build Now / Build with Parameters | Ad hoc runs |
| Push notification (used here) | Git server calls Jenkins → Jenkins polls only that repo → builds if new commits | Local: `post-receive` hook → `/git/notifyCommit`. GitHub: webhook → `/github-webhook/` |
| Poll SCM | Jenkins asks Git every N minutes | Works through firewalls; delayed and wasteful |
| Cron | `triggers { cron('H 2 * * *') }` | Nightly builds |
| Upstream | Another job finished | Chaining |
| Branch indexing | Multibranch scan discovers branches/PRs | Also triggered by notifications |

```text
Diagram (nodes):
  [dev] Developer / git push
  [bare] Bare repo / git-server/jenkins-poc.git
  [hook] hooks/post-receive / curl notifyCommit
  [jen] Jenkins / poll file:///git/...
  [build] Build #N / Started by an SCM change
  [app] Deployed app / localhost:5001
Edges:
  dev -> bare
  bare -> hook (runs)
  hook -> jen (HTTP)
  jen -> build (new commit)
  build -> app (main only)
```
*Figure 2. The local equivalent of a GitHub webhook: the push runs the hook, the hook calls Jenkins over HTTP, Jenkins polls the repository, finds the new commit and builds; only main is deployed.*

`notifyCommit` is the Git plugin's standard notification endpoint: it does not build directly; it tells every job that uses that repository URL and has an SCM-polling trigger to poll now. With `NOTIFY_COMMIT_ACCESS_CONTROL=disabled-for-polling` the hook needs no token because it can only trigger polling. GitHub webhooks follow the same pattern through the GitHub plugin.


## 2.6 Credentials and security

- Credentials are encrypted in `JENKINS_HOME` with a master key; a backup of `jenkins_home` therefore contains secrets.
- Pipelines refer to credentials **by ID** (`credentials('github-pat')`, `withCredentials`); values are masked as `****` in logs.
- Least privilege: fine-grained, repository-scoped, expiring tokens.
- Mounting the Docker socket into Jenkins gives anyone who can run a pipeline root-equivalent access to the host. Acceptable for a personal lab; real installations use isolated agents, rootless builders (Kaniko, BuildKit) or ephemeral Kubernetes agents.


# 3. Prerequisites and environment setup

| Resource | Minimum | Recommended | Notes |
| --- | --- | --- | --- |
| CPU | 2 cores | 4 cores | Builds run on the same machine |
| RAM | 8 GB | 16 GB | Jenkins `-Xmx1g`, agent ~300 MB, Docker Desktop VM |
| Disk | 10 GB free | 20 GB free | Jenkins image ~1.3 GB; build history (capped at 20 builds) |

| Software | Purpose | Note |
| --- | --- | --- |
| Docker Desktop + Compose v2 | Runs Jenkins, agent and the deployed app | From POC 1 |
| Git for Windows (Git Bash) | Git, `curl` and bash for the hooks/scripts | From POC 1 |
| A browser | Jenkins UI at http://localhost:8080 | - |
| GitHub account + smee.io relay (runs in a container) | Part B only | Optional, free |

| Port | Used by |
| --- | --- |
| 8080 | Jenkins UI, `/git/notifyCommit`, `/github-webhook/`, agent WebSocket |
| 5001 | App deployed by the pipeline |


## 3.1 Create the folders

**Git Bash**

```
export MSYS_NO_PATHCONV=1           # see WATCH OUT below
mkdir -p /c/Sunil/devops-labs/git-server
mkdir -p /c/Sunil/devops-labs/03-jenkins-poc
cd /c/Sunil/devops-labs/03-jenkins-poc
mkdir -p jenkins/agent app/tests pipelines scripts
```

> **WATCH OUT:** **Git Bash path conversion:** Git Bash rewrites arguments that start with `/` into Windows paths (`/data` becomes `C:/Program Files/Git/data`), which breaks commands such as `docker exec web cat /tmp/x`. Run `export MSYS_NO_PATHCONV=1` in every new Git Bash window (or add that line to `~/.bashrc`), and use `$(pwd -W)` instead of `$PWD` in volume mounts.

**Cost:** free. Jenkins, plugins and builds are local. Part B uses GitHub's free plan and smee.io (free, no account).


# 4. Architecture and workflow


## 4.1 Components and how they interact

```text
Diagram (nodes):
  [dev] Developer / Git Bash
  [bare] git-server/ / jenkins-poc.git
  [jenkins] jenkins container / Jenkins LTS + Python / Docker CLI + kubectl
  [home] volume / jenkins_home
  [agent] agent / (optional)
  [daemon] Docker daemon / (host)
  [app] jenkins-demo-app / :5001
  [img] images / N-sha tags
Edges:
  dev -> bare (git push)
  bare -> jenkins (notify
+ clone)
  jenkins -> home
  jenkins -> agent
  jenkins -> daemon
  daemon -> app (run)
  daemon -> img (build)
```
*Figure 3. Everything runs on one machine. Jenkins reads the bare repositories through a read-only /git mount and drives the host's Docker daemon through docker.sock.*


## 4.2 The main pipeline

```text
Diagram (nodes):
  [c] Checkout / git info, tag
  [s] Setup Python / venv + deps
  [l] Lint / flake8
  [t] Unit Tests / pytest + JUnit
  [b] Build Image / N-sha tag
  [q] main and / not a PR?
  [d] Deploy / container :5001
  [v] Verify / health check
  [p] post: success / failure / cleanWs
Edges:
  c -> s
  s -> l
  l -> t
  t -> b
  b -> q
  q -> d (yes)
  d -> v
  v -> p
```
*Figure 4. Feature branches stop after Build Image; main deploys and verifies.*


## 4.3 Folder structure

**folder structure**

```
devops-labs/
├── git-server/jenkins-poc.git         # created by scripts/create-local-repo.sh
└── 03-jenkins-poc/
    ├── docker-compose.yml             # jenkins (+ optional agent, smee relay)
    ├── .env.example                   # local settings (copied to .env)
    ├── jenkins/
    │   ├── Dockerfile                 # Jenkins LTS + Python + Docker CLI + kubectl
    │   ├── plugins.txt                # plugins as code
    │   └── agent/Dockerfile           # inbound agent with Python
    ├── Jenkinsfile                    # the main pipeline
    ├── pipelines/01..06-*.groovy      # practice pipelines
    ├── app/                           # calculator API + tests + Dockerfile
    ├── scripts/                       # create-local-repo.sh deploy_local.sh health_check.sh
    ├── .gitignore  .gitattributes
```


# 5. Step-by-step hands-on implementation


## 5.1 Jenkins as code

The custom image extends the official LTS image. Python builds the app, the Docker CLI talks to the host daemon, kubectl is used by POC 4, and `safe.directory` lets Git read the mounted local repositories.

**03-jenkins-poc/jenkins/Dockerfile  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/jenkins/Dockerfile**

```
# =============================================================================
# Custom Jenkins controller image
#   = official Jenkins LTS (Java 21)
#   + Python 3 (to build/test the sample app)
#   + Docker CLI (talks to the HOST Docker daemon through the mounted socket)
#   + kubectl (used by the end-to-end CI/CD repo for Kubernetes deployments)
#   + plugins pre-installed from plugins.txt (reproducible - "Jenkins as code")
# =============================================================================
FROM jenkins/jenkins:lts-jdk21

USER root

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      python3 python3-venv python3-pip curl ca-certificates gnupg \
 && install -m 0755 -d /etc/apt/keyrings \
 && DOCKER_APT=https://download.docker.com/linux/debian \
 && curl -fsSL "${DOCKER_APT}/gpg" -o /etc/apt/keyrings/docker.asc \
 && chmod a+r /etc/apt/keyrings/docker.asc \
 && ARCH="$(dpkg --print-architecture)" \
 && CODENAME="$(. /etc/os-release && echo "$VERSION_CODENAME")" \
 && echo "deb [arch=${ARCH} signed-by=/etc/apt/keyrings/docker.asc] ${DOCKER_APT} ${CODENAME} stable" \
      > /etc/apt/sources.list.d/docker.list \
 && apt-get update \
 && apt-get install -y --no-install-recommends docker-ce-cli docker-buildx-plugin \
 && rm -rf /var/lib/apt/lists/*

# Repositories in the mounted local Git server (/git) belong to another user ID;
# trust them so `git clone file:///git/...` works (lab setting).
RUN git config --system --add safe.directory '*'

ARG KUBECTL_VERSION=v1.31.2
RUN curl -fsSLo /usr/local/bin/kubectl \
      "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/$(dpkg --print-architecture)/kubectl" \
 && chmod +x /usr/local/bin/kubectl

USER jenkins

# Plugins are resolved with their dependencies at build time.
COPY --chown=jenkins:jenkins plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt
```

**03-jenkins-poc/jenkins/plugins.txt  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/jenkins/plugins.txt**

```
# Pipelines
workflow-aggregator
pipeline-stage-view
pipeline-graph-view
pipeline-utility-steps

# Git & GitHub integration
git
github
github-branch-source

# Credentials & security
credentials-binding
matrix-auth

# Build quality & reporting
junit
coverage
warnings-ng

# Convenience
timestamper
ws-cleanup
build-timeout
```

| Plugin | Why |
| --- | --- |
| workflow-aggregator, pipeline-stage-view, pipeline-graph-view | Pipelines and their visualization |
| git, github, github-branch-source | Git SCM, `/git/notifyCommit`, GitHub webhooks and PR discovery |
| credentials-binding, matrix-auth | Secrets in pipelines, fine-grained permissions |
| junit, coverage, warnings-ng | Test, coverage and lint reports (coverage/warnings used in POC 4) |
| timestamper, ws-cleanup, build-timeout, pipeline-utility-steps | Console timestamps, cleanup, timeouts, helpers |

**03-jenkins-poc/jenkins/agent/Dockerfile  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/jenkins/agent/Dockerfile**

```
# Jenkins inbound agent with Python 3 - runs build steps on behalf of the controller.
# It connects OUT to the controller (WebSocket), so no inbound port is needed on the agent.
FROM jenkins/inbound-agent:latest-jdk21

USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv python3-pip curl \
 && rm -rf /var/lib/apt/lists/*
USER jenkins
```


### Compose file

**03-jenkins-poc/docker-compose.yml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/docker-compose.yml**

```
# =============================================================================
# Local Jenkins lab
#
#   docker compose up -d --build                 # Jenkins controller  -> http://localhost:8080
#   docker compose --profile agent up -d         # + a build agent     (docs/03)
#   docker compose --profile webhook up -d       # + smee.io webhook relay (docs/05)
#
# Settings come from .env (copy .env.example). .env is git-ignored.
# =============================================================================
name: jenkins-lab

services:
  jenkins:
    build: ./jenkins
    image: jenkins-lab-controller:latest
    container_name: jenkins
    ports:
      - "${JENKINS_PORT:-8080}:8080"     # web UI + webhooks + WebSocket agent connections
    volumes:
      - jenkins_home:/var/jenkins_home   # ALL Jenkins state: jobs, builds, plugins, credentials
      # Docker-outside-of-Docker: Jenkins uses the HOST daemon to build/run images.
      # WARNING: access to this socket = root on the host. Fine for a local lab only.
      - /var/run/docker.sock:/var/run/docker.sock
      # Local Git "server": bare repositories created by scripts/create-local-repo.sh
      - ${GIT_SERVER_DIR:-../git-server}:/git:ro
    group_add:
      # GID that owns docker.sock. Docker Desktop: 0. Linux: `stat -c %g /var/run/docker.sock`
      - "${DOCKER_GID:-0}"
    extra_hosts:
      # lets pipelines reach apps published on the host (health checks)
      - "host.docker.internal:host-gateway"
      # Docker Desktop Kubernetes API server (kubeconfig server name) - used by end-to-end-cicd-pipeline-poc
      - "kubernetes.docker.internal:host-gateway"
    environment:
      # ALLOW_LOCAL_CHECKOUT       -> jobs may clone file:///git/... repositories (local lab only)
      # NOTIFY_COMMIT_ACCESS_CONTROL -> the local post-receive hook may call /git/notifyCommit
      #                                 without a token; it can only trigger SCM polling
      JAVA_OPTS: >-
        -Xmx1g -Duser.timezone=${TZ:-UTC}
        -Dhudson.plugins.git.GitSCM.ALLOW_LOCAL_CHECKOUT=true
        -Dhudson.plugins.git.GitStatus.NOTIFY_COMMIT_ACCESS_CONTROL=disabled-for-polling
      TZ: ${TZ:-UTC}
    restart: unless-stopped

  agent:
    profiles: ["agent"]
    build: ./jenkins/agent
    image: jenkins-lab-agent:latest
    container_name: jenkins-agent
    environment:
      JENKINS_URL: http://jenkins:8080
      JENKINS_AGENT_NAME: ${JENKINS_AGENT_NAME:-agent-1}
      JENKINS_SECRET: ${JENKINS_AGENT_SECRET:-}          # set in .env (docs/03)
      JENKINS_WEB_SOCKET: "true"
      JENKINS_AGENT_WORKDIR: /home/jenkins/agent
    depends_on: [jenkins]
    restart: unless-stopped

  smee:
    # Relays GitHub webhooks from a public https://smee.io channel to the local Jenkins.
    profiles: ["webhook"]
    image: node:20-alpine
    container_name: smee-relay
    command:
      - npx
      - --yes
      - smee-client@2
      - --url
      - ${SMEE_URL:-}
      - --target
      - http://jenkins:8080/github-webhook/
    depends_on: [jenkins]
    restart: unless-stopped

volumes:
  jenkins_home:
```

| Setting | Meaning |
| --- | --- |
| `jenkins_home` volume | All Jenkins state; survives container rebuilds |
| `/var/run/docker.sock` + `group_add` | Docker-outside-of-Docker without running Jenkins as root |
| `${GIT_SERVER_DIR}:/git:ro` | Local bare repositories visible to Jenkins as `file:///git/<name>.git` |
| `ALLOW_LOCAL_CHECKOUT=true` | Git plugin may clone `file://` URLs (blocked by default for security) |
| `NOTIFY_COMMIT_ACCESS_CONTROL=disabled-for-polling` | Hook may call `/git/notifyCommit` without a token |
| `extra_hosts: host.docker.internal` | Pipelines reach apps published on the host (health checks) |
| profiles `agent`, `webhook` | Optional services started only on request |

**03-jenkins-poc/.env.example  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/.env.example**

```
# Copy to .env (git-ignored):   cp .env.example .env
# Holds LOCAL settings only. GitHub tokens are stored in Jenkins Credentials, never here.

JENKINS_PORT=8080

# Folder with the local bare Git repositories (mounted at /git in Jenkins)
GIT_SERVER_DIR=../git-server
TZ=UTC

# Group id owning /var/run/docker.sock. Docker Desktop (Windows/macOS): 0
# Linux: run  stat -c %g /var/run/docker.sock
DOCKER_GID=0

# docs/03 - inbound agent. Copy the secret shown on the node page in Jenkins.
JENKINS_AGENT_NAME=agent-1
JENKINS_AGENT_SECRET=

# docs/05 - webhook relay channel from https://smee.io/new
SMEE_URL=
```


## 5.2 The sample application

**03-jenkins-poc/app/app.py  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/app/app.py**

```
"""
Jenkins & GitHub Integration POC - sample "Calculator" service.

Small on purpose: the focus of this repo is the PIPELINE, not the app.
Change something here, push to GitHub, and watch Jenkins build, test and
deploy it automatically.

    GET /                         service info (version + git commit baked in at build time)
    GET /health                   health check used after deployment
    GET /api/add?a=2&b=3          -> {"result": 5}
    GET /api/divide?a=6&b=3       -> {"result": 2.0}   (b=0 -> HTTP 400)
"""

import os

from flask import Flask, jsonify, request

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "dev")
GIT_COMMIT = os.getenv("GIT_COMMIT", "unknown")
BUILD_NUMBER = os.getenv("BUILD_NUMBER", "local")


def add(a: float, b: float) -> float:
    return a + b


def divide(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("b must not be 0")
    return a / b


def _numbers():
    try:
        return float(request.args["a"]), float(request.args["b"])
    except (KeyError, ValueError):
        return None


@app.get("/")
def index():
    return jsonify(
        service="jenkins-demo-app",
        message="Deployed by Jenkins!",
        version=APP_VERSION,
        git_commit=GIT_COMMIT,
        jenkins_build=BUILD_NUMBER,
    )


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/api/add")
def api_add():
    nums = _numbers()
    if nums is None:
        return jsonify(error="query parameters a and b must be numbers"), 400
    return jsonify(result=add(*nums))


@app.get("/api/divide")
def api_divide():
    nums = _numbers()
    if nums is None:
        return jsonify(error="query parameters a and b must be numbers"), 400
    try:
        return jsonify(result=divide(*nums))
    except ZeroDivisionError as exc:
        return jsonify(error=str(exc)), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
```

**03-jenkins-poc/app/tests/test_app.py  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/app/tests/test_app.py**

```
import pytest

from app import add, app, divide


@pytest.fixture()
def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_add():
    assert add(2, 3) == 5


def test_divide():
    assert divide(6, 3) == 2


def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        divide(1, 0)


def test_index(client):
    body = client.get("/").get_json()
    assert body["service"] == "jenkins-demo-app"


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_api_add(client):
    assert client.get("/api/add?a=2&b=3").get_json() == {"result": 5.0}


def test_api_divide_by_zero_returns_400(client):
    assert client.get("/api/divide?a=1&b=0").status_code == 400


def test_api_rejects_non_numbers(client):
    assert client.get("/api/add?a=x&b=1").status_code == 400
```

**03-jenkins-poc/app/pytest.ini  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/app/pytest.ini**

```
[pytest]
pythonpath = .
testpaths = tests
```

**03-jenkins-poc/app/requirements.txt  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/app/requirements.txt**

```
flask==3.1.2
gunicorn==23.0.0
```

**03-jenkins-poc/app/requirements-dev.txt  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/app/requirements-dev.txt**

```
-r requirements.txt
pytest==8.4.2
pytest-cov==7.0.0
flake8==7.3.0
```

**03-jenkins-poc/app/Dockerfile  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/app/Dockerfile**

```
FROM python:3.12-slim
ARG APP_VERSION=dev
ARG GIT_COMMIT=unknown
ARG BUILD_NUMBER=local
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1 \
    APP_VERSION=${APP_VERSION} GIT_COMMIT=${GIT_COMMIT} BUILD_NUMBER=${BUILD_NUMBER}
LABEL org.opencontainers.image.revision="${GIT_COMMIT}" jenkins.build="${BUILD_NUMBER}"
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --uid 1000 --create-home appuser
COPY --chown=appuser:appuser app.py .
USER appuser
EXPOSE 5000
HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:5000/health', timeout=2)"
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]
```

**03-jenkins-poc/app/.dockerignore  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/app/.dockerignore**

```
__pycache__/
*.pyc
.pytest_cache/
.venv/
reports/
tests/
Dockerfile
.dockerignore
```


## 5.3 The main Jenkinsfile

**03-jenkins-poc/Jenkinsfile  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/Jenkinsfile**

```
// =============================================================================
// Jenkinsfile - the pipeline Jenkins runs on every push / pull request.
//
//   Checkout -> Setup Python -> Lint -> Unit Tests -> Build Image -> Deploy -> Verify
//                                                                   (main only)
// Works as:
//   * a "Pipeline" job  (Pipeline script from SCM)            - docs/05
//   * a "Multibranch Pipeline" job (branches + pull requests) - docs/06
// =============================================================================

// Branch name for both job types:
//   Multibranch sets BRANCH_NAME ("main", "PR-3"); a plain Pipeline job sets GIT_BRANCH ("origin/main").
def currentBranch() {
    return env.BRANCH_NAME ?: (env.GIT_BRANCH ?: 'unknown').replaceFirst(/^origin\//, '')
}

// Deploy only from main - never from feature branches or pull requests.
def isDeployable() {
    return currentBranch() == 'main' && !env.CHANGE_ID
}

pipeline {
    agent any                               // run on any available executor (controller or agent)

    triggers {
        pollSCM('')      // no schedule: poll only when notified (local hook -> /git/notifyCommit)
        githubPush()     // GitHub mode: webhook -> /github-webhook/
    }

    options {
        skipDefaultCheckout()               // we check out explicitly in the first stage
        timestamps()                        // timestamp every console line
        timeout(time: 20, unit: 'MINUTES')  // kill hung builds
        buildDiscarder(logRotator(numToKeepStr: '20'))   // keep the last 20 builds only
        disableConcurrentBuilds()           // one build per branch at a time
    }

    environment {
        APP_NAME  = 'jenkins-demo-app'
        APP_PORT  = '5001'                  // host port of the deployed app
        PIP_DISABLE_PIP_VERSION_CHECK = '1'
    }

    stages {
        stage('Checkout') {
            steps {
                script {
                    // checkout returns the git variables; copy them into env for later stages
                    def scmVars = checkout scm      // the repo + revision that triggered this build
                    env.GIT_BRANCH = scmVars.GIT_BRANCH ?: ''
                    env.GIT_COMMIT = scmVars.GIT_COMMIT ?: ''
                    env.GIT_SHORT = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                    env.IMAGE_TAG = "${env.BUILD_NUMBER}-${env.GIT_SHORT}"
                }
                sh 'git log -1 --pretty="Commit %h by %an: %s"'
                echo "Branch: ${currentBranch()} | PR: ${env.CHANGE_ID ?: 'no'} | Image tag: ${env.IMAGE_TAG}"
            }
        }

        stage('Setup Python') {
            steps {
                dir('app') {
                    sh '''
                        python3 -m venv .venv
                        . .venv/bin/activate
                        pip install -q -r requirements-dev.txt
                        python --version
                    '''
                }
            }
        }

        stage('Lint') {
            steps {
                dir('app') {
                    sh '. .venv/bin/activate && flake8 --max-line-length 120 --exclude .venv .'
                }
            }
        }

        stage('Unit Tests') {
            steps {
                dir('app') {
                    sh '. .venv/bin/activate && python -m pytest -v --junitxml=reports/junit.xml'
                }
            }
            post {
                always {
                    junit 'app/reports/junit.xml'   // "Test Result" page + trend graph
                }
            }
        }

        stage('Build Image') {
            steps {
                sh """
                    docker build \
                      --build-arg APP_VERSION=${env.IMAGE_TAG} \
                      --build-arg GIT_COMMIT=${env.GIT_SHORT} \
                      --build-arg BUILD_NUMBER=${env.BUILD_NUMBER} \
                      -t ${APP_NAME}:${env.IMAGE_TAG} -t ${APP_NAME}:latest app
                """
            }
        }

        stage('Deploy') {
            when { expression { isDeployable() } }
            steps {
                sh "bash scripts/deploy_local.sh ${APP_NAME}:${env.IMAGE_TAG}"
            }
        }

        stage('Verify') {
            when { expression { isDeployable() } }
            steps {
                sh "bash scripts/health_check.sh http://host.docker.internal:${APP_PORT}/health"
                sh "curl -s http://host.docker.internal:${APP_PORT}/"
            }
        }
    }

    post {
        success {
            echo "[SUCCESS] ${currentBranch()} build #${env.BUILD_NUMBER} (image ${APP_NAME}:${env.IMAGE_TAG})"
        }
        failure {
            echo "[FAILED] ${currentBranch()} build #${env.BUILD_NUMBER} - find the first red stage in the log"
        }
        always {
            // keep the workspace small; the .venv is rebuilt next time
            cleanWs(deleteDirs: true, notFailBuild: true)
        }
    }
}
```

| Element | Explanation |
| --- | --- |
| `currentBranch()` | Multibranch jobs set `BRANCH_NAME`; plain Pipeline jobs only know `GIT_BRANCH` (`origin/main`), copied from `checkout scm` |
| `isDeployable()` | `main` and not a pull request (`CHANGE_ID` empty) |
| `triggers { pollSCM(''); githubPush() }` | No schedule: poll only when notified (local hook or GitHub) |
| `skipDefaultCheckout()` + `checkout scm` | Explicit checkout so the returned git variables can be used |
| `IMAGE_TAG = BUILD_NUMBER-GIT_SHORT` | Unique, traceable tag such as `2-0602c04` |
| `python3 -m venv .venv` | Isolated dependencies per build |
| `post { always { junit ... } }` | Test report even when tests fail |
| `when { expression { isDeployable() } }` | Deploy/Verify are skipped (grey) for branches |
| `bash scripts/...` | Calls scripts through bash, so no executable bit is needed (Windows commits) |
| `cleanWs()` | Keeps the workspace small |


## 5.4 Scripts

**03-jenkins-poc/scripts/create-local-repo.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/scripts/create-local-repo.sh**

```
#!/usr/bin/env bash
# =============================================================================
# create-local-repo.sh <name> - create a local "Git server" repository for Jenkins.
#
#   ../git-server/<name>.git      bare repository (what GitHub stores for you)
#   hooks/post-receive            runs after every `git push` and notifies Jenkins:
#                                 the local equivalent of a GitHub webhook
#
# Usage (from the project folder that you want to push):
#   ./scripts/create-local-repo.sh jenkins-poc
#   git remote add local ../git-server/jenkins-poc.git
#   git push local main
# =============================================================================
set -euo pipefail
NAME="${1:?Usage: $0 <repo-name>}"
SERVER_DIR="${GIT_SERVER_DIR:-../git-server}"
JENKINS_URL="${JENKINS_URL:-http://localhost:8080}"
REPO="${SERVER_DIR}/${NAME}.git"

mkdir -p "$SERVER_DIR"
if [[ -d "$REPO" ]]; then
  echo "Repository already exists: $REPO"
else
  git init --bare --initial-branch=main "$REPO" >/dev/null
  echo "Created bare repository: $REPO"
fi

cat > "${REPO}/hooks/post-receive" <<HOOK
#!/bin/sh
# Tell Jenkins that file:///git/${NAME}.git changed. Jenkins polls every job that
# uses this URL and has an SCM-polling trigger, then builds if there are new commits.
URL="file:///git/${NAME}.git"
if curl -fsS -m 5 "${JENKINS_URL}/git/notifyCommit?url=\${URL}" >/dev/null 2>&1; then
  echo "post-receive: Jenkins notified about \${URL}"
else
  echo "post-receive: WARNING - could not reach Jenkins at ${JENKINS_URL}"
fi
HOOK
chmod +x "${REPO}/hooks/post-receive"
echo "Installed post-receive hook -> ${JENKINS_URL}/git/notifyCommit"
echo "Jenkins repository URL for this repo: file:///git/${NAME}.git"
```

**03-jenkins-poc/scripts/deploy_local.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/scripts/deploy_local.sh**

```
#!/usr/bin/env bash
# =============================================================================
# deploy_local.sh - "basic deployment automation" called by the Jenkinsfile.
# Replaces the running app container with the given image on the Docker host.
#
#   ./scripts/deploy_local.sh jenkins-demo-app:12-a1b2c3d
# =============================================================================
set -euo pipefail

IMAGE="${1:?Usage: $0 <image:tag>}"
NAME="${APP_NAME:-jenkins-demo-app}"
PORT="${APP_PORT:-5001}"

PREVIOUS="$(docker inspect --format '{{.Config.Image}}' "$NAME" 2>/dev/null | head -1 || true)"
echo "==> Deploying ${IMAGE} as container '${NAME}' on port ${PORT} (previous: ${PREVIOUS:-none})"

docker rm -f "$NAME" >/dev/null 2>&1 || true
docker run -d --name "$NAME" -p "${PORT}:5000" --restart unless-stopped "$IMAGE"

echo "==> Deployed. Running containers:"
docker ps --filter "name=${NAME}" --format '    {{.Names}}  {{.Image}}  {{.Status}}'
```

**03-jenkins-poc/scripts/health_check.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/scripts/health_check.sh**

```
#!/usr/bin/env bash
# health_check.sh <url> - poll a health endpoint; exit 0 when it returns HTTP 2xx.
set -uo pipefail
URL="${1:?Usage: $0 <health-url>}"
RETRIES="${RETRIES:-20}"
for i in $(seq 1 "$RETRIES"); do
  if curl -fsS -m 2 "$URL" >/dev/null 2>&1; then
    echo "==> Healthy: ${URL} (attempt ${i})"
    exit 0
  fi
  echo "    waiting for ${URL} (${i}/${RETRIES})"
  sleep 2
done
echo "==> UNHEALTHY: ${URL}"
exit 1
```


## 5.5 Practice pipelines

Each file is pasted into a Pipeline job's *Pipeline script* box in exercise 6.3.

**03-jenkins-poc/pipelines/01-hello-world.groovy  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/pipelines/01-hello-world.groovy**

```
// 01 - Hello World: the smallest useful Declarative Pipeline.
// Jenkins: New Item -> "01-hello-world" -> Pipeline -> paste into "Pipeline script" -> Build Now
//
// Learn: pipeline / agent / stages / stage / steps, echo vs sh, built-in env variables.
pipeline {
    agent any
    stages {
        stage('Greet') {
            steps {
                echo 'Hello from Jenkins!'          // Jenkins step: printed by Jenkins itself
                sh 'echo "Hello from the shell on $(hostname)"'   // runs a shell command on the executor
            }
        }
        stage('Built-in variables') {
            steps {
                echo "Job: ${env.JOB_NAME}, build #${env.BUILD_NUMBER}"
                echo "Build URL: ${env.BUILD_URL}"
                echo "Workspace: ${env.WORKSPACE}"
                sh 'printenv | sort | grep -E "^(BUILD|JOB|JENKINS|NODE|WORKSPACE)"'
            }
        }
        stage('Tools available') {
            steps {
                sh 'python3 --version && docker --version && git --version'
            }
        }
    }
}
```

**03-jenkins-poc/pipelines/02-parameters-and-environment.groovy  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/pipelines/02-parameters-and-environment.groovy**

```
// 02 - Parameters, environment variables and conditions.
// First run: Jenkins reads the parameters block (the build may just register them).
// Then use "Build with Parameters".
//
// Learn: parameters, environment (global + per stage), when { }, string interpolation rules.
pipeline {
    agent any

    parameters {
        choice(name: 'TARGET_ENV', choices: ['dev', 'qa', 'prod'], description: 'Where to "deploy"')
        string(name: 'VERSION', defaultValue: '1.0.0', description: 'Version to deploy')
        booleanParam(name: 'RUN_TESTS', defaultValue: true, description: 'Run the test stage?')
    }

    environment {
        APP_NAME = 'jenkins-demo-app'            // available to every stage and shell step
        DEPLOY_ID = "${APP_NAME}-${params.VERSION}"
    }

    stages {
        stage('Show inputs') {
            steps {
                echo "Deploying ${params.VERSION} to ${params.TARGET_ENV}"
                // Groovy "double quotes" interpolate in Groovy; 'single quotes' pass $VAR to the shell.
                sh 'echo "Shell sees APP_NAME=$APP_NAME and DEPLOY_ID=$DEPLOY_ID"'
            }
        }
        stage('Test') {
            when { expression { params.RUN_TESTS } }
            steps { echo 'Running tests...' }
        }
        stage('Prod safety check') {
            when { expression { params.TARGET_ENV == 'prod' } }
            environment { CHANGE_TICKET = 'CHG-0001' }      // stage-scoped variable
            steps { echo "Prod deployment requires change ticket ${env.CHANGE_TICKET}" }
        }
        stage('Deploy') {
            steps { echo "Deployed ${env.DEPLOY_ID} to ${params.TARGET_ENV}" }
        }
    }
}
```

**03-jenkins-poc/pipelines/03-agents-and-labels.groovy  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/pipelines/03-agents-and-labels.groovy**

```
// 03 - Agents, labels, stash/unstash.
// Requires the inbound agent from docs/03 (label "python").
//
// Learn: agent none + per-stage agents, labels, moving files between executors with stash.
pipeline {
    agent none                                   // no global executor - each stage chooses

    stages {
        stage('Build on the agent') {
            agent { label 'python' }             // any node carrying the label "python"
            steps {
                sh 'echo "Running on $NODE_NAME ($(hostname))"'
                sh 'mkdir -p out && python3 -c "print(\'artifact built on agent\')" > out/result.txt'
                stash name: 'build-output', includes: 'out/**'     // save files for later stages
            }
        }
        stage('Publish on the controller') {
            agent { label 'built-in' }           // the controller's own executors
            steps {
                unstash 'build-output'
                sh 'echo "Running on $NODE_NAME" && cat out/result.txt'
                archiveArtifacts artifacts: 'out/result.txt', fingerprint: true
            }
        }
    }
}
```

**03-jenkins-poc/pipelines/04-parallel-retry-post.groovy  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/pipelines/04-parallel-retry-post.groovy**

```
// 04 - Parallel stages, retry, timeout and post conditions.
//
// Learn: speed up pipelines with parallel, handle flaky steps, react to results.
pipeline {
    agent any
    options { timestamps() }

    stages {
        stage('Quality checks') {
            parallel {                                   // these branches run at the same time
                stage('Lint')      { steps { sh 'sleep 3 && echo lint ok' } }
                stage('Unit tests') { steps { sh 'sleep 5 && echo tests ok' } }
                stage('Security')  { steps { sh 'sleep 2 && echo scan ok' } }
            }
        }
        stage('Flaky download') {
            steps {
                retry(3) {                               // re-run up to 3 times on failure
                    // A first line starting with #! picks the interpreter ($RANDOM needs bash, not sh/dash)
                    sh '''#!/bin/bash
                        if [ $((RANDOM % 2)) -eq 0 ]; then echo "simulated network error"; exit 1; fi
                        echo "download ok"
                    '''
                }
            }
        }
        stage('Bounded wait') {
            steps {
                timeout(time: 30, unit: 'SECONDS') {     // fail instead of hanging forever
                    sh 'sleep 2 && echo done waiting'
                }
            }
        }
    }

    post {                                               // runs after all stages
        always   { echo "Result: ${currentBuild.currentResult}, duration: ${currentBuild.durationString}" }
        success  { echo 'Notify: build is green' }
        unstable { echo 'Notify: tests failed (UNSTABLE)' }
        failure  { echo 'Notify: build is red - page the team / send email / Slack' }
        changed  { echo 'Result changed compared to the previous build' }
    }
}
```

**03-jenkins-poc/pipelines/05-credentials.groovy  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/pipelines/05-credentials.groovy**

```
// 05 - Using credentials safely.
// Create first (Manage Jenkins -> Credentials -> System -> Global -> Add Credentials):
//   * Kind "Secret text",               ID: demo-api-token, Secret: anything
//   * Kind "Username with password",    ID: github-pat (see docs/04)
//
// Learn: credentials() helper, withCredentials, automatic masking, what NOT to do.
pipeline {
    agent any

    environment {
        // For "Username with password" credentials() creates three variables:
        //   GITHUB = "user:password", GITHUB_USR = user, GITHUB_PSW = password
        GITHUB = credentials('github-pat')
    }

    stages {
        stage('credentials() helper') {
            steps {
                sh 'echo "GitHub user is $GITHUB_USR"'
                sh 'echo "Token is $GITHUB_PSW"'                     // printed as ****
                // Real use: call the GitHub API with the token (single quotes -> no Groovy interpolation)
                sh '''
                    curl -s -o /dev/null -w "GitHub API: HTTP %{http_code}\\n" \\
                      -H "Authorization: Bearer $GITHUB_PSW" https://api.github.com/user
                '''
            }
        }
        stage('withCredentials block') {
            steps {
                withCredentials([string(credentialsId: 'demo-api-token', variable: 'API_TOKEN')]) {
                    sh 'echo "Calling an API with token $API_TOKEN"'   // masked as ****
                    sh 'test -n "$API_TOKEN" && echo "token is set"'
                }
                // API_TOKEN no longer exists here
            }
        }
    }
}

// Anti-patterns (do NOT do this):
//   sh "echo ${GITHUB_PSW}"   -> Groovy interpolation puts the secret into the command line
//                                (Jenkins warns: "A secret was passed to sh using Groovy String interpolation")
//   writeFile text: GITHUB_PSW  -> secret ends up in the workspace
//   Hard-coding tokens in the Jenkinsfile -> stored in Git forever
```

**03-jenkins-poc/pipelines/06-manual-approval.groovy  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/pipelines/06-manual-approval.groovy**

```
// 06 - Manual approval gate before "production".
//
// Learn: input step, who can approve, timeouts on approvals, milestone-style promotion.
pipeline {
    agent none                                    // don't hold an executor while waiting for a human

    stages {
        stage('Build & test') {
            agent any
            steps { echo 'Build and tests passed' }
        }
        stage('Deploy to QA') {
            agent any
            steps { echo 'Deployed to QA' }
        }
        stage('Approve production') {
            steps {
                timeout(time: 15, unit: 'MINUTES') {   // auto-abort if nobody answers
                    input message: 'Deploy to PRODUCTION?',
                          ok: 'Deploy',
                          submitter: 'admin',             // only these users may approve
                          parameters: [string(name: 'REASON', defaultValue: 'Release 1.0',
                                              description: 'Change reason')]
                }
            }
        }
        stage('Deploy to PROD') {
            agent any
            steps { echo 'Deployed to PROD' }
        }
    }
}
```


## 5.6 Repository files

**03-jenkins-poc/.gitignore  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/.gitignore**

```
# Secrets / local settings
.env
*.env
!.env.example
*.pem
*.key
secrets/

# Jenkins backups made with scripts in docs/09
*.tar.gz
jenkins_home/

# Python
__pycache__/
*.py[cod]
.pytest_cache/
.venv/
reports/
app/docs/

# IDE / OS
.vscode/
.idea/
.DS_Store
Thumbs.db
```

**03-jenkins-poc/.gitattributes  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/03-jenkins-poc/.gitattributes**

```
* text=auto
*.sh text eol=lf
Jenkinsfile text eol=lf
*.groovy text eol=lf
Dockerfile text eol=lf
*.yml text eol=lf
plugins.txt text eol=lf
```


# 6. Execution and validation


## 6.1 Start Jenkins and complete the setup wizard

```
cd /c/Sunil/devops-labs/03-jenkins-poc
cp .env.example .env          # Linux hosts only: set DOCKER_GID=$(stat -c %g /var/run/docker.sock)
docker compose up -d --build  # first build 3-5 minutes
docker compose logs -f jenkins          # wait for "Jenkins is fully up and running", then Ctrl+C
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

1. Open http://localhost:8080 and paste the password.
2. **Customize Jenkins** → *Select plugins to install* → **None** → Install (plugins are already in the image).
3. Create the first admin user (for example `admin` + a strong password).
4. Instance configuration: `http://localhost:8080/` → Save and Finish → Start using Jenkins.

**verify the tools inside Jenkins**

```
docker compose exec jenkins sh -c "python3 --version && docker version --format '{{.Server.Version}}' \
  && kubectl version --client && ls -ld /git"
```

> **CHECK:** Python 3.13, the host Docker version (the socket works), a kubectl client version and the `/git` mount are printed. **Manage Jenkins → Plugins → Installed** lists Git, GitHub, Pipeline and JUnit.


### Recommended settings

- Manage Jenkins → Security → Agents → TCP port for inbound agents: **Disable** (the agent uses WebSocket).
- Manage Jenkins → Nodes → Built-In Node → Configure: 2 executors (production would use 0 and only agents).


## 6.2 Create the local Git repository and push the project

```
git init -b main
git add -A
git commit -m "Jenkins POC: Jenkins as code, Jenkinsfile, app"
bash scripts/create-local-repo.sh jenkins-poc
git remote add local ../git-server/jenkins-poc.git
git push -u local main
```

**expected output**

```
Created bare repository: ../git-server/jenkins-poc.git
Installed post-receive hook -> http://localhost:8080/git/notifyCommit
Jenkins repository URL for this repo: file:///git/jenkins-poc.git
remote: post-receive: Jenkins notified about file:///git/jenkins-poc.git
```

> **NOTE:** The hook already notified Jenkins, but no job uses that URL yet, so nothing happens. That is expected.


## 6.3 Jobs, agents and triggers


### A Freestyle job (to see why pipelines replaced it)

New Item → `00-freestyle` → **Freestyle project** → Build Steps → *Execute shell*: `echo "Hello from $NODE_NAME" && python3 --version` → Save → **Build Now** → `#1` → **Console Output**. The configuration lives only in the UI: not versioned, not reviewable.


### The practice pipelines

For each file in `pipelines/`: New Item → name like the file → **Pipeline** → Definition *Pipeline script* → paste → Save → Build Now. Open each build's **Pipeline Overview** to see stages and per-stage logs.

| Pipeline | What to observe |
| --- | --- |
| 01-hello-world | `echo` vs `sh`, built-in variables `BUILD_NUMBER`, `JOB_NAME`, `WORKSPACE` |
| 02-parameters-and-environment | First run registers parameters; then *Build with Parameters*; skipped stages |
| 03-agents-and-labels | Needs the agent below; `stash`/`unstash` across nodes; archived artifact |
| 04-parallel-retry-post | Three parallel branches; `retry(3)` re-runs a flaky step; `post` conditions |
| 05-credentials | Create the credentials first (comment at the top); secrets printed as `****` |
| 06-manual-approval | The build pauses; click **Deploy** or **Abort** on the build page |


### Add an agent (optional)

1. Manage Jenkins → Nodes → **New Node** → `agent-1` → Permanent Agent.
2. Executors `1`; Remote root `/home/jenkins/agent`; Labels `python linux`; Usage *Only build jobs with label expressions matching this node*; Launch *by connecting it to the controller* with **Use WebSocket** ticked.
3. Save, open `agent-1`, copy the secret into `.env` as `JENKINS_AGENT_SECRET=...`.
4. `docker compose --profile agent up -d --build` → `docker compose logs agent` shows `Connected`.
5. Run `03-agents-and-labels`: the first stage logs `Running on agent-1`.


### A scheduled trigger

Add `triggers { cron('H/5 * * * *') }` to `01-hello-world`, run it once to register the trigger, and within five minutes a build starts with the cause *Started by timer*. Remove it again afterwards.


## 6.4 The main pipeline: triggered by git push


### Create the job

| Field | Value |
| --- | --- |
| New Item | `jenkins-poc` → **Pipeline** |
| Definition | Pipeline script from SCM |
| SCM / Repository URL | Git · `file:///git/jenkins-poc.git` (no credentials needed locally) |
| Branch Specifier | `*/main` |
| Script Path | `Jenkinsfile` |

Save → **Build Now** once. This first run registers the `triggers` block from the Jenkinsfile.

**console output (excerpt)**

```
Branch: main | PR: no | Image tag: 1-d330fd7
============================== 8 passed in 0.12s ===============================
==> Deploying jenkins-demo-app:1-d330fd7 as container 'jenkins-demo-app' on port 5001 (previous: none)
==> Healthy: http://host.docker.internal:5001/health (attempt 1)
[SUCCESS] main build #1 (image jenkins-demo-app:1-d330fd7)
```


### The automatic flow

```
sed -i 's/Deployed by Jenkins!/Deployed by Jenkins on push!/' app/app.py
git commit -am "feat: new greeting"
git push
```

**push output**

```
remote: post-receive: Jenkins notified about file:///git/jenkins-poc.git
```

Within a few seconds build #2 starts. Its page says **Started by an SCM change**. When it is green:

```
curl -s localhost:5001/ ; echo
git rev-parse --short HEAD
```

**expected output (recorded while validating; sha differs)**

```
{"git_commit":"c049fe1","jenkins_build":"2","message":"Deployed by Jenkins on push!",
 "service":"jenkins-demo-app","version":"2-c049fe1"}
c049fe1
```

> **CHECK:** The `git_commit` in the response equals your local `HEAD`: the code you pushed is running, and nobody clicked anything in Jenkins.


## 6.5 Build results, history and logs

- Build page → **Pipeline Overview** / Stage View: duration of each stage; click a stage for its log only.
- **Test Result**: 8 tests; job page → *Test Result Trend*.
- **Changes**: commits included since the previous build.
- Console Output: every command (`+ ...`) with timestamps.
- Useful URLs: `/job/jenkins-poc/lastBuild/consoleText`, `/job/jenkins-poc/api/json?pretty=true`.


### Break each stage on purpose (then revert and push again)

| Change | Red stage |
| --- | --- |
| Add an unused `import os` at the top of `app/app.py` | Lint: `F401 'os' imported but unused` |
| Change `return a + b` to `return a - b` | Unit Tests: `test_add` fails; Test Result shows the assertion |
| `FROM python:3.12-slimm` in `app/Dockerfile` | Build Image |
| Change the gunicorn port in `app/Dockerfile` CMD to `6000` | Verify: health check never passes |


## 6.6 Branch builds (local pull-request validation)

A **Multibranch Pipeline** creates one job per branch. Feature branches are built and tested; only `main` deploys. This is how pull requests are validated before merging.

| Field | Value |
| --- | --- |
| New Item | `jenkins-poc-branches` → **Multibranch Pipeline** |
| Branch Sources | Add source → **Git** → Project Repository `file:///git/jenkins-poc.git` |
| Behaviours | Discover branches (default) |
| Build Configuration | by Jenkinsfile, Script Path `Jenkinsfile` |

> **WATCH OUT:** Both jobs now watch the same repository and both deploy `main`. Disable the `jenkins-poc` job (job page → *Disable Project*) while you use the multibranch job.

```
git switch -c feature/multiply
echo "# feature work" >> app/CHANGELOG.md
git add -A && git commit -m "feat: start multiply feature"
git push -u local feature/multiply
```

**console of jenkins-poc-branches » feature/multiply (recorded while validating)**

```
Branch: feature/multiply | PR: no | Image tag: 1-d330fd7
============================== 8 passed in 0.13s ===============================
Stage "Deploy" skipped due to when conditional
Stage "Verify" skipped due to when conditional
[SUCCESS] feature/multiply build #1 (image jenkins-demo-app:1-d330fd7)
```

Merge the branch locally and push `main`: the `main` sub-job builds **and deploys**.

```
git switch main && git merge --no-ff feature/multiply -m "merge: feature/multiply" && git push
```

> **CHECK:** The feature branch got its own job that tested without deploying; the merge to `main` deployed.


## 6.7 Backup and restore Jenkins

```
docker run --rm -v jenkins-lab_jenkins_home:/data -v "$(pwd -W):/backup" alpine \
  tar czf /backup/jenkins-backup.tar.gz -C /data .
ls -lh jenkins-backup.tar.gz           # contains encrypted credentials: never commit (*.tar.gz is ignored)
```


## 6.8 Part B (optional): GitHub integration

Do this part only if you want to practise with GitHub. It needs a free GitHub account and creates a **private** repository under your account. Nothing in Part A depends on it.

1. Create an empty **private** repository on GitHub, for example `jenkins-poc`. Add it as a second remote and push: `git remote add origin https://github.com/<you>/jenkins-poc.git && git push -u origin main`.
2. Create a **fine-grained personal access token**: only that repository; permissions Contents *read*, Metadata *read*, Commit statuses *read & write*, Pull requests *read*; expiry 30–90 days.
3. Jenkins → Manage Jenkins → Credentials → Global → Add: *Username with password*, username = your GitHub login, password = the token, ID `github-pat`.
4. Webhook relay: open https://smee.io/new, put the URL into `.env` as `SMEE_URL=...`, run `docker compose --profile webhook up -d`.
5. GitHub repo → Settings → Webhooks → Add: Payload URL = smee URL, content type `application/json`, a random secret, events *Pushes* and *Pull requests*.
6. Jenkins → Manage Jenkins → System → GitHub → Advanced → Shared secret: a *Secret text* credential with the same webhook secret.
7. Create a Multibranch Pipeline with Branch Source **GitHub** (credentials `github-pat`, repository URL), behaviours *Discover branches* and *Discover pull requests from origin*.
8. Open a pull request: Jenkins builds job `PR-1` (Deploy skipped because `CHANGE_ID` is set) and the PR shows a Jenkins status check. Merge it: the `main` job deploys.

> **WATCH OUT:** Anyone who knows your smee URL can read the webhook payloads (repository name, commit messages). Do not share it; for sensitive code stay with Part A.


# 7. Troubleshooting


## 7.1 Jenkins and Git integration

| Symptom | Root cause | Solution |
| --- | --- | --- |
| `./scripts/...: Permission denied` (exit 126) | Script committed from Windows without the executable bit | Call scripts with `bash scripts/...` (as the Jenkinsfile does) or `git update-index --chmod=+x` |
| `fatal: detected dubious ownership in repository` | Mounted repo owned by another user | The image runs `git config --system --add safe.directory '*'`; rebuild the image |
| `file:///git/... is not allowed` / local checkout refused | `ALLOW_LOCAL_CHECKOUT` missing | Check `JAVA_OPTS` in `docker-compose.yml`; `docker compose up -d` |
| Push prints `could not reach Jenkins` | Jenkins stopped or another port | Start Jenkins; set `JENKINS_URL` and re-run `create-local-repo.sh` |
| Hook says *notified* but no build | Job never ran (trigger not registered), URL differs, or no new commit | Run the job once manually; URL must be exactly `file:///git/jenkins-poc.git` |
| `ls: cannot access /git` inside Jenkins | Wrong `GIT_SERVER_DIR` | Must point to `../git-server` relative to the compose file |
| `permission denied ... docker.sock` | Wrong group id | Docker Desktop: `DOCKER_GID=0`; Linux: `stat -c %g /var/run/docker.sock` |
| `Waiting for next available executor on 'python'` | No online node with that label | Start the agent or fix the label |
| Agent log `None of the protocols were accepted` | WebSocket not enabled on the node | Tick *Use WebSocket* |
| `No such DSL method 'xyz'` | Plugin missing | Add to `plugins.txt`, rebuild the image |
| `Scripts not permitted to use method ...` | Groovy sandbox | Approve in *In-process Script Approval* only if trusted |
| `Health check UNHEALTHY` | App did not start | `docker logs jenkins-demo-app` |
| `Bind for 0.0.0.0:5001 failed` | Port in use | Stop the other process or change `APP_PORT` |
| Build twice per push | Two jobs watch the same repo / poll + webhook | Disable one job / one trigger |


## 7.2 Where to look

| Need | Location |
| --- | --- |
| Why a build started | Top of the build page (*Started by ...*) |
| First error | Pipeline Overview → first red stage → its log |
| Hook / notification activity | Push output (`remote: post-receive: ...`); Manage Jenkins → System Log |
| Multibranch discovery | Multibranch job → Scan Repository Log |
| Jenkins itself | `docker compose logs -f jenkins` |

**Golden rule:** reproduce the failing command inside the same environment: `docker compose exec jenkins bash`, then `cd /var/jenkins_home/workspace/jenkins-poc` (before `cleanWs`).


# 8. Real-world use cases

| Scenario | How it is done in practice |
| --- | --- |
| Pull-request validation | Multibranch / Organization Folder jobs build every PR and report a required status check; merging is blocked until green |
| Push-to-deploy for `main` | Webhook-triggered pipeline builds, tests and deploys `main` to a test environment automatically |
| Jenkins as code | Image with `plugins.txt`, Configuration-as-Code plugin (JCasC) and Jenkinsfiles in Git: Jenkins can be rebuilt from scratch |
| Scaling builds | Controller with 0 executors, ephemeral agents in Kubernetes or cloud VMs, labelled by toolchain |
| Secrets | Folder-scoped credentials, GitHub Apps instead of personal tokens, Vault integration |
| Self-hosted Git | GitLab, Gitea or Bitbucket Server notify Jenkins exactly like the local hook (`/git/notifyCommit` or plugin-specific webhooks) |


# 9. Learning outcomes

- Install Jenkins reproducibly and explain every part of the Compose file and image.
- Explain controller, agents, executors, labels, workspaces, jobs, builds, plugins and credentials.
- Create Freestyle, Pipeline and Multibranch jobs and choose the right trigger.
- Connect a Git server to Jenkins so that every push builds automatically, and explain how notifications work.
- Write, read and debug a Declarative Jenkinsfile with conditions, post actions and test reports.
- Validate branches (pull requests) without deploying them.
- Use credentials safely and explain masking and least privilege.
- Troubleshoot builds from the first red stage, with logs, test reports and the build cause.


## 9.1 Interview questions this POC prepares you for

- **Controller vs agent?** The controller orchestrates and stores; agents execute steps on executors.
- **Freestyle vs Pipeline vs Multibranch?** UI-configured / Jenkinsfile / one job per branch and PR.
- **Declarative vs Scripted?** Structured and validated vs free-form Groovy.
- **Webhook vs polling?** Push notification (instant, needs reachability) vs periodic asking (delayed, works behind firewalls). `notifyCommit` combines both: a push notification that triggers a targeted poll.
- **What happens when a developer pushes?** Hook/webhook → Jenkins matches the repo URL → poll/scan → build queued → executor checks out the commit → stages → status reported.
- **How do you avoid deploying pull requests?** `when` conditions on branch / `CHANGE_ID`, and no deploy credentials for PR builds.
- **How are credentials protected?** Encrypted store, referenced by ID, masked, scoped, least privilege.
- **Risk of mounting docker.sock?** Root-equivalent access to the host.
- **Build waits for an executor: why?** No node with that label online or all executors busy.
- **How do you make Jenkins reproducible?** Image + `plugins.txt` + JCasC + Jenkinsfiles + backups.

> **CHECK:** **Done when:** a push to `main` builds and deploys automatically (6.4), a feature branch builds without deploying (6.6), and you can explain every stage of the Jenkinsfile. Keep Jenkins running for POC 4.
