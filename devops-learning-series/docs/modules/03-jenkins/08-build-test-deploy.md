# Module 08 – Automated Application Build, Testing & Basic Deployment

**Level:** Intermediate · **Time:** ~30 min · **Files:** [`Jenkinsfile`](../../../03-jenkins-poc/Jenkinsfile), [`scripts/deploy_local.sh`](../../../03-jenkins-poc/scripts/deploy_local.sh), [`scripts/health_check.sh`](../../../03-jenkins-poc/scripts/health_check.sh)

## 1. What happens in each automated phase
| Phase | Command | Fails the build when |
|---|---|---|
| **Build (dependencies)** | `pip install -r requirements-dev.txt` in a venv | a dependency can't be installed |
| **Static check** | `flake8` | style errors / unused imports / syntax errors |
| **Unit tests** | `pytest --junitxml` | any test fails |
| **Package** | `docker build -t jenkins-demo-app:<build>-<sha>` | Dockerfile error |
| **Deploy** | `deploy_local.sh` → replace container on port 5001 | container can't start |
| **Verify** | `health_check.sh` polls `/health` | not healthy within ~40 s |

## 2. How the deployment works
```mermaid
flowchart LR
    subgraph JC["jenkins container"]
        P["Pipeline step<br/>docker run ..."]
    end
    subgraph HOST["Docker host"]
        D["dockerd"]
        OLD["jenkins-demo-app<br/>build 11"]
        NEW["jenkins-demo-app<br/>build 12 :5001"]
    end
    P -- "/var/run/docker.sock" --> D
    D -- "rm -f" --> OLD
    D -- "run" --> NEW
    P -- "curl host.docker.internal:5001/health" --> NEW
```
This is intentionally **basic** (stop old → start new; a few seconds of downtime, no automatic rollback). Repo 4 adds a registry, Kubernetes, rolling updates, failure handling and rollback.

## 3. Hands-on

### Step 1 – Run the pipeline and read the results
Build the job (or push a commit). Then on the build page:
- **Pipeline Overview / Stage View** – each stage and its duration.
- **Test Result** – 8 tests, all passing; click through to individual tests.
- **Console Output** – look for:
```
Branch: main | PR: no | Image tag: 3-d0e1a94
============================== 8 passed in 0.12s ===============================
==> Deploying jenkins-demo-app:3-d0e1a94 as container 'jenkins-demo-app' on port 5001 (previous: jenkins-demo-app:2-71e6dcf)
==> Healthy: http://host.docker.internal:5001/health (attempt 2)
✅ main build #3 succeeded (image jenkins-demo-app:3-d0e1a94)
```

### Step 2 – Verify from your machine
```bash
curl http://localhost:5001/
# {"git_commit":"d0e1a94","jenkins_build":"3","message":"Deployed by Jenkins!","service":"jenkins-demo-app","version":"3-d0e1a94"}
curl "http://localhost:5001/api/add?a=2&b=3"
docker images jenkins-demo-app      # one image per build - traceable
docker inspect jenkins-demo-app --format '{{index .Config.Labels "jenkins.build"}}'
```

### Step 3 – Break it on purpose (each one stops the pipeline at a different stage)
| Change | Expected red stage |
|---|---|
| Add `import os` (unused) at the top of `app/app.py` | **Lint** – `F401 'os' imported but unused` |
| Change `return a + b` to `return a - b` | **Unit Tests** – `test_add` fails; build **FAILURE**, Test Result shows the assertion |
| Typo `FROM python:3.12-slimm` in `app/Dockerfile` | **Build Image** |
| Change the `CMD` port to `6000` in `app/Dockerfile` | **Verify** – health check never passes |

In every case **nothing broken is deployed** except the last one (deploy happened, verify caught it) – which is exactly why Repo 4 adds automatic rollback.

### Step 4 – Clean up the deployed app
```bash
docker rm -f jenkins-demo-app
docker image prune -f --filter label=jenkins.build    # removes untagged old build images
```

➡️ Next: [Module 09 – Build History, Logs & Troubleshooting](09-build-history-logs-troubleshooting.md)
