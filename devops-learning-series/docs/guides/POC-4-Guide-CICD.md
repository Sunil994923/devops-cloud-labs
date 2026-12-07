# POC 4 · End-to-end CI/CD pipeline with rollback

> A git push triggers Jenkins: dependencies, build, tests with a coverage gate, quality checks, image, registry, deployment, health checks and automatic rollback of bad releases.

**Series:** DEVOPS LEARNING SERIES · POC 4 OF 4 · LOCAL HANDS-ON GUIDE

- **Working folder:** `C:\Sunil\devops-labs\04-cicd-poc`  (+ `git-server`, Jenkins from POC 3)
- **Prerequisites:** POC 3 completed and its Jenkins running (http://localhost:8080); POCs 1–2 recommended
- **Mode:** Fully local: local Git server, local Jenkins, local registry `localhost:5000`, deployment to the local Docker host. Kubernetes target and Docker Hub are optional
- **Time:** About 5–6 hours
- **Status:** Written 2026-11-24. The Docker-target pipeline was executed end to end while writing: push-triggered release, simulated bad release with automatic rollback, manual rollback by tag. The Kubernetes target was validated only with kubeconform.


## Related documents

- **Hands-on runbook (same POC):** [../runbooks/POC-4-Runbook-CICD.md](../runbooks/POC-4-Runbook-CICD.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/runbooks/POC-4-Runbook-CICD.md)
- **Previous: POC 3:** [../guides/POC-3-Guide-Jenkins.md](../guides/POC-3-Guide-Jenkins.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/guides/POC-3-Guide-Jenkins.md)
- **Series index:** [../00-Start-Here.md](../00-Start-Here.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/00-Start-Here.md)
- **Code folder:** [../../04-cicd-poc/](../../04-cicd-poc/) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/04-cicd-poc)

## Contents

