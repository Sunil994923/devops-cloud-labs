# POC 2 · DevOps practices hands-on runbook

> Git with a local remote and a CI gate, build once / deploy many to dev, QA and prod, secrets, Terraform, Prometheus + Grafana and troubleshooting drills, executed step by step.

**Series:** DEVOPS LEARNING SERIES · POC 2 OF 4 · HANDS-ON RUNBOOK

- **Machine:** Your Windows laptop: Docker Desktop + Git Bash. No cloud account
- **Working folder:** `C:\Sunil\devops-labs\02-devops-poc` and `C:\Sunil\devops-labs\git-server`
- **Companion guide:** [POC-2-Guide-DevOps.md](../guides/POC-2-Guide-DevOps.md) (theory, every file explained)
- **Evidence:** Terminal windows and screenshots are real, captured on 2026-11-24. Hashes, IDs and times differ on your machine. Step 11 (Kubernetes) was not run on a live cluster


## Related documents

- **Theory guide (same POC):** [../guides/POC-2-Guide-DevOps.md](../guides/POC-2-Guide-DevOps.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/guides/POC-2-Guide-DevOps.md)
- **Previous: POC 1:** [../runbooks/POC-1-Runbook-Docker.md](../runbooks/POC-1-Runbook-Docker.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/runbooks/POC-1-Runbook-Docker.md)
- **Next: POC 3:** [../runbooks/POC-3-Runbook-Jenkins.md](../runbooks/POC-3-Runbook-Jenkins.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/runbooks/POC-3-Runbook-Jenkins.md)
- **Series index:** [../00-Start-Here.md](../00-Start-Here.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/00-Start-Here.md)
- **Code folder:** [../../02-devops-poc/](../../02-devops-poc/) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/02-devops-poc)

## Contents

