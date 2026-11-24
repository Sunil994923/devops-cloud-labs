from guide_render import *

POC = "02-devops-poc"
KICKER = "DEVOPS LEARNING SERIES · POC 2 OF 4 · LOCAL HANDS-ON GUIDE"
TITLE = "POC 2 · DevOps practices, environments, monitoring and Kubernetes"
SUBTITLE = ("Git workflows with a local remote, a CI gate, build once / deploy many to dev, QA and prod, "
            "configuration and secrets, infrastructure as code, monitoring, troubleshooting and Kubernetes.")
META = [
    ("Working folder", "`C:\\Sunil\\devops-labs\\02-devops-poc`  (+ `C:\\Sunil\\devops-labs\\git-server`)"),
    ("Prerequisites", "POC 1 completed (Docker basics); Docker Desktop and Git Bash installed"),
    ("Mode", "Fully local. Git remote = a bare repository on your disk; Terraform runs in a container"),
    ("Time", "About 7–9 hours across several sessions"),
    ("Status", "Written 2026-11-24. Sections 6.1–6.6 were executed while writing this guide. The Kubernetes "
               "manifests were validated with kustomize and kubeconform; section 6.7 was not run on a live cluster."),
]
HEADER = "Local hands-on guide · POC 2"
FOOTER = "devops-learning-series · DevOps practices"