- [1. Introduction and objectives](#1-introduction-and-objectives)
  - [1.1 What this POC is about](#11-what-this-poc-is-about)
  - [1.2 The pipeline you will implement](#12-the-pipeline-you-will-implement)
  - [1.3 Final demonstration](#13-final-demonstration)
  - [1.4 Learning objectives](#14-learning-objectives)
- [2. Theoretical concepts](#2-theoretical-concepts)
  - [2.1 CI, continuous delivery and continuous deployment](#21-ci-continuous-delivery-and-continuous-deployment)
  - [2.2 Quality gates](#22-quality-gates)
  - [2.3 Artifacts, tags and registries](#23-artifacts-tags-and-registries)
  - [2.4 Deployment strategies](#24-deployment-strategies)
  - [2.5 Health checks, failure handling and rollback](#25-health-checks-failure-handling-and-rollback)
- [3. Prerequisites and environment setup](#3-prerequisites-and-environment-setup)
- [4. Architecture and workflow](#4-architecture-and-workflow)
  - [4.1 End-to-end flow](#41-end-to-end-flow)
  - [4.2 Where each part runs](#42-where-each-part-runs)
  - [4.3 Folder structure](#43-folder-structure)
- [5. Step-by-step hands-on implementation](#5-step-by-step-hands-on-implementation)
  - [5.1 The application](#51-the-application)
  - [5.2 The pipeline](#52-the-pipeline)
  - [5.3 Deployment, verification and rollback scripts](#53-deployment-verification-and-rollback-scripts)
  - [5.4 Kubernetes manifests](#54-kubernetes-manifests)
  - [5.5 Registry, monitoring and repository files](#55-registry-monitoring-and-repository-files)
- [6. Execution and validation](#6-execution-and-validation)
  - [6.1 Start the registry and push the project to the local Git server](#61-start-the-registry-and-push-the-project-to-the-local-git-server)
  - [6.2 Create the Jenkins job](#62-create-the-jenkins-job)
  - [6.3 The twelve stages: what you see and how to verify](#63-the-twelve-stages-what-you-see-and-how-to-verify)
  - [6.4 Failure handling and rollback](#64-failure-handling-and-rollback)
  - [6.5 Optional: publish to Docker Hub](#65-optional-publish-to-docker-hub)
  - [6.6 Optional: deploy to Kubernetes](#66-optional-deploy-to-kubernetes)
  - [6.7 Monitoring the deployment](#67-monitoring-the-deployment)
  - [6.8 Final validation checklist and clean-up](#68-final-validation-checklist-and-clean-up)
- [7. Troubleshooting](#7-troubleshooting)
  - [7.1 Find the failing stage first](#71-find-the-failing-stage-first)
  - [7.2 Diagnostics cheat-sheet](#72-diagnostics-cheat-sheet)
- [8. Real-world use cases](#8-real-world-use-cases)
- [9. Learning outcomes](#9-learning-outcomes)
  - [9.1 Interview questions this POC prepares you for](#91-interview-questions-this-poc-prepares-you-for)
- [Appendix: optional GitHub Actions workflow](#appendix-optional-github-actions-workflow)


# 1. Introduction and objectives


## 1.1 What this POC is about

**CI/CD** turns a code change into a running, verified release without manual steps. **Continuous integration** builds and tests every change; **continuous delivery/deployment** packages the tested result and releases it. The pipeline must also protect users: quality gates stop bad code early, and post-deployment checks with **automatic rollback** stop bad releases.

This POC is the capstone of the series. It combines the Dockerfile and tagging patterns of POC 1, the environments, smoke tests and Kubernetes knowledge of POC 2, and the Jenkins + Git integration of POC 3 into one automated workflow.


## 1.2 The pipeline you will implement

| # | Requirement | Implementation |
| --- | --- | --- |
| 1 | Source code checkout | `checkout scm` from the local Git server; tag `<version>-<build>-<sha>` |
| 2 | Automated dependency installation | Python virtual environment with pinned `requirements-dev.txt` |
| 3 | Application build | `compileall` syntax check + versioned `.tar.gz` artifact (archived) |
| 4 | Unit testing | pytest + JUnit report + coverage report; fails below **80 %** |
| 5 | Code quality and validation | Parallel: flake8, bandit (security), hadolint (Dockerfile), kubeconform (Kubernetes YAML) |
| 6 | Docker image creation | Build args put version, commit and build number into the image |
| 7 | Docker image tagging | `1.0.0-12-a1b2c3d` (immutable), `sha-a1b2c3d`, `latest` |
| 8 | Publish to a registry | Local `registry:2` on `localhost:5000` (default) or Docker Hub (optional) |
| 9 | Automated deployment | Local Docker host on port 8000, or Kubernetes rolling update (optional) |
| 10 | Post-deployment health checks | `/health` polling + smoke tests + running-version verification |
| 11 | Deployment failure handling | `post { failure }` handlers, timeouts, archived diagnostics, clear status |
| 12 | Rollback | Automatic (previous image / `kubectl rollout undo`) and manual (`ROLLBACK_TO_TAG`) |


## 1.3 Final demonstration

- `git push` → all 12 stages green → `curl localhost:8000` shows the new build and commit.
- Build with **SIMULATE_BAD_RELEASE**: tests pass, the release deploys, `/health` returns 500, the pipeline restores the previous version, re-verifies it and fails the build with *ROLLED BACK*: users never see the broken version for more than ~45 seconds.
- Build with **ROLLBACK_TO_TAG**: the build stages are skipped and an older tag is redeployed from the registry in about a minute.


## 1.4 Learning objectives

1. Explain every stage of a production-style CI/CD pipeline and why it exists.
2. Enforce quality with tests, coverage, linting, security scanning and manifest validation.
3. Produce immutable, traceable images and publish them to a registry.
4. Deploy automatically and verify the deployment from outside the application.
5. Handle deployment failures and roll back automatically and manually.
6. Explain how Docker, DevOps practices, Jenkins and Git integration fit together end to end.


# 2. Theoretical concepts


## 2.1 CI, continuous delivery and continuous deployment

| Practice | Definition | Stages here |
| --- | --- | --- |
| Continuous Integration | Every change is built and tested automatically | 1–6 |
| Continuous Delivery | Every green build is packaged and can be released at any time | 7–8 |
| Continuous Deployment | Every green build on `main` is released automatically | 9–12 |


## 2.2 Quality gates

A **quality gate** is a check whose failure stops the pipeline. Gates are cheapest early: a failing unit test costs seconds, a bug in production costs hours. This pipeline has five gates before an image is built.

| Gate | Tool | Catches | Fails when |
| --- | --- | --- | --- |
| Unit tests + coverage | pytest, pytest-cov | Regressions, untested code | Any failure or coverage < 80 % |
| Lint | flake8 | Unused imports, undefined names, style | Any finding |
| Security (SAST) | bandit | Insecure patterns (bind to 0.0.0.0, `eval`, weak hashes) | Medium/high severity |
| Dockerfile lint | hadolint | Unpinned base images, missing `--no-cache-dir`, root user | Any rule violation |
| Manifest validation | kubeconform `-strict` | Invalid or misspelled Kubernetes fields | Schema violation |

> **NOTE:** While this POC was being built, the very first pipeline run failed at bandit with `B104: Possible binding to all interfaces` because the development server was started with `host="0.0.0.0"`. The fix (default `127.0.0.1`, configurable through `HOST`) is in `app/app.py`. The gate found a real issue.


## 2.3 Artifacts, tags and registries

**Build once, deploy many:** one immutable image per build is published and every deployment references it by its unique tag. The tag `1.0.0-12-a1b2c3d` contains the semantic version (from `VERSION`), the Jenkins build number and the git commit. The running app reports the same values at `GET /`, so you can always answer *which code is running?*. `latest` is convenience only and is never moved to a known-bad build.


## 2.4 Deployment strategies

| Strategy | How | Downtime | Here |
| --- | --- | --- | --- |
| Recreate | Stop old, start new | Seconds | Docker target |
| Rolling update | Replace Pods gradually; new must be READY first | None | Kubernetes target |
| Blue/green | Two environments, switch traffic | None, instant switch back | Theory |
| Canary | Small share of traffic first, watch metrics | None | Theory |


## 2.5 Health checks, failure handling and rollback

Tests prove the code works in the build environment; only a check **after** deployment proves the release works where users are. The pipeline checks `/health` until it returns 200, runs smoke tests against real endpoints, and verifies that the running version equals the tag it just deployed. If any check fails, the failure handler restores the previous version and verifies it.

```text
Diagram (nodes):
  [dep] Deploying
  [ver] Verifying / health + smoke + version
  [ok] Healthy / build SUCCESS
  [rb] Rolling back / previous image / undo
  [rbd] Rolled back / build FAILURE, users OK
  [man] Manual action / no previous version
Edges:
  dep -> ver (started)
  ver -> ok (all checks pass)
  ver -> rb (any check fails)
  dep -> rb (deploy error)
  rb -> rbd (previous healthy)
  rb -> man (nothing to restore)
```
*Figure 1. States of a deployment and how the pipeline reacts (red dashed = failure path).*

| Rollback method | How | Trade-off |
| --- | --- | --- |
| Redeploy previous immutable tag (here) | Same pipeline, older tag | Simple; needs immutable tags |
| `kubectl rollout undo` (here) | Kubernetes keeps old ReplicaSets | Instant; Kubernetes only |
| Feature flag off | Disable the feature, not the release | No redeploy; needs flags in code |
| Roll forward | Quick fix + new release | When rollback is impossible (e.g. DB migration) |


# 3. Prerequisites and environment setup

| Resource | Minimum | Recommended |
| --- | --- | --- |
| CPU | 4 cores | 6+ cores |
| RAM | 8 GB | 16 GB |
| Disk | 15 GB free | 30 GB free |

| Requirement | Check |
| --- | --- |
| Jenkins from POC 3 running | `curl -s -o /dev/null -w '%{http_code}' localhost:8080/login` → `200` |
| Jenkins sees the local Git server | `docker exec jenkins ls -ld /git` |
| Docker Desktop + Git Bash | `docker version`, `git --version` |
| Free ports | 5000 (registry), 8000 (app), 9091 (Prometheus, optional), 30090 (Kubernetes, optional) |
| Kubernetes (optional, 6.6) | Docker Desktop → Settings → Kubernetes → Enable |

**Git Bash**

```
export MSYS_NO_PATHCONV=1           # Git Bash: keep /paths unchanged (see POC 1, 3.4)
mkdir -p /c/Sunil/devops-labs/04-cicd-poc
cd /c/Sunil/devops-labs/04-cicd-poc
mkdir -p app/tests k8s scripts infra monitoring .github/workflows
```

| Item | Cost |
| --- | --- |
| Jenkins, registry, Docker target | Free, local |
| Docker Hub (optional, 6.5) | Free plan; pushed repositories are public unless you change them |
| GitHub Actions workflow (optional, appendix) | Manual trigger only; free minutes on GitHub |
| Cloud | Never used |


# 4. Architecture and workflow


## 4.1 End-to-end flow

```text
Diagram (nodes):
  [dev] Developer / git push
  [git] Local Git / cicd-poc.git
  [ci] Jenkins stages 1-6 / deps · build · tests / quality gates · image
  [tag] 7 Tag · 8 Push
  [reg] Registry / localhost:5000
  [deploy] 9 Deploy / docker | kubernetes
  [app] App :8000 / or k8s :30090
  [hc] 10 Health check / health · smoke · version
  [rb] 11-12 Failure handling / automatic rollback
  [prom] Prometheus / /metrics
Edges:
  dev -> git
  git -> ci
  ci -> tag
  tag -> reg (push)
  tag -> deploy
  reg -> app (pull)
  deploy -> app
  deploy -> hc (verify)
  hc -> rb (fail)
  prom -> app (scrape)
```
*Figure 2. One push (the post-receive hook notifies Jenkins), twelve stages, verified deployment with automatic rollback.*


## 4.2 Where each part runs

```text
Diagram (nodes):
  [jen] jenkins container / Python · Docker CLI · kubectl
  [reg] local-registry / :5000
  [app] cicd-demo-app / :8000
  [prom] prometheus / :9091 (optional)
  [k8s] Kubernetes (optional) / namespace cicd-demo
  [git] /git (bind mount) / bare repositories
Edges:
  jen -> reg (push)
  reg -> app (pull)
  jen -> k8s (kubeconfig
credential)
```
*Figure 3. Jenkins drives the host's Docker daemon; health checks reach apps via host.docker.internal.*


## 4.3 Folder structure

**folder structure (26 files)**

```
04-cicd-poc/
├── Jenkinsfile                        # the 12-stage pipeline
├── VERSION                            # semantic version, first part of the image tag
├── app/                               # Inventory API, tests, Dockerfile, setup.cfg (tool configuration)
├── k8s/                               # namespace, configmap, deployment (IMAGE_PLACEHOLDER), service
├── scripts/                           # create-local-repo, deploy_docker, deploy_k8s,
│                                      # rollback_docker, rollback_k8s, health_check
├── infra/docker-compose.registry.yml  # local registry:2
├── monitoring/                        # Prometheus scraping the deployed app
├── .github/workflows/                 # optional GitHub Actions workflow (not used locally)
├── .env.example  .gitignore  .gitattributes
```


# 5. Step-by-step hands-on implementation


## 5.1 The application

An *Inventory* API that reports its build metadata and exposes health, readiness and metrics. `APP_BROKEN=true` (baked in at build time when you simulate a bad release) makes `/health` and `/ready` fail.

**04-cicd-poc/app/app.py  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/app/app.py**

```
"""
End-to-End CI/CD POC - "Inventory" API.

    GET /                  service info: version, git commit, build number
    GET /health            liveness  (Docker HEALTHCHECK, Kubernetes livenessProbe, pipeline health check)
    GET /ready             readiness (Kubernetes readinessProbe)
    GET /metrics           Prometheus metrics
    GET /api/items         list inventory items
    GET /api/items/<id>    one item (404 if unknown)

APP_BROKEN=true (baked in with `--build-arg APP_BROKEN=true`, pipeline parameter
SIMULATE_BAD_RELEASE) makes /health and /ready fail - a realistic "bad release"
that the pipeline must detect and roll back.
"""

import os

from flask import Flask, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

APP_VERSION = os.getenv("APP_VERSION", "dev")
GIT_COMMIT = os.getenv("GIT_COMMIT", "unknown")
BUILD_NUMBER = os.getenv("BUILD_NUMBER", "local")
APP_ENV = os.getenv("APP_ENV", "local")

ITEMS = [
    {"id": 1, "name": "Laptop", "quantity": 12},
    {"id": 2, "name": "Monitor", "quantity": 30},
    {"id": 3, "name": "Keyboard", "quantity": 54},
]

REQUESTS = Counter("inventory_requests_total", "Requests by endpoint and status", ["endpoint", "status"])


def is_broken() -> bool:
    return os.getenv("APP_BROKEN", "false").lower() == "true"


def create_app() -> Flask:
    app = Flask(__name__)

    @app.after_request
    def count(response):
        endpoint = request.url_rule.rule if request.url_rule else "unknown"
        if endpoint != "/metrics":
            REQUESTS.labels(endpoint, response.status_code).inc()
        return response

    @app.get("/")
    def index():
        return jsonify(
            service="cicd-demo-app",
            version=APP_VERSION,
            git_commit=GIT_COMMIT,
            build=BUILD_NUMBER,
            environment=APP_ENV,
        )

    @app.get("/health")
    def health():
        if is_broken():
            return jsonify(status="broken", reason="simulated bad release"), 500
        return jsonify(status="ok", version=APP_VERSION)

    @app.get("/ready")
    def ready():
        if is_broken():
            return jsonify(status="not ready"), 503
        return jsonify(status="ready")

    @app.get("/metrics")
    def metrics():
        return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

    @app.get("/api/items")
    def list_items():
        return jsonify(items=ITEMS, count=len(ITEMS))

    @app.get("/api/items/<int:item_id>")
    def get_item(item_id: int):
        for item in ITEMS:
            if item["id"] == item_id:
                return jsonify(item)
        return jsonify(error=f"item {item_id} not found"), 404

    return app


app = create_app()

if __name__ == "__main__":
    # Development server only - the container runs gunicorn (see Dockerfile).
    # Default to localhost: binding to 0.0.0.0 is flagged by bandit (B104) because it
    # exposes the dev server on every network interface. Set HOST explicitly if needed.
    app.run(host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "8000")))
```

**04-cicd-poc/app/tests/test_app.py  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/app/tests/test_app.py**

```
import pytest

import app as app_module


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.delenv("APP_BROKEN", raising=False)
    flask_app = app_module.create_app()
    flask_app.config["TESTING"] = True
    return flask_app.test_client()


def test_index_contains_build_metadata(client):
    body = client.get("/").get_json()
    assert body["service"] == "cicd-demo-app"
    assert {"version", "git_commit", "build"} <= body.keys()


def test_health_ok(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_ready_ok(client):
    assert client.get("/ready").status_code == 200


def test_list_items(client):
    body = client.get("/api/items").get_json()
    assert body["count"] == 3
    assert body["items"][0]["name"] == "Laptop"


def test_get_item(client):
    assert client.get("/api/items/2").get_json()["name"] == "Monitor"


def test_unknown_item_returns_404(client):
    assert client.get("/api/items/99").status_code == 404


def test_metrics_exposed(client):
    client.get("/api/items")
    assert b"inventory_requests_total" in client.get("/metrics").data


def test_broken_release_fails_health(client, monkeypatch):
    monkeypatch.setenv("APP_BROKEN", "true")
    assert client.get("/health").status_code == 500
    assert client.get("/ready").status_code == 503
```

`setup.cfg` configures flake8, pytest and coverage in one place:

**04-cicd-poc/app/setup.cfg  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/app/setup.cfg**

```
# Central configuration for the code-quality tools used by the pipeline.

[flake8]
max-line-length = 120
exclude = .venv,__pycache__,reports,dist

[tool:pytest]
pythonpath = .
testpaths = tests

[coverage:run]
source = .
omit =
    tests/*
    .venv/*

[coverage:report]
show_missing = true
```

**04-cicd-poc/app/requirements.txt  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/app/requirements.txt**

```
flask==3.1.2
gunicorn==23.0.0
prometheus-client==0.23.1
```

**04-cicd-poc/app/requirements-dev.txt  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/app/requirements-dev.txt**

```
-r requirements.txt
pytest==8.4.2
pytest-cov==7.0.0
flake8==7.3.0
bandit==1.8.6
```

**04-cicd-poc/app/Dockerfile  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/app/Dockerfile**

```
# Production image for the Inventory API (built by the Jenkinsfile, stage "Docker Build").
FROM python:3.12-slim

# Build metadata injected by the pipeline -> visible at GET / and in `docker inspect`
ARG APP_VERSION=dev
ARG GIT_COMMIT=unknown
ARG BUILD_NUMBER=local
# Pipeline parameter SIMULATE_BAD_RELEASE -> bakes a broken health check into the image
ARG APP_BROKEN=false

LABEL org.opencontainers.image.title="cicd-demo-app" \
      org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.revision="${GIT_COMMIT}"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    APP_VERSION=${APP_VERSION} \
    GIT_COMMIT=${GIT_COMMIT} \
    BUILD_NUMBER=${BUILD_NUMBER} \
    APP_BROKEN=${APP_BROKEN}

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
 && useradd --uid 1000 --create-home appuser
COPY --chown=appuser:appuser app.py .

USER 1000
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
  CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "4", "app:app"]
```

**04-cicd-poc/app/.dockerignore  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/app/.dockerignore**

```
__pycache__/
*.pyc
.pytest_cache/
.venv/
reports/
dist/
tests/
.coverage
coverage.xml
setup.cfg
requirements-dev.txt
Dockerfile
.dockerignore
```

**04-cicd-poc/VERSION  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/VERSION**

```
1.0.0
```


## 5.2 The pipeline

Read it together with section 6.3, which explains every stage. Helper functions at the top decide the branch, whether this build deploys, whether it is a manual rollback, and how to roll back.

**04-cicd-poc/Jenkinsfile  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/Jenkinsfile**

```
// =============================================================================
// End-to-End CI/CD pipeline
//
//  1 Checkout            5 Code Quality (parallel)   9  Deploy (docker | kubernetes)
//  2 Install Dependencies 6 Docker Build              10 Health Check (+ smoke tests)
//  3 Build               7 Docker Tag                11 Failure handling  (post blocks)
//  4 Unit Tests          8 Push Image                12 Rollback           (automatic / manual)
//
// Runs on the Jenkins from repo "jenkins-github-integration-poc".
// Credentials (Manage Jenkins -> Credentials), only needed for the matching options:
//   github-pat            Username+token  - clone this private repo        (always)
//   registry-credentials  Username+token  - push to Docker Hub             (REGISTRY != localhost)
//   kubeconfig            Secret file     - deploy to Kubernetes           (DEPLOY_TARGET = kubernetes)
// =============================================================================

def currentBranch() {
    return env.BRANCH_NAME ?: (env.GIT_BRANCH ?: 'unknown').replaceFirst(/^origin\//, '')
}

// Only main deploys; pull requests and feature branches stop after the image build.
def isDeployable() {
    return currentBranch() == 'main' && !env.CHANGE_ID
}

def isRollbackRun() {
    return !(env.ROLLBACK_TO_TAG ?: '').trim().isEmpty()
}

// Stage 12 - rollback, called from the failure handlers of Deploy and Health Check.
def rollback() {
    echo "[WARNING] Deployment of ${env.IMAGE_REPO}:${env.IMAGE_TAG} failed"
    echo "[WARNING] Starting automatic rollback (${env.DEPLOY_TARGET})"
    env.ROLLED_BACK = 'attempted'
    if (env.DEPLOY_TARGET == 'kubernetes') {
        withCredentials([file(credentialsId: 'kubeconfig', variable: 'KUBECONFIG')]) {
            if (sh(script: 'bash scripts/rollback_k8s.sh', returnStatus: true) == 0) {
                env.ROLLED_BACK = 'true'
            }
        }
    } else {
        def rc = sh(script: 'bash scripts/rollback_docker.sh', returnStatus: true)
        if (rc == 0) {
            // verify the restored version (no version expectation: it's the previous one)
            withEnv(['EXPECTED_VERSION=']) {
                if (sh(script: "bash scripts/health_check.sh ${env.DOCKER_APP_URL}", returnStatus: true) == 0) {
                    env.ROLLED_BACK = 'true'
                }
            }
        } else if (rc == 2) {
            env.ROLLED_BACK = 'nothing-to-restore'
        }
    }
    echo "Rollback result: ${env.ROLLED_BACK}"
}

pipeline {
    agent any

    parameters {
        choice(name: 'DEPLOY_TARGET', choices: ['docker', 'kubernetes'],
               description: 'docker = local Docker host (:8000); kubernetes = local cluster (:30090)')
        string(name: 'REGISTRY', defaultValue: 'localhost:5000',
               description: 'localhost:5000 (local registry, no login) or docker.io/<your-dockerhub-user>')
        booleanParam(name: 'SIMULATE_BAD_RELEASE', defaultValue: false,
               description: 'Build an image whose /health fails -> watch the pipeline roll back')
        string(name: 'ROLLBACK_TO_TAG', defaultValue: '',
               description: 'Manual rollback: redeploy an existing tag, skip the build (e.g. 1.0.0-7-a1b2c3d)')
    }

    triggers {
        pollSCM('')      // poll only when the local post-receive hook notifies Jenkins
        githubPush()     // GitHub mode: webhook -> /github-webhook/
    }

    options {
        skipDefaultCheckout()
        timestamps()
        timeout(time: 30, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '30'))
        disableConcurrentBuilds()
    }

    environment {
        IMAGE_NAME      = 'cicd-demo-app'
        // `?:` defaults make the very first build (before Jenkins knows the parameters) work too
        DEPLOY_TARGET   = "${params.DEPLOY_TARGET ?: 'docker'}"
        REGISTRY        = "${params.REGISTRY ?: 'localhost:5000'}"
        ROLLBACK_TO_TAG = "${params.ROLLBACK_TO_TAG ?: ''}"
        IMAGE_REPO      = "${REGISTRY}/${IMAGE_NAME}"
        DOCKER_APP_URL  = 'http://host.docker.internal:8000'
        K8S_FORWARD_PORT = '18080'
        PIP_DISABLE_PIP_VERSION_CHECK = '1'
    }

    stages {
        // ---------------------------------------------------------------- 1
        stage('Checkout') {
            steps {
                script {
                    def scmVars = checkout scm
                    env.GIT_BRANCH = scmVars.GIT_BRANCH ?: ''
                    env.GIT_SHORT  = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                    env.APP_VERSION = readFile('VERSION').trim()
                    // Immutable, traceable tag: <semver>-<build>-<commit>
                    env.IMAGE_TAG = isRollbackRun() ? env.ROLLBACK_TO_TAG.trim()
                                                    : "${env.APP_VERSION}-${env.BUILD_NUMBER}-${env.GIT_SHORT}"
                    currentBuild.description = "${env.IMAGE_TAG} -> ${env.DEPLOY_TARGET}" +
                        (params.SIMULATE_BAD_RELEASE ? ' (bad release)' : '') +
                        (isRollbackRun() ? ' (manual rollback)' : '')
                }
                sh 'git log -1 --pretty="Commit %h by %an: %s"'
                echo "Branch ${currentBranch()} | target ${env.DEPLOY_TARGET} | registry ${env.REGISTRY}"
                echo "Image tag ${env.IMAGE_TAG}"
            }
        }

        // ---------------------------------------------------------------- 2
        stage('Install Dependencies') {
            when { not { expression { isRollbackRun() } } }
            steps {
                dir('app') {
                    sh '''
                        python3 -m venv .venv
                        . .venv/bin/activate
                        pip install -q -r requirements-dev.txt
                        pip freeze > reports-pip-freeze.txt
                    '''
                }
            }
        }

        // ---------------------------------------------------------------- 3
        stage('Build') {
            when { not { expression { isRollbackRun() } } }
            steps {
                dir('app') {
                    sh '''
                        . .venv/bin/activate
                        python -m compileall -q app.py          # syntax check of the application
                        mkdir -p dist
                        tar czf "dist/cicd-demo-app-${IMAGE_TAG}.tar.gz" app.py requirements.txt
                    '''
                }
                archiveArtifacts artifacts: 'app/dist/*.tar.gz', fingerprint: true
            }
        }

        // ---------------------------------------------------------------- 4
        stage('Unit Tests') {
            when { not { expression { isRollbackRun() } } }
            steps {
                dir('app') {
                    sh '''
                        . .venv/bin/activate
                        mkdir -p reports
                        python -m pytest -v \
                          --junitxml=reports/junit.xml \
                          --cov --cov-report=term --cov-report=xml:reports/coverage.xml \
                          --cov-fail-under=80
                    '''
                }
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'app/reports/junit.xml'
                    recordCoverage(tools: [[parser: 'COBERTURA', pattern: 'app/reports/coverage.xml']],
                                   sourceDirectories: [[path: 'app']])
                }
            }
        }

        // ---------------------------------------------------------------- 5
        stage('Code Quality') {
            when { not { expression { isRollbackRun() } } }
            parallel {
                stage('Lint (flake8)') {
                    steps {
                        dir('app') {
                            sh '''
                                . .venv/bin/activate
                                mkdir -p reports
                                flake8 --output-file=reports/flake8.txt --tee .
                            '''
                        }
                    }
                    post {
                        always {
                            recordIssues(enabledForFailure: true,
                                         tools: [flake8(pattern: 'app/reports/flake8.txt')])
                        }
                    }
                }
                stage('Security (bandit)') {
                    steps {
                        dir('app') {
                            // -ll: fail on MEDIUM and HIGH severity findings
                            sh '. .venv/bin/activate && bandit -r . -x ./.venv,./tests -ll'
                        }
                    }
                }
                stage('Dockerfile (hadolint)') {
                    steps {
                        sh 'docker run --rm -i hadolint/hadolint:v2.12.0 < app/Dockerfile && echo "Dockerfile OK"'
                    }
                }
                stage('K8s manifests (kubeconform)') {
                    steps {
                        // stdin is used because the workspace path doesn't exist on the Docker host
                        sh '''
                            for f in k8s/*.yaml; do echo "---"; cat "$f"; done \\
                              | docker run --rm -i ghcr.io/yannh/kubeconform:v0.6.7 -strict -summary -
                        '''
                    }
                }
            }
        }

        // ---------------------------------------------------------------- 6
        stage('Docker Build') {
            when { not { expression { isRollbackRun() } } }
            steps {
                sh """
                    docker build \
                      --build-arg APP_VERSION=${env.IMAGE_TAG} \
                      --build-arg GIT_COMMIT=${env.GIT_SHORT} \
                      --build-arg BUILD_NUMBER=${env.BUILD_NUMBER} \
                      --build-arg APP_BROKEN=${params.SIMULATE_BAD_RELEASE ? 'true' : 'false'} \
                      -t ${IMAGE_NAME}:${env.IMAGE_TAG} app
                """
            }
        }

        // ---------------------------------------------------------------- 7
        stage('Docker Tag') {
            when { allOf { not { expression { isRollbackRun() } }; expression { isDeployable() } } }
            steps {
                sh """
                    docker tag ${IMAGE_NAME}:${env.IMAGE_TAG} ${IMAGE_REPO}:${env.IMAGE_TAG}
                    docker tag ${IMAGE_NAME}:${env.IMAGE_TAG} ${IMAGE_REPO}:sha-${env.GIT_SHORT}
                    docker tag ${IMAGE_NAME}:${env.IMAGE_TAG} ${IMAGE_REPO}:latest
                    docker images ${IMAGE_REPO}
                """
            }
        }

        // ---------------------------------------------------------------- 8
        stage('Push Image') {
            when { allOf { not { expression { isRollbackRun() } }; expression { isDeployable() } } }
            steps {
                // Per-build Docker config dir: registry logins never persist in JENKINS_HOME
                withEnv(["DOCKER_CONFIG=${env.WORKSPACE}/.docker"]) {
                    script {
                        def pushAll = {
                            retry(2) {
                                sh "docker push ${IMAGE_REPO}:${env.IMAGE_TAG}"
                            }
                            // A simulated bad release pushes ONLY its unique tag: the moving tags
                            // (sha-<commit>, latest) must never point to a known-bad image.
                            if (!params.SIMULATE_BAD_RELEASE) {
                                sh "docker push ${IMAGE_REPO}:sha-${env.GIT_SHORT}"
                                sh "docker push ${IMAGE_REPO}:latest"
                            }
                        }
                        if (env.REGISTRY.startsWith('localhost')) {
                            pushAll()
                        } else {
                            def registryHost = env.REGISTRY.tokenize('/')[0]
                            withCredentials([usernamePassword(credentialsId: 'registry-credentials',
                                                              usernameVariable: 'REG_USER',
                                                              passwordVariable: 'REG_PASS')]) {
                                sh 'echo "$REG_PASS" | docker login -u "$REG_USER" --password-stdin ' + registryHost
                            }
                            try {
                                pushAll()
                            } finally {
                                sh "docker logout ${registryHost} || true"
                            }
                        }
                    }
                }
            }
        }

        // ---------------------------------------------------------------- 9
        stage('Deploy') {
            when { expression { isDeployable() } }
            options { timeout(time: 5, unit: 'MINUTES') }
            steps {
                script {
                    def image = "${env.IMAGE_REPO}:${env.IMAGE_TAG}"
                    if (env.DEPLOY_TARGET == 'kubernetes') {
                        withCredentials([file(credentialsId: 'kubeconfig', variable: 'KUBECONFIG')]) {
                            sh "bash scripts/deploy_k8s.sh ${image}"
                        }
                    } else {
                        sh "bash scripts/deploy_docker.sh ${image}"
                    }
                }
            }
            post {
                failure { script { rollback() } }                         // stage 11 -> 12
            }
        }

        // ---------------------------------------------------------------- 10
        stage('Health Check') {
            when { expression { isDeployable() } }
            steps {
                withEnv(["EXPECTED_VERSION=${env.IMAGE_TAG}"]) {
                    script {
                        if (env.DEPLOY_TARGET == 'kubernetes') {
                            withCredentials([file(credentialsId: 'kubeconfig', variable: 'KUBECONFIG')]) {
                                sh '''
                                    kubectl port-forward -n cicd-demo svc/cicd-demo-app \\
                                      ${K8S_FORWARD_PORT}:80 > port-forward.log 2>&1 &
                                    PF_PID=$!
                                    sleep 3
                                    bash scripts/health_check.sh http://localhost:${K8S_FORWARD_PORT}
                                    rc=$?
                                    kill $PF_PID || true
                                    exit $rc
                                '''
                            }
                        } else {
                            sh "bash scripts/health_check.sh ${env.DOCKER_APP_URL}"
                        }
                    }
                }
            }
            post {
                failure { script { rollback() } }                         // stage 11 -> 12
            }
        }
    }

    // -------------------------------------------------------------- 11
    post {
        success {
            script {
                if (isDeployable()) {
                    echo "[SUCCESS] Deployed ${env.IMAGE_REPO}:${env.IMAGE_TAG} to ${env.DEPLOY_TARGET}, verified."
                } else {
                    echo "[SUCCESS] ${currentBranch()}: build, tests and quality gates passed (no deployment)."
                }
            }
        }
        failure {
            script {
                if (env.ROLLED_BACK == 'true') {
                    echo "[FAILED] Release ${env.IMAGE_TAG} failed verification and was ROLLED BACK."
                    echo "[FAILED] The previous version is serving traffic."
                } else if (env.ROLLED_BACK) {
                    echo "[FAILED] Release ${env.IMAGE_TAG} failed; rollback status '${env.ROLLED_BACK}'."
                    echo "[FAILED] Manual action required!"
                } else {
                    echo "[FAILED] Pipeline failed before deployment - the running app was NOT changed."
                }
                // Notification hook: replace with mail / Slack / Teams in a real team.
            }
        }
        always {
            archiveArtifacts artifacts: '.deploy/**, .deploy-k8s-failure.txt, port-forward.log',
                             allowEmptyArchive: true
            cleanWs(deleteDirs: true, notFailBuild: true)
        }
    }
}
```

| Parameter | Default | Effect |
| --- | --- | --- |
| `DEPLOY_TARGET` | `docker` | `docker` (port 8000) or `kubernetes` (NodePort 30090) |
| `REGISTRY` | `localhost:5000` | Or `docker.io/<user>` (needs credential `registry-credentials`) |
| `SIMULATE_BAD_RELEASE` | `false` | Builds an image whose health check fails |
| `ROLLBACK_TO_TAG` | empty | Skip the build and redeploy an existing tag |


## 5.3 Deployment, verification and rollback scripts

**04-cicd-poc/scripts/deploy_docker.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/scripts/deploy_docker.sh**

```
#!/usr/bin/env bash
# =============================================================================
# deploy_docker.sh <image> - deploy to the local Docker "server".
#   1. pull the image FROM THE REGISTRY (proves the published artifact is used)
#   2. save the currently running image to .deploy/previous_image (for rollback)
#   3. replace the container
# Env: CONTAINER_NAME (cicd-demo-app), HOST_PORT (8000)
# =============================================================================
set -euo pipefail

IMAGE="${1:?Usage: $0 <registry/image:tag>}"
NAME="${CONTAINER_NAME:-cicd-demo-app}"
PORT="${HOST_PORT:-8000}"
STATE_DIR=".deploy"
mkdir -p "$STATE_DIR"

echo "==> Pulling ${IMAGE} from the registry"
docker pull "$IMAGE"

PREVIOUS="$(docker inspect --format '{{.Config.Image}}' "$NAME" 2>/dev/null | head -1 || true)"
echo "${PREVIOUS}" > "${STATE_DIR}/previous_image"
echo "==> Previous image: ${PREVIOUS:-<none - first deployment>}"

echo "==> Starting ${NAME} from ${IMAGE} on port ${PORT}"
docker rm -f "$NAME" >/dev/null 2>&1 || true
docker run -d \
  --name "$NAME" \
  -p "${PORT}:8000" \
  -e APP_ENV=docker \
  --restart unless-stopped \
  --label "deployed-by=jenkins" \
  "$IMAGE" >/dev/null

echo "${IMAGE}" > "${STATE_DIR}/current_image"
echo "==> Container started"
```

**04-cicd-poc/scripts/rollback_docker.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/scripts/rollback_docker.sh**

```
#!/usr/bin/env bash
# =============================================================================
# rollback_docker.sh [image] - restore the previous version.
#   Without an argument it uses .deploy/previous_image written by deploy_docker.sh.
# Exit codes: 0 rolled back, 2 nothing to roll back to, 1 rollback failed.
# =============================================================================
set -euo pipefail

NAME="${CONTAINER_NAME:-cicd-demo-app}"
PORT="${HOST_PORT:-8000}"
TARGET="${1:-$(cat .deploy/previous_image 2>/dev/null || true)}"

if [[ -z "$TARGET" ]]; then
  echo "!! No previous image recorded - first deployment, nothing to roll back to."
  echo "   Removing the failed container so no broken version keeps running."
  docker rm -f "$NAME" >/dev/null 2>&1 || true
  exit 2
fi

echo "==> ROLLBACK: restoring ${TARGET}"
docker logs --tail 20 "$NAME" > .deploy/failed_container.log 2>&1 || true
docker rm -f "$NAME" >/dev/null 2>&1 || true
docker run -d --name "$NAME" -p "${PORT}:8000" -e APP_ENV=docker \
  --restart unless-stopped --label "deployed-by=jenkins-rollback" "$TARGET" >/dev/null
echo "==> Rollback container started"
```

**04-cicd-poc/scripts/health_check.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/scripts/health_check.sh**

```
#!/usr/bin/env bash
# =============================================================================
# health_check.sh <base-url> - post-deployment verification.
#   1. /health must return 200 within RETRIES x 3 s
#   2. smoke tests on real endpoints
#   3. the running version must be the one we just deployed (EXPECTED_VERSION)
# Exit 0 = healthy, 1 = unhealthy (pipeline then rolls back).
# =============================================================================
set -uo pipefail
BASE_URL="${1:?Usage: $0 <base-url>}"
RETRIES="${RETRIES:-15}"
EXPECTED_VERSION="${EXPECTED_VERSION:-}"

echo "==> Health check ${BASE_URL}/health (max ${RETRIES} attempts)"
ok=0
for i in $(seq 1 "$RETRIES"); do
  code="$(curl -s -o /dev/null -w '%{http_code}' -m 3 "${BASE_URL}/health" || true)"
  if [[ "$code" == "200" ]]; then ok=1; echo "    attempt ${i}: 200 OK"; break; fi
  echo "    attempt ${i}: HTTP ${code:-000}"
  sleep 3
done
[[ "$ok" == 1 ]] || { echo "==> FAILED: /health never returned 200"; exit 1; }

echo "==> Smoke tests"
fail=0
check() {
  local path="$1" expected="$2"
  local code
  code="$(curl -s -o /dev/null -w '%{http_code}' -m 5 "${BASE_URL}${path}")"
  if [[ "$code" == "$expected" ]]; then
    echo "    PASS ${path} -> ${code}"
  else
    echo "    FAIL ${path} -> ${code} (expected ${expected})"; fail=1
  fi
}
check /ready 200
check /api/items 200
check /api/items/1 200
check /api/items/999 404
check /metrics 200

if [[ -n "$EXPECTED_VERSION" ]]; then
  running="$(curl -s -m 5 "${BASE_URL}/" \
    | python3 -c 'import json,sys; print(json.load(sys.stdin).get("version",""))' 2>/dev/null || true)"
  if [[ "$running" == "$EXPECTED_VERSION" ]]; then
    echo "    PASS running version = ${running}"
  else
    echo "    FAIL running version '${running}' != expected '${EXPECTED_VERSION}'"; fail=1
  fi
fi

[[ "$fail" == 0 ]] && echo "==> HEALTHY" || echo "==> FAILED smoke tests"
exit "$fail"
```

**04-cicd-poc/scripts/deploy_k8s.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/scripts/deploy_k8s.sh**

```
#!/usr/bin/env bash
# =============================================================================
# deploy_k8s.sh <image> - rolling update on Kubernetes.
#   Applies namespace/config/service, sets the new image on the Deployment and
#   waits for the rollout. A failing readiness probe makes `rollout status`
#   fail -> the pipeline's failure handler runs rollback_k8s.sh.
# Env: KUBECONFIG (provided by Jenkins credentials), ROLLOUT_TIMEOUT (120s)
# =============================================================================
set -euo pipefail

IMAGE="${1:?Usage: $0 <registry/image:tag>}"
NS="cicd-demo"
TIMEOUT="${ROLLOUT_TIMEOUT:-120s}"

echo "==> Cluster: $(kubectl config current-context)"
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml -f k8s/service.yaml

echo "==> Applying Deployment with image ${IMAGE}"
sed "s|IMAGE_PLACEHOLDER|${IMAGE}|" k8s/deployment.yaml | kubectl apply -f -
kubectl annotate deployment/cicd-demo-app -n "$NS" --overwrite \
  kubernetes.io/change-cause="Jenkins build ${BUILD_NUMBER:-manual}: ${IMAGE}"

echo "==> Waiting for rollout (timeout ${TIMEOUT})"
kubectl rollout status deployment/cicd-demo-app -n "$NS" --timeout="$TIMEOUT"
kubectl get pods -n "$NS" -l app=cicd-demo-app -o wide
```

**04-cicd-poc/scripts/rollback_k8s.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/scripts/rollback_k8s.sh**

```
#!/usr/bin/env bash
# =============================================================================
# rollback_k8s.sh [revision] - undo the last rollout (or go to a given revision).
# Kubernetes keeps old ReplicaSets (revisionHistoryLimit), so rollback is instant.
# =============================================================================
set -euo pipefail
NS="cicd-demo"
REVISION="${1:-}"

echo "==> Rollout history before rollback:"
kubectl rollout history deployment/cicd-demo-app -n "$NS" || true

kubectl describe pods -n "$NS" -l app=cicd-demo-app > .deploy-k8s-failure.txt 2>&1 || true

if [[ -n "$REVISION" ]]; then
  kubectl rollout undo deployment/cicd-demo-app -n "$NS" --to-revision="$REVISION"
else
  kubectl rollout undo deployment/cicd-demo-app -n "$NS"
fi
kubectl rollout status deployment/cicd-demo-app -n "$NS" --timeout=120s
echo "==> Rolled back. Now running:"
kubectl get deployment cicd-demo-app -n "$NS" -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
```

`create-local-repo.sh` is the same script as in POC 3:

**04-cicd-poc/scripts/create-local-repo.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/scripts/create-local-repo.sh**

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


## 5.4 Kubernetes manifests

**04-cicd-poc/k8s/namespace.yaml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/k8s/namespace.yaml**

```
apiVersion: v1
kind: Namespace
metadata:
  name: cicd-demo
  labels:
    app.kubernetes.io/part-of: end-to-end-cicd-pipeline-poc
```

**04-cicd-poc/k8s/configmap.yaml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/k8s/configmap.yaml**

```
apiVersion: v1
kind: ConfigMap
metadata:
  name: cicd-demo-config
  namespace: cicd-demo
data:
  APP_ENV: kubernetes
```

**04-cicd-poc/k8s/deployment.yaml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/k8s/deployment.yaml**

```
# IMAGE_PLACEHOLDER is replaced by scripts/deploy_k8s.sh with the exact image the
# pipeline built and pushed, e.g. localhost:5000/cicd-demo-app:1.0.0-12-a1b2c3d
apiVersion: apps/v1
kind: Deployment
metadata:
  name: cicd-demo-app
  namespace: cicd-demo
  labels:
    app: cicd-demo-app
spec:
  replicas: 2
  revisionHistoryLimit: 10            # ReplicaSets kept for `kubectl rollout undo`
  progressDeadlineSeconds: 90         # rollout is marked FAILED if not progressing for 90 s
  selector:
    matchLabels:
      app: cicd-demo-app
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0               # old Pods keep serving until new ones are READY
      maxSurge: 1
  template:
    metadata:
      labels:
        app: cicd-demo-app
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
      containers:
        - name: app
          image: IMAGE_PLACEHOLDER
          imagePullPolicy: IfNotPresent
          ports:
            - name: http
              containerPort: 8000
          envFrom:
            - configMapRef:
                name: cicd-demo-config
          resources:
            requests: { cpu: 50m, memory: 64Mi }
            limits: { cpu: 250m, memory: 192Mi }
          readinessProbe:             # a bad release never becomes READY -> rollout stalls
            httpGet: { path: /ready, port: http }
            initialDelaySeconds: 3
            periodSeconds: 5
            failureThreshold: 3
          livenessProbe:
            httpGet: { path: /health, port: http }
            initialDelaySeconds: 10
            periodSeconds: 10
```

**04-cicd-poc/k8s/service.yaml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/k8s/service.yaml**

```
apiVersion: v1
kind: Service
metadata:
  name: cicd-demo-app
  namespace: cicd-demo
  labels:
    app: cicd-demo-app
spec:
  type: NodePort
  selector:
    app: cicd-demo-app
  ports:
    - name: http
      port: 80
      targetPort: http
      nodePort: 30090       # http://localhost:30090 on Docker Desktop Kubernetes
```


## 5.5 Registry, monitoring and repository files

**04-cicd-poc/infra/docker-compose.registry.yml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/infra/docker-compose.registry.yml**

```
# Free, local container registry (the open-source "Distribution" registry).
#   docker compose -f infra/docker-compose.registry.yml up -d
#   curl http://localhost:5000/v2/_catalog
# Docker trusts registries on localhost without TLS, so no extra config is needed.
name: cicd-registry

services:
  registry:
    image: registry:2
    container_name: local-registry
    ports:
      - "${REGISTRY_PORT:-5000}:5000"
    environment:
      REGISTRY_STORAGE_DELETE_ENABLED: "true"   # allow deleting old tags (housekeeping)
    volumes:
      - registry-data:/var/lib/registry
    restart: unless-stopped

volumes:
  registry-data:
```

**04-cicd-poc/monitoring/docker-compose.monitoring.yml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/monitoring/docker-compose.monitoring.yml**

```
# Final step of the journey: monitor what the pipeline deployed.
#   docker compose -f monitoring/docker-compose.monitoring.yml up -d
#   Prometheus: http://localhost:9091  (Status -> Targets)
# (Repo 2 contains the full Prometheus + Grafana stack with dashboards and alerts.)
name: cicd-monitoring

services:
  prometheus:
    image: prom/prometheus:v2.55.1
    ports: ["9091:9090"]
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml:ro
    extra_hosts:
      - "host.docker.internal:host-gateway"
    restart: unless-stopped
```

**04-cicd-poc/monitoring/prometheus.yml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/monitoring/prometheus.yml**

```
global:
  scrape_interval: 10s

scrape_configs:
  - job_name: cicd-demo-app
    static_configs:
      - targets: ["host.docker.internal:8000"]     # Docker deployment target
        labels: { target: docker }
      - targets: ["host.docker.internal:30090"]    # Kubernetes NodePort
        labels: { target: kubernetes }
```

**04-cicd-poc/.env.example  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/.env.example**

```
# Local settings for the helper compose files (copy to .env - git-ignored).
# Pipeline credentials (GitHub token, registry token, kubeconfig) belong in
# Jenkins Credentials or GitHub Secrets - NEVER in this file.

# infra/docker-compose.registry.yml
REGISTRY_PORT=5000

# Only needed if you choose Docker Hub as REGISTRY (pipeline parameter docker.io/<user>)
DOCKERHUB_USERNAME=your-dockerhub-username
```

**04-cicd-poc/.gitignore  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/.gitignore**

```
# Secrets / local settings
.env
*.env
!.env.example
*.pem
*.key
kubeconfig*
*.kubeconfig

# Pipeline / deployment state
.deploy/
.deploy-k8s-failure.txt
port-forward.log

# Python
__pycache__/
*.py[cod]
.pytest_cache/
.venv/
.coverage
coverage.xml
reports/
dist/
reports-pip-freeze.txt

# IDE / OS
.vscode/
.idea/
.DS_Store
Thumbs.db
```

**04-cicd-poc/.gitattributes  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/.gitattributes**

```
* text=auto
*.sh text eol=lf
Jenkinsfile text eol=lf
Dockerfile text eol=lf
*.yml text eol=lf
*.yaml text eol=lf
VERSION text eol=lf
```


# 6. Execution and validation


## 6.1 Start the registry and push the project to the local Git server

```
cd /c/Sunil/devops-labs/04-cicd-poc
docker compose -f infra/docker-compose.registry.yml up -d
curl -s localhost:5000/v2/_catalog ; echo                # {"repositories":[]}

git init -b main
git add -A && git commit -m "CI/CD POC: app, Jenkinsfile, scripts, manifests"
bash scripts/create-local-repo.sh cicd-poc
git remote add local ../git-server/cicd-poc.git
git push -u local main
```


## 6.2 Create the Jenkins job

| Field | Value |
| --- | --- |
| New Item | `cicd-poc` → **Pipeline** |
| Definition | Pipeline script from SCM |
| SCM / Repository URL | Git · `file:///git/cicd-poc.git` |
| Branch Specifier | `*/main` |
| Script Path | `Jenkinsfile` |

**Build Now** once. The first build uses the parameter defaults and registers the parameters and triggers; from then on use **Build with Parameters**, or simply push.

> **CHECK:** Build #1 is green and `curl -s localhost:8000/` returns `"version":"1.0.0-1-<sha>"`.


## 6.3 The twelve stages: what you see and how to verify

| # | Stage | Console evidence (recorded while validating) | Verify yourself |
| --- | --- | --- | --- |
| 1 | Checkout | `Branch main \| target docker \| registry localhost:5000` · `Image tag 1.0.0-1-869685a` | Build description shows `tag -> docker` |
| 2 | Install Dependencies | `python3 -m venv .venv`, `pip install -q -r requirements-dev.txt` | - |
| 3 | Build | `tar czf dist/cicd-demo-app-1.0.0-1-869685a.tar.gz` | Build page → Build Artifacts |
| 4 | Unit Tests | `8 passed` · `Required test coverage of 80% reached. Total coverage: 97.92%` | Test Result and Coverage pages |
| 5 | Code Quality | flake8 silent · bandit `No issues identified.` · `Dockerfile OK` · `4 resources ... Valid: 4` | Warnings (flake8) report |
| 6 | Docker Build | `docker build --build-arg APP_VERSION=1.0.0-1-869685a ...` | `docker images cicd-demo-app` |
| 7 | Docker Tag | Three tags listed by `docker images localhost:5000/cicd-demo-app` | - |
| 8 | Push Image | `1.0.0-1-869685a: digest: sha256:... size: 856` | `curl localhost:5000/v2/cicd-demo-app/tags/list` |
| 9 | Deploy | `==> Previous image: <none - first deployment>` · `Container started` | `docker ps --filter name=cicd-demo-app` |
| 10 | Health Check | `attempt 1: 200 OK` · five `PASS` lines · `PASS running version = ...` · `HEALTHY` | `curl localhost:8000/` |
| 11 | Failure handling | Only on failure (6.4) | - |
| 12 | Rollback | Only on failure or with `ROLLBACK_TO_TAG` (6.4) | - |


### Push-triggered release

```
sed -i 's/"Monitor", "quantity": 30/"Monitor", "quantity": 31/' app/app.py
git commit -am "feat: more monitors in stock"
git push                                   # remote: post-receive: Jenkins notified ...
```

**console of the new build (recorded while validating)**

```
Started by an SCM change
...
[SUCCESS] Deployed localhost:5000/cicd-demo-app:1.0.0-3-f51576e to docker, verified.
```

```
curl -s localhost:8000/ ; echo
curl -s localhost:8000/api/items/2 ; echo        # quantity 31
curl -s localhost:5000/v2/cicd-demo-app/tags/list ; echo
```

> **CHECK:** The build started by itself, all stages are green, the running `git_commit` equals `git rev-parse --short HEAD`, and the registry lists the new tags.


## 6.4 Failure handling and rollback


### Demo A: a bad release is rolled back automatically

**Build with Parameters** → tick **SIMULATE_BAD_RELEASE** → Build. The code is fine and every gate passes; the *release* is broken (`APP_BROKEN=true` baked into the image, like a bad configuration value).

**console output (recorded while validating)**

```
==> Previous image: localhost:5000/cicd-demo-app:1.0.0-3-f51576e
==> Health check http://host.docker.internal:8000/health (max 15 attempts)
    attempt 1: HTTP 500
    ...
    attempt 15: HTTP 500
==> FAILED: /health never returned 200
[WARNING] Deployment of localhost:5000/cicd-demo-app:1.0.0-4-f51576e failed
[WARNING] Starting automatic rollback (docker)
==> ROLLBACK: restoring localhost:5000/cicd-demo-app:1.0.0-3-f51576e
==> Health check http://host.docker.internal:8000/health (max 15 attempts)
    attempt 2: 200 OK
    PASS /ready -> 200
    ...
==> HEALTHY
Rollback result: true
[FAILED] Release 1.0.0-4-f51576e failed verification and was ROLLED BACK.
[FAILED] The previous version is serving traffic.
Finished: FAILURE
```

```
curl -s localhost:8000/ ; echo              # still the previous version
curl -s localhost:5000/v2/cicd-demo-app/tags/list ; echo   # bad tag exists, latest NOT moved
```

Open the failed build → **Build Artifacts** → `.deploy/failed_container.log`: the logs of the broken container, your starting point for the post-mortem.


### Demo B: manual rollback by tag

Pick an older tag from the tag list, then **Build with Parameters** → `ROLLBACK_TO_TAG = 1.0.0-1-<sha>`.

**console output (recorded while validating)**

```
Stage "Install Dependencies" skipped due to when conditional
Stage "Build" skipped due to when conditional
Stage "Unit Tests" skipped due to when conditional
...
==> Previous image: localhost:5000/cicd-demo-app:1.0.0-3-f51576e
==> HEALTHY
[SUCCESS] Deployed localhost:5000/cicd-demo-app:1.0.0-1-869685a to docker, verified.
```


### Demo C: first deployment fails (nothing to roll back to)

```
docker rm -f cicd-demo-app         # simulate an empty server
# Jenkins: Build with Parameters -> SIMULATE_BAD_RELEASE
```

**console output (recorded while validating)**

```
!! No previous image recorded - first deployment, nothing to roll back to.
   Removing the failed container so no broken version keeps running.
Rollback result: nothing-to-restore
[FAILED] Release 1.0.0-6-6767137 failed; rollback status 'nothing-to-restore'.
[FAILED] Manual action required!
```

Run a normal build (or push) to restore service.


### Demo D: a quality gate stops the pipeline before deployment

```
sed -i 's/host=os.getenv("HOST", "127.0.0.1")/host="0.0.0.0"/' app/app.py
git commit -am "chore: listen on all interfaces" && git push
```

The build fails in **Code Quality → Security (bandit)** with `B104: Possible binding to all interfaces`; stages 6–12 are skipped and the message is *Pipeline failed before deployment - the running app was NOT changed*. Revert with `git revert --no-edit HEAD && git push`.

> **CHECK:** Demo A ended with the previous version serving traffic and an archived log; Demo B skipped the build stages; Demo C asked for manual action; Demo D never reached deployment.


## 6.5 Optional: publish to Docker Hub

1. Docker Hub → Account settings → Personal access tokens → *Read & Write* token.
2. Jenkins → Credentials → Global → Add: *Username with password*, ID `registry-credentials`.
3. Build with Parameters → `REGISTRY = docker.io/<your-user>`.
4. Console: `Login Succeeded`, three pushes, `docker logout`. The login is stored in the workspace (`DOCKER_CONFIG`) and never in `JENKINS_HOME`.


## 6.6 Optional: deploy to Kubernetes

> **WATCH OUT:** Not executed while writing this guide (no cluster was available). The manifests pass kubeconform and the scripts use standard kubectl commands, but expect to troubleshoot (section 7.2).

1. Enable Kubernetes in Docker Desktop and wait until `kubectl get nodes` shows `docker-desktop Ready`.
2. Export a kubeconfig containing only that cluster: `kubectl config use-context docker-desktop` then `kubectl config view --minify --flatten > docker-desktop.kubeconfig` (git-ignored). Its server address is `https://kubernetes.docker.internal:6443`, which the POC 3 compose file maps to the Docker host.
3. Jenkins → Credentials → Global → Add: *Secret file*, ID `kubeconfig`, upload the file; then delete the local copy.
4. Check: `docker cp docker-desktop.kubeconfig jenkins:/tmp/kc && docker exec jenkins kubectl --kubeconfig /tmp/kc get nodes && docker exec jenkins rm /tmp/kc` (before deleting the file).
5. Build with Parameters → `DEPLOY_TARGET = kubernetes`. Watch with `kubectl get pods -n cicd-demo -w`; `kubectl rollout history deployment/cicd-demo-app -n cicd-demo` lists each Jenkins build.
6. With `SIMULATE_BAD_RELEASE`, the new Pod stays `0/1 READY`, old Pods keep serving (`maxUnavailable: 0`), `rollout status` fails and `rollback_k8s.sh` runs `kubectl rollout undo`.


## 6.7 Monitoring the deployment

```
docker compose -f monitoring/docker-compose.monitoring.yml up -d
# http://localhost:9091 -> Status -> Targets: host.docker.internal:8000 is UP
for i in $(seq 50); do curl -s localhost:8000/api/items > /dev/null; done
# Graph: sum by (endpoint, status) (rate(inventory_requests_total[1m]))
```

Run Demo A again while Prometheus is open: the `/health` 500 responses and the recovery after the rollback are visible in `inventory_requests_total{endpoint="/health"}`.


## 6.8 Final validation checklist and clean-up

| # | Check | Evidence |
| --- | --- | --- |
| 1 | Push triggers the pipeline | Build cause *Started by an SCM change* |
| 2 | Gates work | Coverage 97.92 %, bandit clean; Demo D stops at bandit |
| 3 | Traceable artifact | Tag `1.0.0-N-sha` in registry and at `GET /` |
| 4 | Deployment verified | `HEALTHY` and version check `PASS` |
| 5 | Automatic rollback | Demo A: previous version serving, build FAILURE, log archived |
| 6 | Manual rollback | Demo B: build stages skipped, older tag running |
| 7 | Monitoring | Prometheus target UP and request metrics visible |

**clean up**

```
docker rm -f cicd-demo-app
docker compose -f monitoring/docker-compose.monitoring.yml down
docker compose -f infra/docker-compose.registry.yml down -v       # deletes all pushed images
kubectl delete namespace cicd-demo --ignore-not-found              # only if you used 6.6
```


# 7. Troubleshooting


## 7.1 Find the failing stage first

Build page → Pipeline Overview → first red stage → its log. Then reproduce the same command inside Jenkins (`docker exec -it jenkins bash`).

| Stage | Symptom | Root cause | Solution |
| --- | --- | --- | --- |
| Checkout | `Couldn't find any revision to build` | Branch specifier / empty repo | `*/main`; push first |
| Checkout | `file:///git/... does not appear to be a git repository` | Wrong URL or mount | `docker exec jenkins ls /git` |
| Install | `Could not find a version that satisfies ...` / SSL errors | Network or proxy | Retry; proxy variables |
| Unit Tests | `Required test coverage of 80% not reached` | New code without tests | Add tests (`--cov-report=term-missing`) |
| Code Quality | `F401`, `B104`, `DL3008`, `... is not expected` | Finding by flake8 / bandit / hadolint / kubeconform | Fix the line; look up the rule ID |
| Any | `No such DSL method 'recordCoverage'` | Old Jenkins image | Rebuild POC 3's image (`docker compose build --pull && docker compose up -d`) |
| Docker Build | `permission denied ... docker.sock` | `DOCKER_GID` wrong | Fix `.env` in POC 3 |
| Push | `connection refused` to `localhost:5000` | Registry not running | Start it (6.1) |
| Push | `denied` / `unauthorized` | Docker Hub credential / namespace | `REGISTRY=docker.io/<you>`; token with Write |
| Deploy | `Bind for 0.0.0.0:8000 failed` | Port taken | Free it or change `HOST_PORT` |
| Deploy (k8s) | `Unable to connect to the server` | kubeconfig / cluster / host mapping | Section 6.6 step 4 |
| Health Check | `HTTP 000` on every attempt | App unreachable from Jenkins | `docker exec jenkins curl http://host.docker.internal:8000/health` |
| Health Check | `running version ... != expected` | Old container still running | `docker ps`; deploy logs |
| Rollback | `Rollback result: attempted` | Rollback script itself failed | Read the post-stage log; manual action |
| Any | `./scripts/...: Permission denied` | No executable bit (Windows commit) | Use `bash scripts/...` (already in the Jenkinsfile) |


## 7.2 Diagnostics cheat-sheet

```
docker ps -a --filter name=cicd-demo-app
docker logs --tail 50 cicd-demo-app
docker inspect cicd-demo-app --format '{{.Config.Image}} {{.State.Health.Status}}'
curl -s localhost:5000/v2/cicd-demo-app/tags/list
kubectl get all -n cicd-demo
kubectl describe pod -n cicd-demo -l app=cicd-demo-app
kubectl rollout history deployment/cicd-demo-app -n cicd-demo
```


# 8. Real-world use cases

| Scenario | How this pipeline maps to it |
| --- | --- |
| Microservice delivery | Each service has this pipeline; `main` releases continuously to a test or production cluster |
| Regulated environments | Traceable tags, archived artifacts, test/coverage reports and build history form the audit trail |
| Security in the pipeline (DevSecOps) | SAST (bandit), Dockerfile lint, later dependency and image scanning (pip-audit, Trivy), image signing |
| Safe releases | Readiness probes, post-deploy verification and automatic rollback keep the change failure rate and time to restore low (DORA) |
| GitOps | Instead of `kubectl` in the pipeline, the pipeline commits the new tag to a config repository and Argo CD / Flux deploy it; rollback becomes `git revert` |
| Multiple registries and clouds | Same stages with ECR/ACR/GHCR and EKS/AKS/GKE; only credentials and the registry parameter change |


# 9. Learning outcomes

- Explain and demonstrate a complete CI/CD pipeline, stage by stage.
- Design quality gates and explain why each belongs before the image build.
- Create immutable, traceable artifacts and use a registry as the hand-off between CI and CD.
- Deploy automatically and verify releases from outside the application.
- Handle failures: automatic rollback, manual rollback by tag, and the *nothing to roll back to* case.
- Connect the four POCs: Docker images (1), environments, smoke tests and Kubernetes (2), Jenkins + Git triggers (3), and the automated release workflow (4).


## 9.1 Interview questions this POC prepares you for

- **Walk me through your pipeline.** The twelve stages in section 1.2, with gates before the image build and verification + rollback after deployment.
- **Why immutable tags and why not deploy `latest`?** Traceability and reliable rollback.
- **Which quality gates, and why in parallel?** Tests + coverage, lint, SAST, Dockerfile lint, manifest validation; parallel = time of the slowest check.
- **How do you detect a failed deployment?** Deploy error, rollout timeout, failing health check or smoke test, or a version mismatch.
- **How does rollback work, and what if there is nothing to roll back to?** Previous image / rollout undo / manual tag; remove the broken release and alert.
- **What makes rollbacks hard in practice?** Database migrations and data written by the new version: use backward-compatible (expand/contract) migrations and feature flags.
- **How are credentials handled?** Jenkins Credentials by ID, scoped `withCredentials`, `--password-stdin`, per-build `DOCKER_CONFIG`, logout in `finally`.
- **Why are hadolint and kubeconform fed through stdin?** The Docker CLI in Jenkins talks to the host daemon, where the Jenkins workspace path does not exist, so bind mounts would be empty.
- **How would you scale this to many services?** Shared library, Organization Folders, ephemeral agents, central registry, GitOps.

> **CHECK:** **Done when:** every row of the checklist in 6.8 is satisfied. You have completed the series: Docker → DevOps practices → Jenkins and Git integration → end-to-end CI/CD.


# Appendix: optional GitHub Actions workflow

Not used in the local setup. It shows the same test → build → push flow on GitHub Actions with credentials from **GitHub Secrets** (`DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`), and runs only when started manually.

**04-cicd-poc/.github/workflows/publish-dockerhub.yml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/04-cicd-poc/.github/workflows/publish-dockerhub.yml**

```
# OPTIONAL - demonstrates GitHub Secrets for CI/CD credentials.
# Jenkins is this repo's main CI/CD engine; this workflow shows the same
# test -> build -> push flow on GitHub Actions, with credentials from GitHub Secrets.
#
# Runs ONLY when started manually (Actions tab -> "Run workflow"), so it never
# consumes Actions minutes on its own. ~2 min per run (free plan: 2,000 min/month
# for private repos; default $0 spending limit -> no charges).
#
# Setup: Settings -> Secrets and variables -> Actions -> New repository secret
#   DOCKERHUB_USERNAME   your Docker Hub username
#   DOCKERHUB_TOKEN      a Docker Hub access token (Read & Write), NOT your password
name: Optional - test & publish to Docker Hub

on:
  workflow_dispatch: {}

permissions:
  contents: read

jobs:
  test-build-push:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
          cache-dependency-path: app/requirements-dev.txt

      - name: Unit tests + quality gates
        working-directory: app
        run: |
          pip install -r requirements-dev.txt
          python -m pytest --cov --cov-fail-under=80
          flake8 .
          bandit -r . -x ./tests -ll

      - name: Check that the secrets exist
        env:
          DOCKERHUB_USERNAME: ${{ secrets.DOCKERHUB_USERNAME }}
          DOCKERHUB_TOKEN: ${{ secrets.DOCKERHUB_TOKEN }}
        run: |
          if [ -z "$DOCKERHUB_USERNAME" ] || [ -z "$DOCKERHUB_TOKEN" ]; then
            echo "::error::Add the DOCKERHUB_USERNAME and DOCKERHUB_TOKEN repository secrets"
            exit 1
          fi

      - name: Log in to Docker Hub
        uses: docker/login-action@v3
        with:
          username: ${{ secrets.DOCKERHUB_USERNAME }}
          password: ${{ secrets.DOCKERHUB_TOKEN }}

      - name: Build and push
        uses: docker/build-push-action@v6
        with:
          context: app
          push: true
          build-args: |
            APP_VERSION=gha-${{ github.run_number }}
            GIT_COMMIT=${{ github.sha }}
            BUILD_NUMBER=gha-${{ github.run_number }}
          tags: |
            ${{ secrets.DOCKERHUB_USERNAME }}/cicd-demo-app:gha-${{ github.run_number }}
            ${{ secrets.DOCKERHUB_USERNAME }}/cicd-demo-app:sha-${{ github.sha }}
```
