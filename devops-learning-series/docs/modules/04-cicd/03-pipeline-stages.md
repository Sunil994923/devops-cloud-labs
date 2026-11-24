# Module 03 – The 12 Pipeline Stages, Explained

**File:** [`Jenkinsfile`](../../../04-cicd-poc/Jenkinsfile) · Every stage: **what → why → how → expected output → typical errors**

```mermaid
flowchart LR
    1[1 Checkout] --> 2[2 Install deps] --> 3[3 Build] --> 4[4 Unit tests] --> 5[5 Quality] --> 6[6 Docker build] --> 7[7 Tag] --> 8[8 Push] --> 9[9 Deploy] --> 10[10 Health check]
    9 -. failure .-> 11[11 Failure handling] --> 12[12 Rollback]
    10 -. failure .-> 11
```

### 1 · Source code checkout
- **What/why:** fetch the exact commit that triggered the build, so everything after it is traceable to one SHA.
- **How:** `checkout scm` (Part A: `file:///git/cicd-poc.git`, no credential; Part B: GitHub URL + `github-pat`), then compute `IMAGE_TAG = <VERSION>-<BUILD_NUMBER>-<short sha>` and set the build description.
- **Output:** `Branch main | target docker | registry localhost:5000 | tag 1.0.0-2-3fce1da`
- **Errors:** auth failures on Part B → token access (Repo 3, Module 04); Part A → ALLOW_LOCAL_CHECKOUT / wrong `file:///git/...` URL.

### 2 · Automated dependency installation
- **What/why:** an isolated, reproducible environment per build – no "works on the Jenkins box" drift.
- **How:** `python3 -m venv .venv && pip install -r requirements-dev.txt`. Versions are pinned in `requirements*.txt`; `pip freeze` output is saved for auditing.
- **Errors:** network/proxy issues, a package without a wheel for the Python version.

### 3 · Application build
- **What/why:** prove the code compiles and produce a versioned artifact.
- **How:** `python -m compileall` (syntax check) + `tar czf dist/cicd-demo-app-<tag>.tar.gz` → `archiveArtifacts` (with fingerprint). For Java this would be `mvn package`; for Node `npm run build`.
- **Output:** the artifact appears on the build page under *Build Artifacts*.

### 4 · Unit testing
- **What/why:** catch regressions automatically; coverage shows how much code the tests exercise.
- **How:** `pytest --junitxml --cov --cov-fail-under=80` → `junit` (test report and trend) + `recordCoverage` (coverage plugin).
- **Output:** `8 passed` · `Required test coverage of 80% reached. Total coverage: 97.92%`
- **Gate:** any failing test **or** coverage below 80 % fails the build.

### 5 · Code quality & validation checks (parallel)
| Check | Tool | Catches | Fails when |
|---|---|---|---|
| Lint | flake8 (+ warnings-ng report) | style issues, unused imports, undefined names | any finding |
| Security | bandit `-ll` | insecure Python patterns (e.g. `B104` bind to 0.0.0.0, `eval`, weak hashes) | medium/high severity |
| Dockerfile | hadolint | Dockerfile anti-patterns (`latest` base, missing `--no-cache-dir`, root user) | any rule violation |
| Kubernetes YAML | kubeconform `-strict` | invalid/misspelled manifest fields | schema violation |

> 🔎 **Real example from building this repo:** bandit failed the first pipeline run with `B104: Possible binding to all interfaces` for `app.run(host="0.0.0.0")`. The fix (default to `127.0.0.1`, configurable via `HOST`) is now in `app/app.py` – the gate did its job.

Parallel stages finish in the time of the slowest check instead of the sum.

### 6 · Docker image creation
- **How:** `docker build --build-arg APP_VERSION=<tag> --build-arg GIT_COMMIT=<sha> --build-arg BUILD_NUMBER=<n> --build-arg APP_BROKEN=<param> -t cicd-demo-app:<tag> app`
- **Why build args:** the running app can report *exactly* which build it is (`GET /` → `version`, `git_commit`, `build`), which the health check verifies.

### 7 · Docker image tagging
| Tag | Example | Mutable? | Purpose |
|---|---|---|---|
| `<version>-<build>-<sha>` | `1.0.0-2-3fce1da` | **No** | What gets deployed; used for rollback |
| `sha-<sha>` | `sha-3fce1da` | rarely | Find the image for a commit |
| `latest` | `latest` | yes | Convenience only – never deployed by the pipeline |

### 8 · Publishing to a registry
- **Local (default):** `localhost:5000` → no login.
- **Docker Hub:** `REGISTRY=docker.io/<user>` → `withCredentials(registry-credentials)` → `docker login --password-stdin` → push → `docker logout`.
- **Hardening:** `DOCKER_CONFIG` points to the workspace so the login never persists in `JENKINS_HOME`; `retry(2)` absorbs transient network errors; a simulated bad release never moves `latest` or `sha-*`.
- **Verify:** `curl http://localhost:5000/v2/cicd-demo-app/tags/list`

### 9 · Automated deployment
- `docker`: [`deploy_docker.sh`](../../../04-cicd-poc/scripts/deploy_docker.sh) pulls the image **from the registry**, stores the currently running image in `.deploy/previous_image`, replaces the container on port 8000.
- `kubernetes`: [`deploy_k8s.sh`](../../../04-cicd-poc/scripts/deploy_k8s.sh) applies the manifests with the new image, annotates the change cause, waits for `kubectl rollout status`.
- Only runs for `main` (not PRs/feature branches); `timeout(5 min)`.

### 10 · Post-deployment health checks
[`health_check.sh`](../../../04-cicd-poc/scripts/health_check.sh): `/health` must return 200 (15 × 3 s), then smoke tests (`/ready`, `/api/items`, `/api/items/1`, 404 for an unknown item, `/metrics`), then **version check**: the running `version` must equal the tag just deployed (catches "old container still running").

### 11 · Deployment failure handling
- `post { failure { rollback() } }` on **Deploy** and **Health Check**.
- Global `post`: different messages for *failed before deployment (prod untouched)* / *failed and rolled back* / *rollback failed – manual action*. The failed container's logs (`.deploy/failed_container.log`) and k8s pod descriptions are **archived as build artifacts** for diagnosis.
- `timeout`, `disableConcurrentBuilds` and `retry` prevent hung or overlapping deployments.

### 12 · Rollback
- **Automatic:** docker → re-run the recorded previous image and health-check it; kubernetes → `kubectl rollout undo` (ReplicaSet history).
- **Manual:** parameter `ROLLBACK_TO_TAG=1.0.0-2-3fce1da` → stages 2–8 are skipped, the existing image is deployed from the registry and verified.
- Details and demos: [Module 06](06-health-checks-failure-rollback.md).

➡️ Next: [Module 04 – Registry & Tagging](04-registry-and-tagging.md)
