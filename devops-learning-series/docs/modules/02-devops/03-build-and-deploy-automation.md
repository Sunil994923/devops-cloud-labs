# Module 03 – Build & Deployment Automation

**Level:** Intermediate · **Time:** ~45 min · **Files:** [`scripts/build.sh`](../../../02-devops-poc/scripts/build.sh), [`scripts/deploy.sh`](../../../02-devops-poc/scripts/deploy.sh), [`scripts/smoke_test.sh`](../../../02-devops-poc/scripts/smoke_test.sh), [`scripts/ci.sh`](../../../02-devops-poc/scripts/ci.sh), [`scripts/install-git-hooks.sh`](../../../02-devops-poc/scripts/install-git-hooks.sh), [`.github/workflows/ci.yml`](../../../02-devops-poc/.github/workflows/ci.yml)

## Learning objectives
- Automate build → test → package → deploy → verify with scripts.
- Apply **"build once, deploy many"** with immutable, traceable image tags.
- Run **local CI** (`scripts/ci.sh`) and block bad pushes with a pre-push hook; treat GitHub Actions as optional Part B.

---

## 1. What is build & deployment automation?
Replacing manual, error-prone steps ("ssh to the server, git pull, pip install, restart…") with **scripts and pipelines** that do the same thing identically every time.

## 2. Why?
- **Repeatable** – the 100th deployment is identical to the first.
- **Fast** – minutes instead of hours.
- **Auditable** – every build is tied to a git commit.
- **Safe** – tests and smoke tests block broken releases.

## 3. How it works here
```mermaid
flowchart LR
    G["git commit<br/>a1b2c3d"] --> B["build.sh<br/>lint + tests in Docker build"]
    B --> I[("image<br/>devops-poc-app:1.0.0-a1b2c3d")]
    I --> D1["deploy.sh dev"] --> S1{"smoke test"}
    S1 -- pass --> D2["deploy.sh qa"] --> S2{"smoke test"}
    S2 -- pass --> D3["deploy.sh prod"] --> S3{"smoke test"}
    S1 -- fail --> X["stop & fix"]
```
- **Build once:** `build.sh` creates exactly **one** image per commit, tagged `<VERSION>-<git-sha>`. The tag tells you which code is inside.
- **Deploy many:** `deploy.sh <env> <tag>` runs **that same image** with a different `environments/<env>.env`. Nothing is rebuilt, so what QA tested is byte-for-byte what reaches prod.
- **Verify:** `smoke_test.sh` checks `/health`, `/ready`, `/api/tasks`, `/metrics` and exits non-zero on failure – pipelines stop on a non-zero exit code.

### CI vs CD
| Term | Meaning | Here |
|---|---|---|
| **Continuous Integration** | Every push is built and tested automatically | **Part A:** `scripts/ci.sh` + `install-git-hooks.sh` (pre-push). **Part B:** GitHub Actions `ci.yml` |
| **Continuous Delivery** | Every green build *can* be released with one click/command | `deploy.sh` |
| **Continuous Deployment** | Every green build *is* released automatically | Jenkins pipeline in Repo 4 |

### Local CI gate (Part A)
```bash
bash scripts/ci.sh                      # lint + tests + throwaway smoke container
bash scripts/install-git-hooks.sh       # installs .git/hooks/pre-push → scripts/ci.sh
# A failing ci.sh blocks git push (use git push --no-verify only in emergencies).
```

## 4. Real-world usage
Exactly this pattern (immutable artifact + environment-specific config + automated verification) is used with Jenkins, GitLab CI, GitHub Actions, Azure DevOps or ArgoCD. Repos 3 and 4 run these steps from Jenkins.

---

## 5. Hands-on (Git Bash on Windows, or any Linux/macOS shell)

### Step 1 – Build
```bash
chmod +x scripts/*.sh monitoring/*.sh      # once, if needed
./scripts/build.sh
```
**Expected (end of output):**
```
 => [test 6/6] RUN flake8 --max-line-length 120 . && python -m pytest -q
17 passed in 0.6s
==> Built devops-poc-app:1.0.0-a1b2c3d
    Deploy it with:  ./scripts/deploy.sh dev 1.0.0-a1b2c3d
```
```bash
docker images devops-poc-app
docker inspect devops-poc-app:latest --format '{{json .Config.Labels}}'   # version + git revision labels
```

### Step 2 – Deploy to dev, then promote
```bash
./scripts/deploy.sh dev
./scripts/deploy.sh qa
./scripts/status.sh
```
**Expected:**
```
==> Smoke testing http://localhost:8001
  PASS  /health -> 200
  PASS  /ready -> 200
  PASS  /api/tasks -> 200
  PASS  /metrics -> 200
{"environment":"dev","hostname":"...","message":"Welcome to the NEW Task Tracker!","version":"1.0.0"}
==> Smoke test PASSED
```

### Step 3 – A release blocked by tests
Break a test (`app/tests/test_app.py`, change `"Task Tracker API"` to `"Wrong"`) and run `./scripts/build.sh` → the build **fails** and no image is produced. Revert the change.

### Step 4 – Continuous Integration on GitHub
Push any branch → **Actions** tab → workflow **CI** → jobs `test` and `docker-build`. Open a job to read the logs for each step.

**Workflow explained:**
| Key | Meaning |
|---|---|
| `on: push / pull_request` | Triggers |
| `concurrency` | Cancels outdated runs of the same branch (saves free minutes) |
| `permissions: contents: read` | Least-privilege token for the workflow |
| `needs: test` | `docker-build` runs only if `test` succeeded |
| `actions/setup-python` + `cache: pip` | Faster installs on later runs |

### Step 5 – Using GitHub Secrets (pattern for later repos)
Secrets are stored encrypted in **Settings → Secrets and variables → Actions** and injected at run time:
```yaml
- name: Log in to Docker Hub
  run: echo "${{ secrets.DOCKERHUB_TOKEN }}" | docker login -u "${{ secrets.DOCKERHUB_USERNAME }}" --password-stdin
```
GitHub masks secret values in logs as `***`. Never `echo` a secret on its own and never write it to files that are uploaded as artifacts.

---

## 6. Verification
- [ ] You can explain why the image tag contains the git SHA.
- [ ] dev and qa run the **same** image ID: `docker ps --format '{{.Names}} {{.Image}}'`.
- [ ] A broken test prevented an image from being built.
- [ ] The CI workflow is green on GitHub.

## 7. Common errors
| Error | Fix |
|---|---|
| `network devops-net declared as external, but could not be found` | Run `./scripts/deploy.sh` (it creates it) or `docker network create devops-net` |
| `Image devops-poc-app:<tag> not found` | Run `./scripts/build.sh` first |
| `bash: ./scripts/build.sh: Permission denied` | `chmod +x scripts/*.sh` or `bash scripts/build.sh` |
| Smoke test FAIL on `/health` | `docker compose -p devops-dev logs app` – usually a config error (Module 04) |
| CI fails only on GitHub | Differences in Python version or missing file in Git – read the job log, reproduce with the same Python version |

➡️ Next: [Module 04 – Environments & Configuration Management](04-environments-and-configuration.md)
