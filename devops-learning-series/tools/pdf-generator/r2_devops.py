from guide_render import *

POC = "02-devops-poc"
KICKER = "DEVOPS LEARNING SERIES · POC 2 OF 4 · HANDS-ON RUNBOOK"
TITLE = "POC 2 · DevOps practices hands-on runbook"
SUBTITLE = ("Git with a local remote and a CI gate, build once / deploy many to dev, QA and prod, secrets, "
            "Terraform, Prometheus + Grafana and troubleshooting drills, executed step by step.")
META = [
    ("Machine", "Your Windows laptop: Docker Desktop + Git Bash. No cloud account"),
    ("Working folder", "`C:\\Sunil\\devops-labs\\02-devops-poc` and `C:\\Sunil\\devops-labs\\git-server`"),
    ("Companion guide", "`POC-2-DevOps-Practices-and-Kubernetes.pdf` (theory, every file explained)"),
    ("Evidence", "Terminal windows and screenshots are real, captured on 2026-11-24. Hashes, IDs and times differ "
                 "on your machine. Step 11 (Kubernetes) was not run on a live cluster"),
]
HEADER = "Hands-on runbook · POC 2"
FOOTER = "devops-learning-series · DevOps runbook"

BLOCKS = [
    H1("Project scope"),
    N(["Git + a local bare repository as the remote (your local \"GitHub\")",
       "Local CI: `scripts/ci.sh` + a `pre-push` hook (blocks red builds)",
       "Docker + Docker Compose (dev, QA and prod side by side)",
       "Python Task Tracker API (config validation, JSON logs, Prometheus metrics)",
       "Terraform (runs from the `hashicorp/terraform` image, no install)",
       "Prometheus + alert rules + Grafana dashboard",
       "Kubernetes manifests with Kustomize (Docker Desktop Kubernetes, optional)"]),
    T(["Port", "Used by"],
      [["8001 / 8002 / 8003", "App in dev / qa / prod"], ["8099", "Throwaway container of the CI script"],
       ["9101, 9102", "Containers created by Terraform"], ["9090 / 3000", "Prometheus / Grafana"],
       ["30081-30083", "Kubernetes NodePorts (step 11)"]], [0.3, 0.7]),

    H1("Step 1 · Prepare the project"),
    CODE("""export MSYS_NO_PATHCONV=1
mkdir -p /c/Sunil/devops-labs/git-server
cp -r /c/Sunil/my_github/devops-learning-series/02-devops-poc /c/Sunil/devops-labs/
cd /c/Sunil/devops-labs/02-devops-poc"""),
    TERM("p2_tree"),

    H1("Step 2 · Git: local remote and a CI gate"),
    B(["Create the repository, the bare \"server\" repository, install the pre-push hook and push. The hook runs "
       "`scripts/ci.sh` (lint, tests, image build, smoke test) before anything leaves your machine:"]),
    TERM("p2_git_init"),
    NOTE("`warning: ... LF will be replaced by CRLF` comes from Git for Windows' default line-ending setting and "
         "is harmless here (`.gitattributes` keeps scripts in LF)."),
    B(["Commit a change that breaks a unit test and try to push it:"]),
    TERM("p2_git_blocked", max_lines=34),
    CHECK("The push was **rejected** by the CI gate; `git ls-remote` shows only `main` on the server."),
    B(["A proper feature branch: push (CI passes), merge with a merge commit, push `main`, tag the release:"]),
    TERM("p2_git_merge"),

    H1("Step 3 · Build once, deploy many"),
    TERM("p2_build"),
    TERM("p2_deploy"),
    CHECK("dev and qa run **the same image tag**: one build, two deployments."),

    H1("Step 4 · Production configuration and secrets"),
    B(["Deploy prod with the placeholder secret. It is **expected** to fail:"]),
    TERM("p2_prod_fail"),
    B(["Generate a real secret (only in the git-ignored `environments/prod.env`) and deploy again:"]),
    TERM("p2_prod_fix"),
    SHOT("p2_browser_dev", "http://localhost:8001/", "dev: new feature flag on", width=0.62),
    SHOT("p2_browser_prod", "http://localhost:8003/", "prod: same image, feature flag off", width=0.62),
    CHECK("`git status --short` printed nothing: the real `.env` files with the secret are git-ignored."),
    B(["Switch the feature flag on in prod without a rebuild:"]),
    TERM("p2_flag"),

    H1("Step 5 · Infrastructure as Code with Terraform"),
    B(["Define a helper that runs Terraform from its official image, then init, validate, plan and apply:"]),
    CODE("""cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
tf() { docker run --rm -v "$(pwd -W):/w" -w /w -v /var/run/docker.sock:/var/run/docker.sock \\
        hashicorp/terraform:1.9 "$@" -no-color; }"""),
    TERM("p2_tf"),
    B(["Idempotency and drift: a second plan changes nothing; a container deleted by hand is recreated:"]),
    TERM("p2_tf_drift"),
    CODE("cd ../.."),

    H1("Step 6 · Monitoring with Prometheus and Grafana"),
    CODE("cp monitoring/.env.example monitoring/.env      # set your own Grafana password"),
    TERM("p2_monitoring"),
    B(["Prometheus → **Status → Targets**: the three environments are scraped every 10 seconds:"]),
    SHOT("p2_prom_targets", "http://localhost:9090/targets"),
    B(["Prometheus → **Graph**: requests per second per environment:"]),
    SHOT("p2_prom_graph", "http://localhost:9090/graph?g0.expr=sum by (environment) (rate(http_requests_total[1m]))"),
    B(["Prometheus → **Alerts**: `HighErrorRate` fires because about 20 % of the generated traffic hits the error "
       "endpoint:"]),
    SHOT("p2_prom_alerts", "http://localhost:9090/alerts"),
    B(["Grafana (log in with the user from `monitoring/.env`) → Dashboards → *DevOps POC* → *Task Tracker (RED "
       "metrics)*:"]),
    SHOT("p2_grafana", "http://localhost:3000/d/devops-poc-app/?var-environment=dev"),

    H1("Step 7 · Trace one request through the logs"),
    TERM("p2_trace"),
    CHECK("Both log lines carry `request_id: trace-me-123`: the error with its stack trace and the request summary."),

    H1("Step 8 · Troubleshooting drills"),
    H3("Drill A: the app will not start (bad configuration)"),
    TERM("p2_drill_config"),
    H3("Drill B: alive but not ready"),
    TERM("p2_drill_ready"),
    H3("Drill C: out of memory"),
    TERM("p2_drill_oom"),
    T(["Symptom", "First command", "Typical cause"],
      [["Container `Restarting`", "`docker logs <name>`", "Configuration / secret error"],
       ["HTTP 500", "`docker logs ... | grep <request_id>`", "Exception in code"],
       ["Exit code 137", "`docker inspect --format '{{.State.OOMKilled}}'`", "Memory limit"],
       ["`/ready` 503", "`curl /health` vs `/ready`", "Dependency not ready"]], [0.22, 0.45, 0.33]),

    H1("Step 9 · Clean up"),
    CODE("""docker compose -f monitoring/docker-compose.monitoring.yml down -v
for e in dev qa prod; do docker compose -p devops-$e --env-file environments/$e.env down; done
docker network rm devops-net"""),

    H1("Step 10 · Kubernetes manifests (render)"),
    B(["Kustomize builds one manifest set per environment from the shared base:"]),
    TERM("p2_k8s_render"),

    H1("Step 11 · Kubernetes deployment (optional)"),
    WARN("Not executed while writing (no cluster was available). Commands follow the companion guide, section 6.7."),
    CODE("""# Docker Desktop -> Settings -> Kubernetes -> Enable Kubernetes
kubectl config use-context docker-desktop
docker build -t devops-poc-app:1.0.0 --build-arg APP_VERSION=1.0.0 app
kubectl apply -k k8s/overlays/dev
kubectl get all -n devops-dev
curl -s localhost:30081/
kubectl delete pod -n devops-dev -l app=devops-poc-app          # self-healing
kubectl scale deployment devops-poc-app -n devops-dev --replicas=3
kubectl set image deployment/devops-poc-app app=devops-poc-app:9.9.9 -n devops-dev   # bad image
kubectl rollout undo deployment/devops-poc-app -n devops-dev
kubectl delete -k k8s/overlays/dev"""),
    CHECK("**Done when:** steps 2–8 gave the same results as the windows above. Next: POC 3 runbook (Jenkins)."),
]