BLOCKS = [
    # =====================================================================================
    H1("1. Introduction and objectives"),
    H2("1.1 What this POC is about"),
    P("DevOps is how development and operations work together so that software is delivered **quickly, often and "
      "reliably**. Instead of a developer handing code to an operations team, both work through the same "
      "automated, version-controlled workflow: every change goes through Git, is built and tested automatically, "
      "is deployed with scripts, and is watched by monitoring."),
    P("In this POC you take a small *Task Tracker* API and run it through that complete workflow on your own "
      "machine. The application is designed for operations practice: it validates its configuration at startup, "
      "writes structured JSON logs with request IDs, exposes Prometheus metrics and health probes, and can simulate "
      "failures so that you can practise troubleshooting."),
    H2("1.2 What you will build"),
    T(["Area", "What you build", "Practice it teaches"],
      [["Source control", "Local Git server (bare repo), feature branches, merges, tags", "Branching strategies, code review flow"],
       ["Continuous integration", "`scripts/ci.sh` + a pre-push hook that blocks red builds", "Automated quality gates"],
       ["Build & deploy", "`build.sh` (one immutable image) and `deploy.sh <env>`", "Build once, deploy many"],
       ["Environments", "dev, QA and prod side by side from one Compose file", "Config vs code vs secrets, feature flags"],
       ["Infrastructure", "Terraform code that provisions containers and a network", "Infrastructure as Code, state, drift"],
       ["Observability", "Prometheus, alert rules, Grafana dashboard, JSON logs", "Metrics, logs, alerts, tracing a request"],
       ["Operations", "Six incident drills and a post-mortem", "Systematic troubleshooting"],
       ["Kubernetes", "Kustomize base + dev/QA/prod overlays", "Clusters, nodes, Pods, Deployments, Services"]],
      [0.17, 0.45, 0.38]),
    H2("1.3 Final demonstration"),
    P("One image `devops-poc-app:1.0.0-<sha>` runs in three environments with different behaviour; prod refuses to "
      "start until a real secret is configured; a push containing a failing test is rejected before it leaves your "
      "machine; Grafana shows request rate, errors and latency while Prometheus fires an alert; Terraform recreates "
      "a container that someone deleted by hand; and the same app runs on Kubernetes with self-healing and rollback."),
    H2("1.4 Learning objectives"),
    N(["Explain the DevOps lifecycle, the CALMS principles and the four DORA metrics, and map each phase to files.",
       "Use Git like a team: branches, merges, conflicts, tags, safe undo, and a remote repository.",
       "Automate CI (lint, tests, image build, smoke test) and use it as a gate before code is shared.",
       "Apply build once / deploy many with immutable, traceable image tags.",
       "Separate code, configuration and secrets; validate configuration at startup; use feature flags.",
       "Manage infrastructure with Terraform: init, plan, apply, idempotency, drift, destroy.",
       "Instrument and monitor a service (RED metrics, alerts, structured logs, request IDs).",
       "Troubleshoot incidents with a method, not guesses, and write a blameless post-mortem.",
       "Explain and use the core Kubernetes objects: cluster, node, Pod, ReplicaSet, Deployment, Service, ConfigMap, "
       "Secret, probes, rolling updates and rollback."]),
    NOTE("POC 2 of 4. It reuses the Dockerfile patterns from POC 1; POCs 3 and 4 run the same build / test / "
         "deploy / verify ideas from Jenkins."),

    # =====================================================================================
    H1("2. Theoretical concepts"),
    H2("2.1 What DevOps is (and is not)"),
    P("DevOps is a **culture plus practices plus tools**. It is not a job title or a single tool. Its goal is short, "
      "safe feedback loops between writing code and running it in production."),
    T(["Before DevOps", "With DevOps"],
      [["Developers throw code over the wall to operations", "One team owns a service from code to production"],
       ["Large, risky releases every few months", "Small, frequent, low-risk releases"],
       ["Manual server setup and deploy checklists", "Everything automated and versioned in Git"],
       ["Works on my machine", "The same image runs in every environment"],
       ["Customers report outages", "Monitoring and alerts detect problems first"],
       ["Blame after incidents", "Blameless post-mortems and continuous improvement"]], [0.5, 0.5]),
    H2("2.2 The DevOps lifecycle"),
    DIAG([("plan", "Plan\nissues, priorities", 0, 0, 1, 1, "actor"), ("code", "Code\nbranch, review", 1, 0, 1, 1, "box"),
          ("build", "Build\nimage", 2, 0, 1, 1, "box"), ("test", "Test\nlint + unit", 3, 0, 1, 1, "box"),
          ("release", "Release\nversion + tag", 4, 0, 1, 1, "box"), ("deploy", "Deploy\ndev → qa → prod", 5, 0, 1, 1, "accent"),
          ("operate", "Operate\nconfig, infra", 5, 1, 1, 1, "navy"), ("monitor", "Monitor\nmetrics, logs, alerts", 2, 1, 2, 1, "good")],
         [("plan", "code"), ("code", "build"), ("build", "test"), ("test", "release"), ("release", "deploy"),
          ("deploy", "operate"), ("operate", "monitor"), ("monitor", "plan", "feedback", "dashed")],
         [], cols=6, rows=2, height=44,
         caption="Figure 1. The DevOps loop: monitoring feeds the next round of planning."),
    T(["Phase", "Where in this POC"],
      [["Plan", "Issues / the PR template in `.github/` (optional), branch names"],
       ["Code", "Feature branches pushed to the local Git server (6.1)"],
       ["Build", "`scripts/build.sh`, multi-stage `app/Dockerfile`"],
       ["Test", "flake8 + pytest inside the build; `scripts/ci.sh`; pre-push hook"],
       ["Release", "`VERSION` file + image tag `1.0.0-<git sha>`; Git tags"],
       ["Deploy", "`scripts/deploy.sh dev|qa|prod`, `kubectl apply -k`"],
       ["Operate", "`environments/*.env`, Terraform in `infra/terraform`"],
       ["Monitor", "Prometheus, alert rules, Grafana, JSON logs (`monitoring/`)"]], [0.18, 0.82]),
    H3("CALMS and DORA"),
    T(["Principle", "Meaning"],
      [["Culture", "Shared ownership, blameless learning"], ["Automation", "If you do it twice, script it"],
       ["Lean", "Small batches, remove waiting"], ["Measurement", "Measure flow and stability"],
       ["Sharing", "Knowledge lives in the repository: docs, runbooks, code"]], [0.25, 0.75]),
    T(["DORA metric", "Meaning", "Elite level"],
      [["Deployment frequency", "How often you release to production", "On demand, several per day"],
       ["Lead time for changes", "Commit → running in production", "Less than one day"],
       ["Change failure rate", "Share of releases causing incidents", "0–15 %"],
       ["Time to restore service", "How fast you recover", "Less than one hour"]], [0.28, 0.44, 0.28]),
    H2("2.3 Git and source code management"),
    P("Git records every change as a **commit**: a snapshot of the project plus author, time, message and parent "
      "commit(s), identified by a SHA hash. A **branch** is only a movable pointer to a commit, so creating one is "
      "instant. A **remote** is another copy of the repository (GitHub, GitLab, or in this POC a *bare* repository on "
      "your disk) that the team pushes to and pulls from."),
    DIAG([("wd", "Working directory\nyour files", 0, 0, 1, 1, "actor"), ("idx", "Staging area\nindex", 2, 0, 1, 1, "box"),
          ("local", "Local repository\n.git/", 4, 0, 1, 1, "store"), ("remote", "Remote repository\ngit-server/*.git", 4, 1, 1, 1, "navy")],
         [("wd", "idx", "git add"), ("idx", "local", "git commit"), ("local", "remote", "git push"),
          ("remote", "wd", "git pull / clone", "dashed")],
         [], cols=6, rows=2, height=50,
         caption="Figure 2. The three local areas of Git and the remote."),
    T(["Strategy", "How it works", "Best for"],
      [["GitHub Flow (used here)", "`main` always deployable; short-lived `feature/*` branches merged after review + CI",
        "Most teams practising continuous delivery"],
       ["Git Flow", "`main`, `develop`, `feature/*`, `release/*`, `hotfix/*`", "Versioned products with planned releases"],
       ["Trunk-based", "Everyone integrates into `main` at least daily, unfinished work behind feature flags",
        "High-performing teams with strong CI"]], [0.22, 0.48, 0.30]),
    P("**Merge** joins histories with a merge commit; **rebase** replays commits on a new base (rewrites hashes; never "
      "rebase shared branches). **revert** undoes a commit with a new commit (safe on shared branches); **reset** "
      "moves the branch pointer (only for unpushed work). Conventions used here: `feature/<topic>` branches, "
      "Conventional Commit messages (`feat: ...`, `fix: ...`), and SemVer tags (`v1.1.0`)."),
    H2("2.4 Continuous integration and delivery"),
    T(["Term", "Meaning", "In this POC"],
      [["Continuous Integration (CI)", "Every change is built and tested automatically", "`scripts/ci.sh`, pre-push hook"],
       ["Continuous Delivery", "Every green build can be released with one command", "`scripts/deploy.sh <env>`"],
       ["Continuous Deployment", "Every green build is released automatically", "Jenkins pipeline in POC 4"],
       ["Quality gate", "A check that stops the pipeline when it fails", "flake8, pytest, smoke test"],
       ["Build once, deploy many", "One immutable artifact promoted through environments", "Tag `1.0.0-<sha>` in dev, qa, prod"]],
      [0.26, 0.42, 0.32]),
    H2("2.5 Environments, configuration and secrets"),
    P("Following the **12-factor app** rule, configuration lives in environment variables, not in code. The same image "
      "therefore runs in **dev** (developers, verbose logs, experimental features), **QA** (testers, production-like) "
      "and **prod** (real users, strict settings). Only the environment differs."),
    T(["Kind", "Examples", "Stored in"],
      [["Code", "`app.py`", "Git, baked into the image"],
       ["Configuration", "`LOG_LEVEL`, `MAX_TASKS`, feature flags", "`environments/<env>.env`, Kubernetes ConfigMap"],
       ["Secrets", "`SECRET_KEY`, passwords, tokens", "Git-ignored env files, Kubernetes Secret, a vault; never Git"]],
      [0.17, 0.38, 0.45]),
    P("**Fail fast:** `config.py` validates the configuration at startup. A prod container with a missing or "
      "placeholder secret refuses to start, which is far better than running with a weak secret. **Feature flags** "
      "(`FEATURE_NEW_GREETING`) switch behaviour per environment without a new build."),
    H2("2.6 Infrastructure as Code with Terraform"),
    P("Infrastructure (servers, networks, containers, DNS, databases) is described in declarative files kept in Git. "
      "A tool compares the files with reality and makes the changes. Terraform's **providers** talk to APIs (AWS, "
      "Azure, or, here, the Docker Engine, so it costs nothing). Terraform records what it created in a **state** "
      "file. `plan` shows the difference between code and reality; `apply` executes it; running `apply` twice "
      "changes nothing (**idempotency**); manual changes outside Terraform are **drift**, detected by the next plan."),
    DIAG([("tf", "*.tf files\ndesired state", 0, 0, 2, 1, "actor"),
          ("state", "terraform.tfstate\nwhat was created", 0, 1, 2, 1, "store"),
          ("plan", "terraform plan\nshows + create, ~ change, - destroy", 3, 0, 2, 1, "accent"),
          ("apply", "terraform apply\nexecutes the plan", 3, 1, 2, 1, "navy"),
          ("real", "Real infrastructure\nDocker containers + network", 6, 0, 2, 2, "good")],
         [("tf", "plan"), ("state", "plan"), ("plan", "apply"), ("apply", "real", "API calls")],
         [], cols=8, rows=2, height=48,
         caption="Figure 3. Terraform compares desired state (code), recorded state and reality (refreshed before "
                 "every plan), then applies the difference through the provider."),
    H2("2.7 Observability: metrics, logs and alerts"),
    T(["Pillar", "Answers", "Here"],
      [["Metrics", "How much? How fast? How often?", "`/metrics` → Prometheus → Grafana"],
       ["Logs", "What exactly happened?", "JSON lines on stdout with `request_id`"],
       ["Traces", "Where did the time go across services?", "Request ID as a first step (`X-Request-ID`)"]],
      [0.15, 0.42, 0.43]),
    P("For services, measure **RED**: **R**ate (`http_requests_total`), **E**rrors (status `5xx`), **D**uration "
      "(`http_request_duration_seconds` histogram → p95). Prometheus **pulls** (`scrapes`) `/metrics` every 10 s and "
      "evaluates **alert rules** in PromQL. A **counter** only increases, a **gauge** goes up and down, a "
      "**histogram** counts observations in buckets so percentiles can be computed."),
    H2("2.8 Kubernetes fundamentals"),
    P("Kubernetes is a **container orchestrator**. You declare the desired state (for example *three replicas of "
      "this image behind one address*) and controllers continuously make reality match it: they restart crashed "
      "containers, replace failed nodes and roll out new versions gradually."),
    DIAG([("kubectl", "kubectl apply -k", 0, 0, 1, 1, "actor"),
          ("api", "kube-apiserver\nvalidates, front door", 1, 0, 1, 1, "navy"), ("etcd", "etcd\ncluster state", 1, 1, 1, 1, "store"),
          ("sched", "scheduler\npicks a node", 2, 0, 1, 1, "box"), ("cm", "controller manager\nreconcile loops", 2, 1, 1, 1, "box"),
          ("kubelet", "kubelet\nruns Pods, probes", 4, 0, 1, 1, "accent"), ("proxy", "kube-proxy\nService routing", 4, 1, 1, 1, "accent"),
          ("pods", "Pods\ncontainers", 5, 0, 1, 2, "good")],
         [("kubectl", "api", "REST"), ("api", "etcd"), ("sched", "api", "watch", "dashed"),
          ("kubelet", "api", "watch / report", "dashed"), ("kubelet", "pods")],
         [("Control plane", 1, 0, 2, 1), ("Worker node", 4, 0, 5, 1)], cols=6, rows=2, height=56,
         caption="Figure 4. Control plane and worker node components. kubectl talks to the API server over REST; "
                 "the scheduler and kubelets watch the API server for work."),
    T(["Object", "What it is", "File"],
      [["Cluster / Node", "Control plane + machines that run Pods", "Docker Desktop: one node `docker-desktop`"],
       ["Namespace", "Virtual cluster for isolation", "`devops-dev`, `devops-qa`, `devops-prod`"],
       ["Pod", "Smallest unit: one or more containers sharing network/storage", "created by the Deployment"],
       ["ReplicaSet", "Keeps N identical Pods running", "created by the Deployment"],
       ["Deployment", "Declarative updates: rolling update, rollback", "`k8s/base/deployment.yaml`"],
       ["Service", "Stable IP + DNS name, load-balances to **ready** Pods", "`k8s/base/service.yaml` (NodePort)"],
       ["ConfigMap / Secret", "Configuration / sensitive configuration", "`configmap.yaml` / created with kubectl"],
       ["Liveness probe", "Failing → container is restarted", "`/health`"],
       ["Readiness probe", "Failing → Pod removed from the Service, not restarted", "`/ready`"],
       ["Kustomize", "Base YAML + per-environment overlays, built into kubectl", "`k8s/overlays/<env>`"]],
      [0.2, 0.45, 0.35]),
    T(["Service type", "Reachable from", "Use"],
      [["ClusterIP", "Inside the cluster only", "Internal services"],
       ["NodePort", "`<node>:30000-32767`", "Local labs (30081/30082/30083 here)"],
       ["LoadBalancer", "A cloud load balancer IP", "Production in the cloud (costs money)"]], [0.2, 0.4, 0.4]),

    # =====================================================================================
    H1("3. Prerequisites and environment setup"),
    H2("3.1 Hardware"),
    T(["Resource", "Minimum", "Recommended", "Why"],
      [["CPU", "4 cores", "6+ cores", "Three environments + Prometheus + Grafana + Kubernetes"],
       ["RAM", "8 GB", "16 GB", "Docker Desktop VM ~4 GB, Kubernetes adds 1–2 GB"],
       ["Disk", "20 GB free", "40 GB free", "Images (~2 GB), Kubernetes system images (~1 GB), metrics"]],
      [0.14, 0.18, 0.18, 0.5]),
    H2("3.2 Software"),
    T(["Tool", "Needed for", "Install / note"],
      [["Docker Desktop + Compose v2", "All sections", "From POC 1"],
       ["Git for Windows (Git Bash)", "All sections; scripts are bash", "From POC 1"],
       ["Terraform", "6.4", "**No install needed**: runs from the official `hashicorp/terraform:1.9` image"],
       ["kubectl", "6.7", "Bundled with Docker Desktop (`kubectl version --client`)"],
       ["Local Kubernetes cluster", "6.7", "Docker Desktop → Settings → Kubernetes → *Enable Kubernetes*"],
       ["Python 3.11–3.13", "Optional", "Run tests outside Docker"],
       ["jq", "Optional (6.5)", "`winget install jqlang.jq` for filtering JSON logs"]], [0.28, 0.25, 0.47]),
    CODE("""docker version && docker compose version && git --version
kubectl version --client            # needed only for section 6.7"""),
    H2("3.3 Create the folders"),
    CODE("""export MSYS_NO_PATHCONV=1                                       # see WATCH OUT below
mkdir -p /c/Sunil/devops-labs/git-server                        # your local "GitHub"
mkdir -p /c/Sunil/devops-labs/02-devops-poc
cd /c/Sunil/devops-labs/02-devops-poc
mkdir -p app/tests environments scripts infra/terraform \\
  monitoring/prometheus monitoring/grafana/provisioning/datasources \\
  monitoring/grafana/provisioning/dashboards monitoring/grafana/dashboards \\
  k8s/base k8s/overlays/dev k8s/overlays/qa k8s/overlays/prod .github/workflows""", "Git Bash"),
    WARN("**Git Bash path conversion:** Git Bash rewrites arguments that start with `/` into Windows "
         "paths (`/data` becomes `C:/Program Files/Git/data`), which breaks commands such as "
         "`docker exec web cat /tmp/x`. Run `export MSYS_NO_PATHCONV=1` in every new Git Bash window "
         "(or add that line to `~/.bashrc`), and use `$(pwd -W)` instead of `$PWD` in volume mounts."),
    H2("3.4 Ports used"),
    T(["Port", "Service"],
      [["8001 / 8002 / 8003", "App in dev / qa / prod (Compose)"], ["8099", "Throwaway container of `ci.sh`"],
       ["9090 / 3000", "Prometheus / Grafana"], ["9101+", "Containers created by Terraform"],
       ["30081 / 30082 / 30083", "App in Kubernetes dev / qa / prod (NodePort)"]], [0.3, 0.7]),
    H2("3.5 Cost"),
    P("Everything is free and local: no GitHub, no cloud, no paid tools. (Docker Desktop licensing note: see POC 1.)"),

    # =====================================================================================
    H1("4. Architecture and workflow"),
    H2("4.1 How development and operations work together here"),
    DIAG([("dev", "Developer\nfeature branch", 0, 0, 1, 1, "actor"),
          ("hook", "pre-push hook\nscripts/ci.sh", 1, 0, 1, 1, "accent"),
          ("git", "Local Git server\ndevops-poc.git", 2, 0, 1, 1, "store"),
          ("build", "build.sh\nimage 1.0.0-<sha>", 3, 0, 1, 1, "navy"),
          ("dev_env", "dev :8001", 5, 0, 1, 1, "good"), ("qa_env", "qa :8002", 5, 1, 1, 1, "good"),
          ("prod_env", "prod :8003", 5, 2, 1, 1, "good"),
          ("k8s", "Kubernetes\nk8s/overlays", 3, 1, 1, 1, "box"), ("tf", "Terraform\ninfra/terraform", 2, 2, 1, 1, "box"),
          ("prom", "Prometheus\n+ Grafana", 4, 2, 1, 1, "box")],
         [("dev", "hook"), ("hook", "git"), ("git", "build"),
          ("build", "dev_env", "deploy dev"), ("build", "qa_env", "promote"), ("build", "prod_env"),
          ("build", "k8s"), ("prod_env", "prom", None, "dashed"), ("prom", "dev", "alerts / feedback", "dashed")],
         [], cols=6, rows=3, height=72,
         caption="Figure 5. Developer and operations activities: push → pre-push CI gate → local Git server → "
                 "merge to main → one image built → deployed to dev and promoted unchanged to qa and prod (or "
                 "Kubernetes); Terraform manages infrastructure; Prometheus scrapes /metrics and alerts feed back "
                 "to the developer."),
    H2("4.2 Runtime topology with Docker Compose"),
    DIAG([("d", "devops-dev-app-1\nalias app-dev", 1, 0, 1, 1, "good"), ("q", "devops-qa-app-1\nalias app-qa", 2, 0, 1, 1, "good"),
          ("p", "devops-prod-app-1\nalias app-prod", 3, 0, 1, 1, "good"),
          ("prom", "prometheus :9090\nscrape every 10 s", 2, 1, 1, 1, "navy"),
          ("graf", "grafana :3000\ndashboard", 4, 1, 1, 1, "accent"), ("user", "Browser / curl", 0, 1, 1, 1, "actor")],
         [("prom", "d"), ("prom", "q"), ("prom", "p"), ("graf", "prom", "PromQL"), ("user", "d", ":8001")],
         [("docker network: devops-net", 1, 0, 4, 1)], cols=6, rows=2, height=46,
         caption="Figure 6. Three environments and the monitoring stack share one Docker network."),
    H2("4.3 Kubernetes topology"),
    DIAG([("u", "Client\nlocalhost:3008x", 0, 0, 1, 2, "actor"),
          ("svc_d", "Service :30081", 1, 0, 1, 1, "navy"), ("pod_d", "Pod (1 replica)", 2, 0, 1, 1, "good"),
          ("cm_d", "ConfigMap\nDEBUG, flags on", 3, 0, 1, 1, "store"),
          ("svc_p", "Service :30083", 1, 1, 1, 1, "navy"), ("pod_p", "Pods (3 replicas)", 2, 1, 1, 1, "good"),
          ("cm_p", "ConfigMap\nWARNING, flags off", 3, 1, 1, 1, "store"), ("sec", "Secret\nSECRET_KEY", 4, 1, 1, 1, "bad")],
         [("u", "svc_d"), ("u", "svc_p"), ("svc_d", "pod_d"), ("svc_p", "pod_p"), ("cm_d", "pod_d", None, "dashed"),
          ("cm_p", "pod_p", None, "dashed"), ("sec", "cm_p", None, "dashed")],
         [("namespace devops-dev", 1, 0, 3, 0), ("namespace devops-prod", 1, 1, 4, 1)], cols=6, rows=2, height=50,
         caption="Figure 7. One base, different overlays per namespace (qa = 2 replicas, NodePort 30082)."),
    H2("4.4 Folder structure"),
    CODE("""devops-labs/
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
    ├── VERSION  .gitignore  .gitattributes""", "folder structure"),

    # =====================================================================================
    H1("5. Step-by-step hands-on implementation"),
    P("Create the following files in `C:\\Sunil\\devops-labs\\02-devops-poc`. Save scripts, YAML and Dockerfiles with "
      "LF line endings."),
    H2("5.1 Application: configuration, logging and metrics"),
    P("`config.py` reads every setting from environment variables, converts types and validates them. In prod it "
      "requires a real `SECRET_KEY` and forbids the debug endpoints."),
    FILE(POC, "app/config.py"),
    P("`logging_config.py` writes one JSON object per log line to stdout, the format log platforms (Loki, ELK, "
      "Splunk) index best."),
    FILE(POC, "app/logging_config.py"),
    FILE(POC, "app/metrics.py"),
    H3("The API"),
    P("Hooks around every request measure the duration, count the request, log it with a request ID and return that "
      "ID in the `X-Request-ID` header. Failure-simulation endpoints exist only when `ENABLE_DEBUG_ENDPOINTS=true`."),
    FILE(POC, "app/app.py"),
    H3("Tests and dependencies"),
    FILE(POC, "app/tests/test_config.py"),
    FILE(POC, "app/tests/test_app.py"),
    FILE(POC, "app/pytest.ini"),
    FILE(POC, "app/requirements.txt"),
    FILE(POC, "app/requirements-dev.txt"),
    H3("Container image"),
    P("Stage `test` runs flake8 and pytest; if either fails, no image is built. The runtime uses **one gunicorn "
      "worker with threads** because `prometheus_client` keeps metrics in process memory."),
    FILE(POC, "app/Dockerfile"),
    FILE(POC, "app/.dockerignore"),
    H2("5.2 Environments and Compose"),
    FILE(POC, "environments/dev.env.example"),
    FILE(POC, "environments/qa.env.example"),
    FILE(POC, "environments/prod.env.example"),
    P("One Compose file serves all environments. `--env-file` fills the `${...}` placeholders, `env_file:` injects "
      "variables into the container, and `-p devops-<env>` keeps the projects apart."),
    FILE(POC, "docker-compose.yml"),
    FILE(POC, "VERSION"),
    H2("5.3 Automation scripts"),
    P("`build.sh` builds **one** image per commit with three tags; `deploy.sh` runs a given tag in an environment and "
      "smoke-tests it; `status.sh` shows what runs where."),
    FILE(POC, "scripts/build.sh"),
    FILE(POC, "scripts/deploy.sh"),
    FILE(POC, "scripts/smoke_test.sh"),
    FILE(POC, "scripts/status.sh"),
    H3("Local CI and the pre-push gate"),
    P("`ci.sh` performs the same checks a CI server would; `install-git-hooks.sh` makes Git run it before every push "
      "and rejects the push if it fails, the local equivalent of a required status check."),
    FILE(POC, "scripts/ci.sh"),
    FILE(POC, "scripts/install-git-hooks.sh"),
    H2("5.4 Infrastructure as code"),
    FILE(POC, "infra/terraform/main.tf"),
    FILE(POC, "infra/terraform/variables.tf"),
    FILE(POC, "infra/terraform/outputs.tf"),
    FILE(POC, "infra/terraform/terraform.tfvars.example"),
    H2("5.5 Monitoring"),
    FILE(POC, "monitoring/docker-compose.monitoring.yml"),
    FILE(POC, "monitoring/prometheus/prometheus.yml"),
    FILE(POC, "monitoring/prometheus/alert-rules.yml"),
    FILE(POC, "monitoring/grafana/provisioning/datasources/prometheus.yml"),
    FILE(POC, "monitoring/grafana/provisioning/dashboards/dashboards.yml"),
    P("The dashboard is provisioned from JSON, so it exists as soon as Grafana starts (dashboards as code):"),
    FILE(POC, "monitoring/grafana/dashboards/devops-poc-app.json"),
    FILE(POC, "monitoring/.env.example"),
    FILE(POC, "monitoring/generate_traffic.sh"),
    H2("5.6 Kubernetes manifests"),
    P("The **base** holds what every environment shares; each **overlay** sets the namespace, replica count, NodePort "
      "and configuration values with small JSON patches."),
    FILE(POC, "k8s/base/kustomization.yaml"),
    FILE(POC, "k8s/base/deployment.yaml"),
    FILE(POC, "k8s/base/service.yaml"),
    FILE(POC, "k8s/base/configmap.yaml"),
    FILE(POC, "k8s/overlays/dev/kustomization.yaml"),
    FILE(POC, "k8s/overlays/dev/namespace.yaml"),
    FILE(POC, "k8s/overlays/qa/kustomization.yaml"),
    FILE(POC, "k8s/overlays/qa/namespace.yaml"),
    FILE(POC, "k8s/overlays/prod/kustomization.yaml"),
    FILE(POC, "k8s/overlays/prod/namespace.yaml"),
    H2("5.7 Repository files"),
    FILE(POC, ".gitignore"),
    FILE(POC, ".gitattributes"),
    H3("Optional: files for a hosted Git service"),
    P("These two files do nothing locally. They show how the same CI would run on GitHub Actions and how a pull "
      "request template guides reviews. Keep them for reference or skip them."),
    FILE(POC, ".github/workflows/ci.yml"),
    FILE(POC, ".github/pull_request_template.md"),
    CHECK("`find . -type f | sort` lists 48 files and matches section 4.4."),

    # =====================================================================================
    H1("6. Execution and validation"),
    P("All commands run in Git Bash from `C:\\Sunil\\devops-labs\\02-devops-poc` unless noted."),
    H2("6.1 Git workflow with a local remote and a CI gate"),
    H3("Step 1: create the local Git server and the first commit"),
    CODE("""git init -b main
git add -A
git commit -m "feat: initial DevOps POC"

git init --bare --initial-branch=main ../git-server/devops-poc.git   # the "remote" (an empty GitHub repo)
git remote add origin ../git-server/devops-poc.git
bash scripts/install-git-hooks.sh                  # pre-push -> scripts/ci.sh
git push -u origin main"""),
    CODE("""Installed .git/hooks/pre-push -> scripts/ci.sh
pre-push: running local CI (scripts/ci.sh) ...
pre-push: CI PASSED - pushing
 * [new branch]      main -> main""", "expected output"),
    H3("Step 2: a feature branch that breaks a test is rejected"),
    CODE("""git switch -c feature/break-greeting
sed -i 's/"Task Tracker API"/"Broken"/' app/app.py
git commit -am "feat: change greeting"
git push origin feature/break-greeting"""),
    CODE("""pre-push: running local CI (scripts/ci.sh) ...
pre-push: CI FAILED - push blocked. Last lines of .git/last-ci.log:
FAILED tests/test_app.py::test_index - AssertionError: assert 'Broken' == 'Ta...
1 failed, 16 passed in 0.25s
error: failed to push some refs to '../git-server/devops-poc.git'""", "expected output (recorded while validating)"),
    CODE("""git ls-remote origin              # only refs/heads/main exists on the server
git switch main
git branch -D feature/break-greeting"""),
    H3("Step 3: a proper feature branch, review and merge"),
    CODE("""git switch -c feature/more-tasks
sed -i 's/^MAX_TASKS=1000/MAX_TASKS=2000/' environments/dev.env.example
git commit -am "feat: allow 2000 tasks in dev"
git push -u origin feature/more-tasks          # CI runs and passes
git diff main...feature/more-tasks             # "review" the change
git switch main
git merge --no-ff feature/more-tasks -m "merge: feature/more-tasks"
git push origin main
git branch -d feature/more-tasks && git push origin --delete feature/more-tasks
git log --oneline --graph -5"""),
    H3("Step 4: resolve a merge conflict"),
    CODE("""git switch -c practice/a && sed -i 's/^MAX_TASKS=500/MAX_TASKS=600/' environments/qa.env.example \\
  && git commit -qam "chore: a"
git switch main && git switch -c practice/b \\
  && sed -i 's/^MAX_TASKS=500/MAX_TASKS=700/' environments/qa.env.example && git commit -qam "chore: b"
git merge practice/a          # CONFLICT (content): Merge conflict in environments/qa.env.example"""),
    P("Open the file: Git shows both versions between `<<<<<<<`, `=======` and `>>>>>>>`. Keep one line, delete the "
      "markers, then `git add environments/qa.env.example && git commit -m \"merge: resolve conflict\"`. Finally "
      "`git switch main && git branch -D practice/a practice/b`."),
    H3("Step 5: release tag and safe undo"),
    CODE("""git tag -a v1.0.0 -m "First release" && git push origin v1.0.0
git revert --no-edit HEAD        # undo the last commit with a NEW commit (safe when pushed)
git revert --no-edit HEAD        # ...and undo the undo
git log --oneline -4"""),
    CHECK("The broken branch never reached the server; a reviewed branch was merged with a merge commit; you resolved "
          "a conflict; `git ls-remote --tags origin` shows `v1.0.0`."),
    H2("6.2 Build once, deploy many"),
    CODE("""bash scripts/build.sh
bash scripts/deploy.sh dev
bash scripts/deploy.sh qa
bash scripts/status.sh
docker ps --format '{{.Names}}  {{.Image}}'"""),
    CODE("""==> Built devops-poc-app:1.0.0-84142bd
==> Smoke testing http://localhost:8001
  PASS  /health -> 200
  PASS  /ready -> 200
  PASS  /api/tasks -> 200
  PASS  /metrics -> 200
{"environment":"dev","hostname":"09f5b31ab88d","message":"Welcome to the NEW Task Tracker!","version":"1.0.0"}
==> Smoke test PASSED""", "expected output (sha and ids differ)"),
    CHECK("`docker ps` shows the **same** image tag for `devops-dev-app-1` and `devops-qa-app-1`: one build, two "
          "deployments."),
    H2("6.3 Environments, configuration and secrets"),
    CODE("""RETRIES=8 bash scripts/deploy.sh prod      # EXPECTED to fail
docker logs devops-prod-app-1 2>&1 | grep ConfigError
docker ps --filter name=devops-prod --format '{{.Status}}'      # Restarting"""),
    CODE("""config.ConfigError: Invalid configuration: SECRET_KEY must be set to a real value (>= 16 chars) in prod""",
         "expected output"),
    CODE("""KEY=$(python -c "import secrets; print(secrets.token_hex(32))")  # or: openssl rand -hex 32
sed -i "s/^SECRET_KEY=.*/SECRET_KEY=$KEY/" environments/prod.env
bash scripts/deploy.sh prod
bash scripts/status.sh
curl -s localhost:8003/api/config ; echo                  # "secret_key_set": true, value never shown
curl -s -o /dev/null -w "%{http_code}\\n" localhost:8003/api/simulate/error   # 404 in prod
curl -s -o /dev/null -w "%{http_code}\\n" localhost:8001/api/simulate/error   # 500 in dev"""),
    CODE("""dev   :8001  {"environment":"dev", ... "message":"Welcome to the NEW Task Tracker!", ...}
qa    :8002  {"environment":"qa",  ... "message":"Welcome to the NEW Task Tracker!", ...}
prod  :8003  {"environment":"prod", ... "message":"Task Tracker API", ...}""", "expected output of status.sh"),
    H3("Toggle a feature flag in prod without a rebuild"),
    CODE("""sed -i 's/^FEATURE_NEW_GREETING=false/FEATURE_NEW_GREETING=true/' environments/prod.env
bash scripts/deploy.sh prod && curl -s localhost:8003/"""),
    CHECK("Prod refused to start with the placeholder secret, started with a generated one, never exposed it, and "
          "changed behaviour through a flag without a new image. `environments/*.env` are git-ignored "
          "(`git status` does not list them)."),
    H2("6.4 Infrastructure as Code with Terraform"),
    P("Define a shell helper that runs Terraform from its official image, with the project folder and the Docker "
      "socket mounted (`pwd -W` gives the Windows path Docker Desktop understands):"),
    CODE("""cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
tf() { MSYS_NO_PATHCONV=1 docker run --rm -v "$(pwd -W):/w" -w /w \\
        -v /var/run/docker.sock:/var/run/docker.sock hashicorp/terraform:1.9 "$@"; }
tf init
tf fmt -check && tf validate
tf plan"""),
    CODE("""- Installed kreuzwerker/docker v3.9.0 (self-signed, key ID 0DCE698927DAF8EC)
Terraform has been successfully initialized!
Success! The configuration is valid.
Plan: 4 to add, 0 to change, 0 to destroy.""", "expected output"),
    CODE("""tf apply -auto-approve
curl -s localhost:9101/ ; echo
tf plan                                   # No changes. Your infrastructure matches the configuration.
docker rm -f devops-iac-dev-1             # someone "fixes" something by hand -> drift
tf plan                                   # Plan: 1 to add
tf apply -auto-approve                    # desired state restored
tf apply -auto-approve -var replicas=3    # scale through code
tf destroy -auto-approve
cd ../.."""),
    NOTE("While writing this guide the second `plan` first showed `2 to change` because the image's HEALTHCHECK "
         "sets `start_period = 5s` and the Terraform code did not. Declaring it (see `main.tf`) made the plan "
         "idempotent. That is a real example of drift between code and reality."),
    CHECK("The second plan reported **No changes**, the deleted container was recreated, and `destroy` removed the "
          "containers and network (the image stays: `keep_locally = true`)."),
    H2("6.5 Monitoring and logging"),
    CODE("""cp monitoring/.env.example monitoring/.env          # set your own Grafana password
docker compose -f monitoring/docker-compose.monitoring.yml up -d
bash monitoring/generate_traffic.sh http://localhost:8001 120"""),
    B(["Prometheus http://localhost:9090 → **Status → Targets**: `app-dev`, `app-qa`, `app-prod` are **UP**.",
       "Query: `sum by (environment) (rate(http_requests_total[1m]))` and "
       "`histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket{environment=\"dev\"}[1m])))`.",
       "Grafana http://localhost:3000 → Dashboards → *DevOps POC* → *Task Tracker (RED metrics)*; switch the "
       "`environment` variable.",
       "Prometheus → **Alerts**: `HighErrorRate` (dev) fires after about a minute of traffic; stop prod "
       "(`docker stop devops-prod-app-1`) to see `AppDown` fire after 30 s, then start it again."]),
    H3("Trace one request through the logs"),
    CODE("""curl -s -H "X-Request-ID: trace-me-123" localhost:8001/api/simulate/error ; echo
docker logs devops-dev-app-1 2>&1 | grep trace-me-123"""),
    CODE("""{"error":"internal server error","request_id":"trace-me-123"}
{"timestamp": "...", "level": "ERROR", "logger": "devops-poc", "message": "unhandled error",
 "request_id": "trace-me-123", "exception": "Traceback ... ValueError: Simulated failure ..."}
{"timestamp": "...", "level": "INFO", "logger": "devops-poc", "message": "request completed",
 "request_id": "trace-me-123", "method": "GET", "path": "/api/simulate/error", "status": 500, ...}""",
         "expected output (shortened)"),
    CHECK("All three targets were UP, the dashboard showed rate, errors and p95 latency, `HighErrorRate` fired, and "
          "one request was followed through the logs by its ID."),
    H2("6.6 Troubleshooting drills"),
    P("For each drill: break it, observe the symptom, diagnose with logs / health / metrics, fix, verify. Try before "
      "reading the diagnosis."),
    T(["#", "Break it", "Symptom", "Diagnosis and fix"],
      [["1", "`curl -i localhost:8001/api/simulate/error`", "HTTP 500 with a `request_id`",
        "`docker logs devops-dev-app-1 2>&1 | grep <id>` → stack trace points to the code line"],
       ["2", "`time curl \"localhost:8001/api/simulate/slow?seconds=3\"`", "Slow response",
        "Logs: `duration_ms` ≈ 3000 for one endpoint only → code path, not CPU (`docker stats`)"],
       ["3", "`sed -i 's/^LOG_LEVEL=.*/LOG_LEVEL=VERBOSE/' environments/dev.env` + deploy dev",
        "Smoke test fails, container `Restarting`", "`docker logs` → `LOG_LEVEL must be one of ...`; restore `DEBUG`"],
       ["4", "`curl -X POST localhost:8001/api/simulate/not-ready`", "`/health` 200, `/ready` 503",
        "Alive but not ready: Kubernetes would stop routing traffic without restarting; POST again to restore"],
       ["5", "`docker run -d --name squatter -p 8002:80 nginx:alpine` + deploy qa", "`port is already allocated`",
        "`docker ps --filter publish=8002` → `docker rm -f squatter`"],
       ["6", "`docker run --name oom --memory 20m python:3.12-slim python -c \"x=bytearray(100_000_000)\"`",
        "Container exits", "`docker inspect oom --format '{{.State.ExitCode}} {{.State.OOMKilled}}'` → `137 true`"]],
      [0.04, 0.36, 0.2, 0.4]),
    H3("Blameless post-mortem template (write one for drill 3)"),
    CODE("""## Incident: <title>              Date: <yyyy-mm-dd>      Severity: <1-4>
Impact:        who/what was affected and for how long
Timeline:      detection -> mitigation -> resolution (with times)
Root cause:    the technical cause (not a person)
What went well / what did not
Action items:  owner + due date (for example: "validate LOG_LEVEL in CI")"""),
    H3("Clean up sections 6.2–6.6"),
    CODE("""docker compose -f monitoring/docker-compose.monitoring.yml down
for e in dev qa prod; do docker compose -p devops-$e --env-file environments/$e.env down; done
docker rm -f squatter oom 2>/dev/null"""),
    H2("6.7 Kubernetes"),
    WARN("This section was **not executed on a live cluster** while writing the guide (no cluster was available). "
         "The manifests render with `kubectl kustomize` and pass `kubeconform -strict` (12 resources valid). Expect "
         "small differences in output; the troubleshooting table in 7.3 covers the usual first-run problems."),
    H3("Step 0: enable a cluster and check it"),
    P("Docker Desktop → Settings → **Kubernetes** → *Enable Kubernetes* → Apply & restart (first start takes a few "
      "minutes). It creates a one-node cluster whose node can use images you built locally."),
    CODE("""kubectl config use-context docker-desktop
kubectl get nodes -o wide            # docker-desktop   Ready   control-plane"""),
    H3("Step 1: build the image the manifests reference, preview and deploy dev"),
    CODE("""docker build -t devops-poc-app:1.0.0 --build-arg APP_VERSION=1.0.0 app
kubectl kustomize k8s/overlays/dev           # read the rendered YAML
kubectl apply -k k8s/overlays/dev
kubectl get all -n devops-dev
curl -s localhost:30081/ ; echo"""),
    CODE("""NAME                                  READY   STATUS    RESTARTS   AGE
pod/devops-poc-app-7c9d8f6b5d-x2x4k   1/1     Running   0          20s
NAME                     TYPE       CLUSTER-IP     PORT(S)        AGE
service/devops-poc-app   NodePort   10.96.120.15   80:30081/TCP   20s
NAME                             READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/devops-poc-app   1/1     1            1           20s""", "expected output (names differ)"),
    H3("Step 2: inspect, self-healing and scaling"),
    CODE("""kubectl describe pod -n devops-dev -l app=devops-poc-app      # events, probes, image
kubectl logs -n devops-dev -l app=devops-poc-app --tail 5
kubectl exec -n devops-dev deploy/devops-poc-app -- printenv APP_ENV LOG_LEVEL
kubectl delete pod -n devops-dev -l app=devops-poc-app       # self-healing: a new Pod appears
kubectl get pods -n devops-dev
kubectl scale deployment devops-poc-app -n devops-dev --replicas=3
for i in 1 2 3 4 5 6; do curl -s localhost:30081/ | grep -o '"hostname":"[^"]*"'; done"""),
    H3("Step 3: readiness probe in action"),
    CODE("""kubectl port-forward -n devops-dev deploy/devops-poc-app 9999:5000 &   # talks to ONE Pod
sleep 2; curl -s -X POST localhost:9999/api/simulate/not-ready
kubectl get pods -n devops-dev                   # that Pod: READY 0/1, RESTARTS unchanged
kubectl get endpoints -n devops-dev devops-poc-app   # its IP left the Service
curl -s -X POST localhost:9999/api/simulate/not-ready; kill %1"""),
    H3("Step 4: rolling update and rollback"),
    CODE("""docker build -t devops-poc-app:1.1.0 --build-arg APP_VERSION=1.1.0 app
kubectl set image deployment/devops-poc-app app=devops-poc-app:1.1.0 -n devops-dev
kubectl rollout status deployment/devops-poc-app -n devops-dev
curl -s localhost:30081/ ; echo                      # "version":"1.1.0"
kubectl set image deployment/devops-poc-app app=devops-poc-app:9.9.9 -n devops-dev   # does not exist
kubectl get pods -n devops-dev        # new Pod ErrImageNeverPull/ErrImagePull; old Pods keep serving
kubectl rollout undo deployment/devops-poc-app -n devops-dev
kubectl rollout history deployment/devops-poc-app -n devops-dev"""),
    H3("Step 5: qa and prod (Secret required)"),
    CODE("""kubectl apply -k k8s/overlays/qa
kubectl apply -k k8s/overlays/prod
kubectl get pods -n devops-prod                    # CrashLoopBackOff: why?
kubectl logs -n devops-prod -l app=devops-poc-app --tail 3     # ConfigError: SECRET_KEY ...
kubectl create secret generic devops-poc-secrets -n devops-prod \\
  --from-literal=SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
kubectl rollout restart deployment/devops-poc-app -n devops-prod
kubectl get pods -n devops-prod                    # 3/3 Running
curl -s localhost:30083/ ; echo"""),
    NOTE("Secrets are only base64-encoded: `kubectl get secret devops-poc-secrets -n devops-prod -o "
         "jsonpath='{.data.SECRET_KEY}' | base64 -d`. Real clusters add encryption at rest, RBAC and an external "
         "secret store."),
    CODE("""kubectl delete -k k8s/overlays/dev; kubectl delete -k k8s/overlays/qa; kubectl delete -k k8s/overlays/prod""",
         "clean up"),
    H2("6.8 Final validation checklist"),
    T(["#", "Check", "Evidence"],
      [["1", "CI gate", "Broken branch rejected by pre-push; only good refs on the local server"],
       ["2", "Git workflow", "Merge commit, resolved conflict, tag `v1.0.0` on the remote"],
       ["3", "Build once / deploy many", "Same image tag in dev and qa"],
       ["4", "Config & secrets", "Prod fails fast without a secret; flag changes behaviour"],
       ["5", "IaC", "Idempotent plan, drift repaired, destroy clean"],
       ["6", "Observability", "Targets UP, dashboard data, alert fired, request traced"],
       ["7", "Operations", "All six drills diagnosed; one post-mortem written"],
       ["8", "Kubernetes", "Self-healing, scaling, readiness, rollout + undo, prod secret"]], [0.05, 0.3, 0.65]),

    # =====================================================================================
    H1("7. Troubleshooting"),
    H2("7.1 Scripts, Git and Compose"),
    T(["Symptom", "Root cause", "Solution"],
      [["`$'\\r': command not found`", "CRLF line endings", "Save as LF; `.gitattributes` keeps them LF in Git"],
       ["`network devops-net declared as external, but could not be found`", "Network not created yet",
        "`bash scripts/deploy.sh dev` creates it, or `docker network create devops-net`"],
       ["`Image devops-poc-app:<tag> not found`", "Not built yet", "`bash scripts/build.sh`"],
       ["Two environments overwrite each other", "Compose run without `-p`", "Always use `deploy.sh` (it passes `-p`)"],
       ["Push hangs or fails in the hook", "Docker not running; port 8099 busy", "Start Docker; `CI_PORT=8098 git push`"],
       ["`! [rejected] main -> main (fetch first)`", "Remote has commits you don't have", "`git pull`, resolve, push"],
       ["`fatal: '../git-server/devops-poc.git' does not appear to be a git repository`",
        "Bare repo missing / wrong path", "Run from the project folder; create it with `git init --bare` (6.1)"],
       ["Committed to `main` by mistake (not pushed)", "-", "`git switch -c feature/x`, then reset `main` to `origin/main`"]],
      [0.38, 0.27, 0.35]),
    H2("7.2 Terraform and monitoring"),
    T(["Symptom", "Root cause", "Solution"],
      [["`Error pinging Docker server`", "Wrong `docker_host` for how Terraform runs",
        "Container: `unix:///var/run/docker.sock`; local `terraform.exe`: `npipe:////./pipe/docker_engine`"],
       ["`unable to pull image devops-poc-app:1.0.0 ... pull access denied`", "Image not built locally",
        "`bash scripts/build.sh` (tags `1.0.0`), then apply again"],
       ["Every plan shows `~ update in-place`", "Attribute set by the image but not in code (drift)",
        "Declare it in `main.tf` (see the `start_period` note)"],
       ["`Error acquiring the state lock`", "Another run is active or crashed", "Wait; `tf force-unlock <id>` if stuck"],
       ["Prometheus target DOWN `no such host`", "That environment is not running", "Deploy it or ignore it"],
       ["Grafana *No data*", "No traffic yet or wrong time range", "Run `generate_traffic.sh`; last 15 minutes"],
       ["Grafana login fails", "Password set at first start from `monitoring/.env`", "`down -v` resets it (lab only)"]],
      [0.36, 0.3, 0.34]),
    H2("7.3 Kubernetes"),
    T(["Status / error", "Meaning", "Fix"],
      [["`ImagePullBackOff` / `ErrImagePull`", "Node cannot find the image", "Build the exact tag; on kind/minikube load it "
        "into the cluster (`kind load docker-image ...`)"],
       ["`CrashLoopBackOff`", "Container starts and crashes repeatedly", "`kubectl logs <pod> --previous`: usually config"],
       ["`Pending`", "No node has enough CPU/memory", "`kubectl describe pod` → Events"],
       ["`CreateContainerConfigError`", "Referenced ConfigMap/Secret key missing", "Create it or mark `optional: true`"],
       ["`container has runAsNonRoot and image has non-numeric user`", "kubelet cannot verify non-root",
        "`runAsUser: 1000` (already set)"],
       ["`provided port is already allocated`", "NodePort used by another Service", "Change `nodePort` in the overlay"],
       ["`The connection to the server ... was refused`", "Cluster stopped or wrong context",
        "Start Kubernetes; `kubectl config use-context docker-desktop`"],
       ["`READY 0/1`", "Readiness probe failing", "`kubectl describe pod` → probe failures in Events"]],
      [0.34, 0.3, 0.36]),

    # =====================================================================================
    H1("8. Real-world use cases"),
    T(["Practice", "How it appears in real projects"],
      [["Branching + required checks", "GitHub/GitLab protect `main`: merges need a review and a green pipeline, "
        "exactly what the pre-push gate simulates"],
       ["Build once, deploy many", "Container images promoted from dev to prod by tag in Jenkins, GitLab CI, "
        "Azure DevOps or Argo CD"],
       ["Environment configuration", "ConfigMaps / Parameter Store / Key Vault hold per-environment values; images "
        "stay identical"],
       ["Fail-fast config + feature flags", "Services refuse bad config at startup; flags (LaunchDarkly, Unleash) "
        "enable gradual rollouts and instant kill switches"],
       ["Infrastructure as Code", "Terraform provisions VPCs, Kubernetes clusters, databases; changes are reviewed "
        "as pull requests and applied by pipelines"],
       ["Observability", "Prometheus + Grafana (or Datadog, CloudWatch) dashboards per service; alerts page the "
        "on-call engineer; logs searched by request ID"],
       ["Incident management", "On-call rotations, runbooks, blameless post-mortems with action items"],
       ["Kubernetes", "EKS, AKS, GKE and OpenShift run most microservice platforms with the same objects you used"]],
      [0.28, 0.72]),

    # =====================================================================================
    H1("9. Learning outcomes"),
    B(["You can explain DevOps, its lifecycle, CALMS and the DORA metrics with concrete examples from this POC.",
       "You can run a team Git workflow: branches, merges, conflicts, tags, revert vs reset, remotes.",
       "You can build a CI gate and explain CI, continuous delivery and continuous deployment.",
       "You can promote one immutable image through dev, QA and prod and explain why that matters.",
       "You can separate code, configuration and secrets and design fail-fast configuration.",
       "You can manage infrastructure with Terraform and explain state, idempotency and drift.",
       "You can instrument a service (RED metrics, JSON logs, request IDs), build dashboards and alert rules.",
       "You can troubleshoot methodically and write a blameless post-mortem.",
       "You can deploy to Kubernetes and explain Pods, ReplicaSets, Deployments, Services, probes, rolling updates, "
       "rollback, ConfigMaps and Secrets."]),
    H2("9.1 Interview questions this POC prepares you for"),
    B(["**What is DevOps?** Culture + practices + tools that unite development and operations for fast, reliable "
       "delivery through automation, shared ownership and measurement.",
       "**CI vs continuous delivery vs continuous deployment?** Build+test every change / always releasable / "
       "automatically released.",
       "**Merge vs rebase, reset vs revert?** See section 2.3; never rewrite shared history.",
       "**Why build once, deploy many?** The tested artifact is exactly what runs in production.",
       "**Where do secrets go?** Never in Git or images: secret stores, Kubernetes Secrets (plus encryption/RBAC).",
       "**What is Terraform state and drift?** The mapping of code to real resources; differences caused by "
       "changes outside Terraform, shown by `plan`.",
       "**Metrics vs logs vs traces; RED method?** Section 2.7.",
       "**The app is slow, what do you do?** Scope it, check recent changes, metrics (p95, saturation), logs; "
       "mitigate (rollback/scale), then fix the root cause.",
       "**Liveness vs readiness?** Restart the container vs remove it from the Service.",
       "**Pod vs ReplicaSet vs Deployment; Service types?** Section 2.8.",
       "**Zero-downtime deployment in Kubernetes?** RollingUpdate with readiness probes and `maxUnavailable: 0`; "
       "`rollout status`; `rollout undo`."]),
    CHECK("**Done when:** every row of the checklist in 6.8 is ticked (row 8 requires a local cluster). Continue with "
          "POC 3 (Jenkins and Git integration)."),
]