- [Project scope](#project-scope)
- [Step 1 · Prepare the project](#step-1-prepare-the-project)
- [Step 2 · Git: local remote and a CI gate](#step-2-git-local-remote-and-a-ci-gate)
- [Step 3 · Build once, deploy many](#step-3-build-once-deploy-many)
- [Step 4 · Production configuration and secrets](#step-4-production-configuration-and-secrets)
- [Step 5 · Infrastructure as Code with Terraform](#step-5-infrastructure-as-code-with-terraform)
- [Step 6 · Monitoring with Prometheus and Grafana](#step-6-monitoring-with-prometheus-and-grafana)
- [Step 7 · Trace one request through the logs](#step-7-trace-one-request-through-the-logs)
- [Step 8 · Troubleshooting drills](#step-8-troubleshooting-drills)
- [Step 9 · Clean up](#step-9-clean-up)
- [Step 10 · Kubernetes manifests (render)](#step-10-kubernetes-manifests-render)
- [Step 11 · Kubernetes deployment (optional)](#step-11-kubernetes-deployment-optional)


# Project scope

1. Git + a local bare repository as the remote (your local "GitHub")
2. Local CI: `scripts/ci.sh` + a `pre-push` hook (blocks red builds)
3. Docker + Docker Compose (dev, QA and prod side by side)
4. Python Task Tracker API (config validation, JSON logs, Prometheus metrics)
5. Terraform (runs from the `hashicorp/terraform` image, no install)
6. Prometheus + alert rules + Grafana dashboard
7. Kubernetes manifests with Kustomize (Docker Desktop Kubernetes, optional)

| Port | Used by |
| --- | --- |
| 8001 / 8002 / 8003 | App in dev / qa / prod |
| 8099 | Throwaway container of the CI script |
| 9101, 9102 | Containers created by Terraform |
| 9090 / 3000 | Prometheus / Grafana |
| 30081-30083 | Kubernetes NodePorts (step 11) |


# Step 1 · Prepare the project

```
export MSYS_NO_PATHCONV=1
mkdir -p /c/Sunil/devops-labs/git-server
cp -r /c/Sunil/my_github/devops-learning-series/02-devops-poc /c/Sunil/devops-labs/
cd /c/Sunil/devops-labs/02-devops-poc
```

**Terminal — Git Bash**

```text
$ find . -type f | wc -l
48
$ ls app scripts environments k8s/overlays
app:
Dockerfile
app.py
config.py
logging_config.py
metrics.py
pytest.ini
requirements-dev.txt
requirements.txt
tests

environments:
dev.env.example
prod.env.example
qa.env.example

k8s/overlays:
dev
prod
qa

scripts:
build.sh
ci.sh
deploy.sh
install-git-hooks.sh
smoke_test.sh
status.sh
```


# Step 2 · Git: local remote and a CI gate

- Create the repository, the bare "server" repository, install the pre-push hook and push. The hook runs `scripts/ci.sh` (lint, tests, image build, smoke test) before anything leaves your machine:

**Terminal — Git Bash**

```text
$ git init -q -b main && git add -A && git commit -q -m 'feat: initial DevOps POC' && git log --oneline
warning: in the working copy of 'infra/terraform/terraform.tfvars.example', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'monitoring/grafana/dashboards/devops-poc-app.json', LF will be replaced by CRLF the next time Git touches it
7531edf feat: initial DevOps POC
$ git init --bare --initial-branch=main ../git-server/devops-poc.git
Initialized empty Git repository in C:/Sunil/devops-labs/git-server/devops-poc.git/
$ git remote add origin ../git-server/devops-poc.git && bash scripts/install-git-hooks.sh
Installed .git/hooks/pre-push -> scripts/ci.sh
$ git push -u origin main 2>&1
pre-push: running local CI (scripts/ci.sh) ...
pre-push: CI PASSED - pushing
To ../git-server/devops-poc.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

> **NOTE:** `warning: ... LF will be replaced by CRLF` comes from Git for Windows' default line-ending setting and is harmless here (`.gitattributes` keeps scripts in LF).

- Commit a change that breaks a unit test and try to push it:

**Terminal — Git Bash**

```text
$ git switch -c feature/break-greeting
Switched to a new branch 'feature/break-greeting'
$ sed -i 's/"Task Tracker API"/"Broken"/' app/app.py && git commit -qam 'feat: change greeting'
warning: in the working copy of 'app/app.py', LF will be replaced by CRLF the next time Git touches it
$ git push origin feature/break-greeting 2>&1
pre-push: running local CI (scripts/ci.sh) ...
pre-push: CI FAILED - push blocked. Last lines of .git/last-ci.log:
1.235 =========================== short test summary info ============================
1.235 FAILED tests/test_app.py::test_index - AssertionError: assert 'Broken' == 'Ta...
1.235 1 failed, 16 passed in 0.27s
------
Dockerfile:9
--------------------
   7 |     RUN pip install --no-cache-dir -r requirements-dev.txt
   8 |     COPY . .
   9 | >>> RUN flake8 --max-line-length 120 . && python -m pytest -q
  10 |     
  11 |     FROM python:${PYTHON_VERSION}-slim AS runtime
--------------------
ERROR: failed to build: failed to solve: process "/bin/sh -c flake8 --max-line-length 120 . && python -m pytest -q" did not complete successfully: exit code: 1

View build details: docker-desktop://dashboard/build/desktop-linux/desktop-linux/n749i272f4g0qvf45kkuwdlqk
error: failed to push some refs to '../git-server/devops-poc.git'
$ git ls-remote origin
7531edf6c7a0540f7dc69c738d7e2dd8f7e91187	HEAD
7531edf6c7a0540f7dc69c738d7e2dd8f7e91187	refs/heads/main
```

> **CHECK:** The push was **rejected** by the CI gate; `git ls-remote` shows only `main` on the server.

- A proper feature branch: push (CI passes), merge with a merge commit, push `main`, tag the release:

**Terminal — Git Bash**

```text
$ git switch -c feature/more-tasks
Switched to a new branch 'feature/more-tasks'
$ sed -i 's/^MAX_TASKS=1000/MAX_TASKS=2000/' environments/dev.env.example && git commit -qam 'feat: allow 2000 tasks in dev'
$ git push -u origin feature/more-tasks 2>&1 | grep -E 'pre-push|new branch'
pre-push: running local CI (scripts/ci.sh) ...
pre-push: CI PASSED - pushing
 * [new branch]      feature/more-tasks -> feature/more-tasks
$ git switch main && git merge --no-ff feature/more-tasks -m 'merge: feature/more-tasks'
Switched to branch 'main'
Your branch is up to date with 'origin/main'.
Merge made by the 'ort' strategy.
 environments/dev.env.example | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git push origin main 2>&1 | grep -E 'pre-push|main'
pre-push: running local CI (scripts/ci.sh) ...
pre-push: CI PASSED - pushing
   7531edf..22027ae  main -> main
$ git tag -a v1.0.0 -m 'First release' && git push -q origin v1.0.0 2>&1 | grep -v pre-push; git log --oneline --graph -4
*   22027ae merge: feature/more-tasks
|\  
| * fd8aa90 feat: allow 2000 tasks in dev
|/  
* 7531edf feat: initial DevOps POC
$ git ls-remote origin
22027aed2d46e5ba9b54a3d632393cb0de3c62d5	HEAD
fd8aa9045b7e1a139e8e22795934fbd0818c3daf	refs/heads/feature/more-tasks
22027aed2d46e5ba9b54a3d632393cb0de3c62d5	refs/heads/main
ae81db1713b4125514e93774526423dc6bd7adca	refs/tags/v1.0.0
22027aed2d46e5ba9b54a3d632393cb0de3c62d5	refs/tags/v1.0.0^{}
```


# Step 3 · Build once, deploy many

**Terminal — Git Bash**

```text
$ bash scripts/build.sh 2>&1 | grep -E '==>|passed|Deploy it'
==> Building devops-poc-app:1.0.0-22027ae (lint + unit tests run inside the build)
==> Built devops-poc-app:1.0.0-22027ae
    Deploy it with:  bash scripts/deploy.sh dev 1.0.0-22027ae
```

**Terminal — Git Bash**

```text
$ bash scripts/deploy.sh dev 2>&1 | grep -vE 'Container|Network|^ *$'
==> Created environments/dev.env from the example. Review it (git-ignored, never committed).
==> Deploying devops-poc-app:1.0.0-22027ae to dev
==> Smoke testing http://localhost:8001
  PASS  /health -> 200
  PASS  /ready -> 200
  PASS  /api/tasks -> 200
  PASS  /metrics -> 200
{"environment":"dev","hostname":"b94d07d34199","message":"Welcome to the NEW Task Tracker!","version":"1.0.0"}
==> Smoke test PASSED
$ bash scripts/deploy.sh qa 2>&1 | grep -E 'Deploying|PASSED|FAILED'
==> Deploying devops-poc-app:1.0.0-22027ae to qa
==> Smoke test PASSED
$ docker ps --filter name=devops- --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'
NAMES              IMAGE                          STATUS
devops-qa-app-1    devops-poc-app:1.0.0-22027ae   Up 2 seconds (health: starting)
devops-dev-app-1   devops-poc-app:1.0.0-22027ae   Up 7 seconds (healthy)
```

> **CHECK:** dev and qa run **the same image tag**: one build, two deployments.


# Step 4 · Production configuration and secrets

- Deploy prod with the placeholder secret. It is **expected** to fail:

**Terminal — Git Bash**

```text
$ RETRIES=8 bash scripts/deploy.sh prod 2>&1 | grep -E 'SECRET_KEY|Deploying|FAIL'
!!  environments/prod.env still has the placeholder SECRET_KEY.
==> Deploying devops-poc-app:1.0.0-22027ae to prod
FAIL: /health never became healthy
$ docker logs devops-prod-app-1 2>&1 | grep -m1 'ConfigError:'
config.ConfigError: Invalid configuration: SECRET_KEY must be set to a real value (>= 16 chars) in prod
$ sleep 3; docker inspect devops-prod-app-1 --format 'status={{.State.Status}} restarts={{.RestartCount}}'
status=restarting restarts=7
```

- Generate a real secret (only in the git-ignored `environments/prod.env`) and deploy again:

**Terminal — Git Bash**

```text
$ KEY=$(python -c 'import secrets; print(secrets.token_hex(32))'); sed -i "s/^SECRET_KEY=.*/SECRET_KEY=$KEY/" environments/prod.env
$ bash scripts/deploy.sh prod 2>&1 | grep -E 'Deploying|PASSED'
==> Deploying devops-poc-app:1.0.0-22027ae to prod
==> Smoke test PASSED
$ bash scripts/status.sh
dev   :8001  {"environment":"dev","hostname":"b94d07d34199","message":"Welcome to the NEW Task Tracker!","version":"1.0.0"}
qa    :8002  {"environment":"qa","hostname":"35ba17231e37","message":"Welcome to the NEW Task Tracker!","version":"1.0.0"}
prod  :8003  {"environment":"prod","hostname":"8cc3a90d6e12","message":"Task Tracker API","version":"1.0.0"}
$ curl -s localhost:8003/api/config; echo
{"app_env":"prod","app_version":"1.0.0","enable_debug_endpoints":false,"feature_new_greeting":false,"log_format":"json","log_level":"WARNING","max_tasks":100,"secret_key_set":true}

$ curl -s -o /dev/null -w 'prod /api/simulate/error -> %{http_code}\n' localhost:8003/api/simulate/error
prod /api/simulate/error -> 404
$ curl -s -o /dev/null -w 'dev  /api/simulate/error -> %{http_code}\n' localhost:8001/api/simulate/error
dev  /api/simulate/error -> 500
$ git status --short
```

**Screenshot** (http://localhost:8001/)

![dev: new feature flag on](../../tools/pdf-generator/captures/p2_browser_dev.png)

*dev: new feature flag on*

**Screenshot** (http://localhost:8003/)

![prod: same image, feature flag off](../../tools/pdf-generator/captures/p2_browser_prod.png)

*prod: same image, feature flag off*

> **CHECK:** `git status --short` printed nothing: the real `.env` files with the secret are git-ignored.

- Switch the feature flag on in prod without a rebuild:

**Terminal — Git Bash**

```text
$ sed -i 's/^FEATURE_NEW_GREETING=false/FEATURE_NEW_GREETING=true/' environments/prod.env
$ bash scripts/deploy.sh prod 2>&1 | grep PASSED; curl -s localhost:8003/; echo
==> Smoke test PASSED
{"environment":"prod","hostname":"6b4e90aa32bc","message":"Welcome to the NEW Task Tracker!","version":"1.0.0"}
```


# Step 5 · Infrastructure as Code with Terraform

- Define a helper that runs Terraform from its official image, then init, validate, plan and apply:

```
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
tf() { docker run --rm -v "$(pwd -W):/w" -w /w -v /var/run/docker.sock:/var/run/docker.sock \
        hashicorp/terraform:1.9 "$@" -no-color; }
```

**Terminal — Git Bash**

```text
$ tf init 2>&1 | grep -E 'Installed|successfully'
- Installed kreuzwerker/docker v3.9.0 (self-signed, key ID 0DCE698927DAF8EC)
Terraform has been successfully initialized!
$ tf validate
Success! The configuration is valid.

$ tf plan 2>&1 | grep -E '# docker|Plan:'
  # docker_container.app[0] will be created
  # docker_container.app[1] will be created
  # docker_image.app will be created
  # docker_network.app will be created
Plan: 4 to add, 0 to change, 0 to destroy.
$ tf apply -auto-approve 2>&1 | grep -E 'Creation complete|Apply complete|localhost'
      + "http://localhost:9101",
      + "http://localhost:9102",
docker_image.app: Creation complete after 1s [id=sha256:5cc98d94cc9d3c4154996ed9f6fe0f84f6fe4447fb0e697b9fa95c99ca95d826devops-poc-app:1.0.0]
docker_network.app: Creation complete after 2s [id=0c86b2b9d3f624ed2b01b59c65405b4d2d8600e26c3b8e1a61fa527835dd2e61]
docker_container.app[0]: Creation complete after 1s [id=8bd361552e3b8653cfb9c92dad1b78637c09ac9740bc2d62849a59236befaacf]
docker_container.app[1]: Creation complete after 1s [id=52c5dc773afcb8ab645cd932a64328ae363b35c4265815c3dacb51d4c116ece1]
Apply complete! Resources: 4 added, 0 changed, 0 destroyed.
  "http://localhost:9101",
  "http://localhost:9102",
$ sleep 5; curl -s localhost:9101/; echo
{"environment":"dev","hostname":"8bd361552e3b","message":"Task Tracker API","version":"1.0.0"}
```

- Idempotency and drift: a second plan changes nothing; a container deleted by hand is recreated:

**Terminal — Git Bash**

```text
$ tf plan 2>&1 | grep -E 'No changes|Plan:'
No changes. Your infrastructure matches the configuration.
$ docker rm -f devops-iac-dev-1
devops-iac-dev-1
$ tf plan 2>&1 | grep -E 'will be created|Plan:'
  # docker_container.app[0] will be created
Plan: 1 to add, 0 to change, 0 to destroy.
$ tf apply -auto-approve 2>&1 | grep -E 'Apply complete'
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
$ tf destroy -auto-approve 2>&1 | grep -E 'Destroy complete'
Destroy complete! Resources: 4 destroyed.
```

```
cd ../..
```


# Step 6 · Monitoring with Prometheus and Grafana

```
cp monitoring/.env.example monitoring/.env      # set your own Grafana password
```

**Terminal — Git Bash**

```text
$ docker compose -f monitoring/docker-compose.monitoring.yml up -d 2>&1 | grep -E 'Container'
 Container devops-monitoring-prometheus-1 Creating 
 Container devops-monitoring-prometheus-1 Created 
 Container devops-monitoring-grafana-1 Creating 
 Container devops-monitoring-grafana-1 Created 
 Container devops-monitoring-prometheus-1 Starting 
 Container devops-monitoring-prometheus-1 Started 
 Container devops-monitoring-grafana-1 Starting 
 Container devops-monitoring-grafana-1 Started 
$ timeout 150 bash monitoring/generate_traffic.sh http://localhost:8001 140 | head -1
Sending traffic to http://localhost:8001 for 140s (Ctrl+C to stop)
$ curl -s localhost:9090/api/v1/targets | python -c "import json,sys; [print(t['labels']['environment'], t['scrapeUrl'], t['health']) for t in json.load(sys.stdin)['data']['activeTargets'] if 'environment' in t['labels']]"
prod http://app-prod:5000/metrics up
dev http://app-dev:5000/metrics up
qa http://app-qa:5000/metrics up
```

- Prometheus → **Status → Targets**: the three environments are scraped every 10 seconds:

**Screenshot** (http://localhost:9090/targets)

![p2_prom_targets.png](../../tools/pdf-generator/captures/p2_prom_targets.png)

- Prometheus → **Graph**: requests per second per environment:

**Screenshot** (http://localhost:9090/graph?g0.expr=sum by (environment) (rate(http_requests_total[1m])))

![p2_prom_graph.png](../../tools/pdf-generator/captures/p2_prom_graph.png)

- Prometheus → **Alerts**: `HighErrorRate` fires because about 20 % of the generated traffic hits the error endpoint:

**Screenshot** (http://localhost:9090/alerts)

![p2_prom_alerts.png](../../tools/pdf-generator/captures/p2_prom_alerts.png)

- Grafana (log in with the user from `monitoring/.env`) → Dashboards → *DevOps POC* → *Task Tracker (RED metrics)*:

**Screenshot** (http://localhost:3000/d/devops-poc-app/?var-environment=dev)

![p2_grafana.png](../../tools/pdf-generator/captures/p2_grafana.png)


# Step 7 · Trace one request through the logs

**Terminal — Git Bash**

```text
$ curl -s -H 'X-Request-ID: trace-me-123' localhost:8001/api/simulate/error; echo
{"error":"internal server error","request_id":"trace-me-123"}

$ docker logs devops-dev-app-1 2>&1 | grep trace-me-123 | cut -c1-230
{"timestamp": "2026-11-24T08:46:59.908483+00:00", "level": "ERROR", "logger": "devops-poc", "message": "unhandled error", "request_id": "trace-me-123", "exception": "Traceback (most recent call last):\n  File \"/usr/local/lib/pyth
{"timestamp": "2026-11-24T08:46:59.909219+00:00", "level": "INFO", "logger": "devops-poc", "message": "request completed", "request_id": "trace-me-123", "method": "GET", "path": "/api/simulate/error", "status": 500, "duration_ms":
```

> **CHECK:** Both log lines carry `request_id: trace-me-123`: the error with its stack trace and the request summary.


# Step 8 · Troubleshooting drills


### Drill A: the app will not start (bad configuration)

**Terminal — Git Bash**

```text
$ sed -i 's/^LOG_LEVEL=.*/LOG_LEVEL=VERBOSE/' environments/dev.env
$ RETRIES=6 bash scripts/deploy.sh dev 2>&1 | grep -E 'Deploying|FAIL'
==> Deploying devops-poc-app:1.0.0-22027ae to dev
FAIL: /health never became healthy
$ docker logs devops-dev-app-1 2>&1 | grep -m1 'ConfigError:'
config.ConfigError: Invalid configuration: LOG_LEVEL must be one of ('DEBUG', 'INFO', 'WARNING', 'ERROR'), got 'VERBOSE'
$ sed -i 's/^LOG_LEVEL=.*/LOG_LEVEL=DEBUG/' environments/dev.env && bash scripts/deploy.sh dev 2>&1 | grep PASSED
==> Smoke test PASSED
```


### Drill B: alive but not ready

**Terminal — Git Bash**

```text
$ curl -s -X POST localhost:8001/api/simulate/not-ready; echo
{"ready":false}

$ curl -s -o /dev/null -w '/health -> %{http_code}\n' localhost:8001/health; curl -s -o /dev/null -w '/ready  -> %{http_code}\n' localhost:8001/ready
/health -> 200
/ready  -> 503
$ curl -s -X POST localhost:8001/api/simulate/not-ready; echo
{"ready":true}
```


### Drill C: out of memory

**Terminal — Git Bash**

```text
$ docker run --name oom --memory 20m python:3.12-slim python -c 'x = bytearray(100_000_000)'; echo exit=$?
exit=137
$ docker inspect oom --format 'ExitCode={{.State.ExitCode}} OOMKilled={{.State.OOMKilled}}'
ExitCode=137 OOMKilled=true
```

| Symptom | First command | Typical cause |
| --- | --- | --- |
| Container `Restarting` | `docker logs <name>` | Configuration / secret error |
| HTTP 500 | `docker logs ... \| grep <request_id>` | Exception in code |
| Exit code 137 | `docker inspect --format '{{.State.OOMKilled}}'` | Memory limit |
| `/ready` 503 | `curl /health` vs `/ready` | Dependency not ready |


# Step 9 · Clean up

```
docker compose -f monitoring/docker-compose.monitoring.yml down -v
for e in dev qa prod; do docker compose -p devops-$e --env-file environments/$e.env down; done
docker network rm devops-net
```


# Step 10 · Kubernetes manifests (render)

- Kustomize builds one manifest set per environment from the shared base:

**Terminal — Git Bash**

```text
$ kubectl kustomize k8s/overlays/prod | grep -E '^kind:|namespace:|replicas:|image:|nodePort:|APP_ENV|LOG_LEVEL'
kind: Namespace
  APP_ENV: prod
  LOG_LEVEL: WARNING
kind: ConfigMap
  namespace: devops-prod
kind: Service
  namespace: devops-prod
    nodePort: 30083
kind: Deployment
  namespace: devops-prod
  replicas: 3
        image: devops-poc-app:1.0.0
```


# Step 11 · Kubernetes deployment (optional)

> **WATCH OUT:** Not executed while writing (no cluster was available). Commands follow the companion guide, section 6.7.

```
# Docker Desktop -> Settings -> Kubernetes -> Enable Kubernetes
kubectl config use-context docker-desktop
docker build -t devops-poc-app:1.0.0 --build-arg APP_VERSION=1.0.0 app
kubectl apply -k k8s/overlays/dev
kubectl get all -n devops-dev
curl -s localhost:30081/
kubectl delete pod -n devops-dev -l app=devops-poc-app          # self-healing
kubectl scale deployment devops-poc-app -n devops-dev --replicas=3
kubectl set image deployment/devops-poc-app app=devops-poc-app:9.9.9 -n devops-dev   # bad image
kubectl rollout undo deployment/devops-poc-app -n devops-dev
kubectl delete -k k8s/overlays/dev
```

> **CHECK:** **Done when:** steps 2–8 gave the same results as the windows above. Next: POC 3 runbook (Jenkins).
