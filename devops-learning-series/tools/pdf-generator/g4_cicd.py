from guide_render import *

POC = "04-cicd-poc"
KICKER = "DEVOPS LEARNING SERIES · POC 4 OF 4 · LOCAL HANDS-ON GUIDE"
TITLE = "POC 4 · End-to-end CI/CD pipeline with rollback"
SUBTITLE = ("A git push triggers Jenkins: dependencies, build, tests with a coverage gate, quality checks, "
            "image, registry, deployment, health checks and automatic rollback of bad releases.")
META = [
    ("Working folder", "`C:\\Sunil\\devops-labs\\04-cicd-poc`  (+ `git-server`, Jenkins from POC 3)"),
    ("Prerequisites", "POC 3 completed and its Jenkins running (http://localhost:8080); POCs 1–2 recommended"),
    ("Mode", "Fully local: local Git server, local Jenkins, local registry `localhost:5000`, deployment to the "
             "local Docker host. Kubernetes target and Docker Hub are optional"),
    ("Time", "About 5–6 hours"),
    ("Status", "Written 2026-11-24. The Docker-target pipeline was executed end to end while writing: push-triggered "
               "release, simulated bad release with automatic rollback, manual rollback by tag. The Kubernetes "
               "target was validated only with kubeconform."),
]
HEADER = "Local hands-on guide · POC 4"
FOOTER = "devops-learning-series · End-to-end CI/CD"

BLOCKS = [
    # =====================================================================================
    H1("1. Introduction and objectives"),
    H2("1.1 What this POC is about"),
    P("**CI/CD** turns a code change into a running, verified release without manual steps. **Continuous "
      "integration** builds and tests every change; **continuous delivery/deployment** packages the tested result "
      "and releases it. The pipeline must also protect users: quality gates stop bad code early, and post-deployment "
      "checks with **automatic rollback** stop bad releases."),
    P("This POC is the capstone of the series. It combines the Dockerfile and tagging patterns of POC 1, the "
      "environments, smoke tests and Kubernetes knowledge of POC 2, and the Jenkins + Git integration of POC 3 into "
      "one automated workflow."),
    H2("1.2 The pipeline you will implement"),
    T(["#", "Requirement", "Implementation"],
      [["1", "Source code checkout", "`checkout scm` from the local Git server; tag `<version>-<build>-<sha>`"],
       ["2", "Automated dependency installation", "Python virtual environment with pinned `requirements-dev.txt`"],
       ["3", "Application build", "`compileall` syntax check + versioned `.tar.gz` artifact (archived)"],
       ["4", "Unit testing", "pytest + JUnit report + coverage report; fails below **80 %**"],
       ["5", "Code quality and validation", "Parallel: flake8, bandit (security), hadolint (Dockerfile), "
        "kubeconform (Kubernetes YAML)"],
       ["6", "Docker image creation", "Build args put version, commit and build number into the image"],
       ["7", "Docker image tagging", "`1.0.0-12-a1b2c3d` (immutable), `sha-a1b2c3d`, `latest`"],
       ["8", "Publish to a registry", "Local `registry:2` on `localhost:5000` (default) or Docker Hub (optional)"],
       ["9", "Automated deployment", "Local Docker host on port 8000, or Kubernetes rolling update (optional)"],
       ["10", "Post-deployment health checks", "`/health` polling + smoke tests + running-version verification"],
       ["11", "Deployment failure handling", "`post { failure }` handlers, timeouts, archived diagnostics, clear status"],
       ["12", "Rollback", "Automatic (previous image / `kubectl rollout undo`) and manual (`ROLLBACK_TO_TAG`)"]],
      [0.05, 0.33, 0.62]),
    H2("1.3 Final demonstration"),
    B(["`git push` → all 12 stages green → `curl localhost:8000` shows the new build and commit.",
       "Build with **SIMULATE_BAD_RELEASE**: tests pass, the release deploys, `/health` returns 500, the pipeline "
       "restores the previous version, re-verifies it and fails the build with *ROLLED BACK*: users never see the "
       "broken version for more than ~45 seconds.",
       "Build with **ROLLBACK_TO_TAG**: the build stages are skipped and an older tag is redeployed from the "
       "registry in about a minute."]),
    H2("1.4 Learning objectives"),
    N(["Explain every stage of a production-style CI/CD pipeline and why it exists.",
       "Enforce quality with tests, coverage, linting, security scanning and manifest validation.",
       "Produce immutable, traceable images and publish them to a registry.",
       "Deploy automatically and verify the deployment from outside the application.",
       "Handle deployment failures and roll back automatically and manually.",
       "Explain how Docker, DevOps practices, Jenkins and Git integration fit together end to end."]),

    # =====================================================================================
    H1("2. Theoretical concepts"),
    H2("2.1 CI, continuous delivery and continuous deployment"),
    T(["Practice", "Definition", "Stages here"],
      [["Continuous Integration", "Every change is built and tested automatically", "1–6"],
       ["Continuous Delivery", "Every green build is packaged and can be released at any time", "7–8"],
       ["Continuous Deployment", "Every green build on `main` is released automatically", "9–12"]],
      [0.25, 0.55, 0.2]),
    H2("2.2 Quality gates"),
    P("A **quality gate** is a check whose failure stops the pipeline. Gates are cheapest early: a failing unit test "
      "costs seconds, a bug in production costs hours. This pipeline has five gates before an image is built."),
    T(["Gate", "Tool", "Catches", "Fails when"],
      [["Unit tests + coverage", "pytest, pytest-cov", "Regressions, untested code", "Any failure or coverage < 80 %"],
       ["Lint", "flake8", "Unused imports, undefined names, style", "Any finding"],
       ["Security (SAST)", "bandit", "Insecure patterns (bind to 0.0.0.0, `eval`, weak hashes)", "Medium/high severity"],
       ["Dockerfile lint", "hadolint", "Unpinned base images, missing `--no-cache-dir`, root user", "Any rule violation"],
       ["Manifest validation", "kubeconform `-strict`", "Invalid or misspelled Kubernetes fields", "Schema violation"]],
      [0.2, 0.17, 0.4, 0.23]),
    NOTE("While this POC was being built, the very first pipeline run failed at bandit with "
         "`B104: Possible binding to all interfaces` because the development server was started with "
         "`host=\"0.0.0.0\"`. The fix (default `127.0.0.1`, configurable through `HOST`) is in `app/app.py`. The gate "
         "found a real issue."),
    H2("2.3 Artifacts, tags and registries"),
    P("**Build once, deploy many:** one immutable image per build is published and every deployment references it "
      "by its unique tag. The tag `1.0.0-12-a1b2c3d` contains the semantic version (from `VERSION`), the Jenkins "
      "build number and the git commit. The running app reports the same values at `GET /`, so you can always "
      "answer *which code is running?*. `latest` is convenience only and is never moved to a known-bad build."),
    H2("2.4 Deployment strategies"),
    T(["Strategy", "How", "Downtime", "Here"],
      [["Recreate", "Stop old, start new", "Seconds", "Docker target"],
       ["Rolling update", "Replace Pods gradually; new must be READY first", "None", "Kubernetes target"],
       ["Blue/green", "Two environments, switch traffic", "None, instant switch back", "Theory"],
       ["Canary", "Small share of traffic first, watch metrics", "None", "Theory"]], [0.17, 0.43, 0.2, 0.2]),
    H2("2.5 Health checks, failure handling and rollback"),
    P("Tests prove the code works in the build environment; only a check **after** deployment proves the release "
      "works where users are. The pipeline checks `/health` until it returns 200, runs smoke tests against real "
      "endpoints, and verifies that the running version equals the tag it just deployed. If any check fails, the "
      "failure handler restores the previous version and verifies it."),
    DIAG([("dep", "Deploying", 0, 0, 1, 1, "box"), ("ver", "Verifying\nhealth + smoke + version", 2, 0, 1, 1, "accent"),
          ("ok", "Healthy\nbuild SUCCESS", 4, 0, 1, 1, "good"),
          ("rb", "Rolling back\nprevious image / undo", 2, 1, 1, 1, "bad"),
          ("rbd", "Rolled back\nbuild FAILURE, users OK", 4, 1, 1, 1, "good"),
          ("man", "Manual action\nno previous version", 5, 2, 1, 1, "bad")],
         [("dep", "ver", "started"), ("ver", "ok", "all checks pass"), ("ver", "rb", "any check fails", "fail"),
          ("dep", "rb", "deploy error", "fail"), ("rb", "rbd", "previous healthy"),
          ("rb", "man", "nothing to restore", "fail")],
         [], cols=6, rows=3, height=74,
         caption="Figure 1. States of a deployment and how the pipeline reacts (red dashed = failure path)."),
    T(["Rollback method", "How", "Trade-off"],
      [["Redeploy previous immutable tag (here)", "Same pipeline, older tag", "Simple; needs immutable tags"],
       ["`kubectl rollout undo` (here)", "Kubernetes keeps old ReplicaSets", "Instant; Kubernetes only"],
       ["Feature flag off", "Disable the feature, not the release", "No redeploy; needs flags in code"],
       ["Roll forward", "Quick fix + new release", "When rollback is impossible (e.g. DB migration)"]],
      [0.32, 0.36, 0.32]),

    # =====================================================================================
    H1("3. Prerequisites and environment setup"),
    T(["Resource", "Minimum", "Recommended"],
      [["CPU", "4 cores", "6+ cores"], ["RAM", "8 GB", "16 GB"], ["Disk", "15 GB free", "30 GB free"]],
      [0.3, 0.35, 0.35]),
    T(["Requirement", "Check"],
      [["Jenkins from POC 3 running", "`curl -s -o /dev/null -w '%{http_code}' localhost:8080/login` → `200`"],
       ["Jenkins sees the local Git server", "`docker exec jenkins ls -ld /git`"],
       ["Docker Desktop + Git Bash", "`docker version`, `git --version`"],
       ["Free ports", "5000 (registry), 8000 (app), 9091 (Prometheus, optional), 30090 (Kubernetes, optional)"],
       ["Kubernetes (optional, 6.6)", "Docker Desktop → Settings → Kubernetes → Enable"]], [0.35, 0.65]),
    CODE("""export MSYS_NO_PATHCONV=1           # Git Bash: keep /paths unchanged (see POC 1, 3.4)
mkdir -p /c/Sunil/devops-labs/04-cicd-poc
cd /c/Sunil/devops-labs/04-cicd-poc
mkdir -p app/tests k8s scripts infra monitoring .github/workflows""", "Git Bash"),
    T(["Item", "Cost"],
      [["Jenkins, registry, Docker target", "Free, local"],
       ["Docker Hub (optional, 6.5)", "Free plan; pushed repositories are public unless you change them"],
       ["GitHub Actions workflow (optional, appendix)", "Manual trigger only; free minutes on GitHub"],
       ["Cloud", "Never used"]], [0.45, 0.55]),

    # =====================================================================================
    H1("4. Architecture and workflow"),
    H2("4.1 End-to-end flow"),
    DIAG([("dev", "Developer\ngit push", 0, 0, 1, 1, "actor"),
          ("git", "Local Git\ncicd-poc.git", 1, 0, 1, 1, "store"),
          ("ci", "Jenkins stages 1-6\ndeps · build · tests\nquality gates · image", 2, 0, 2, 1, "navy"),
          ("tag", "7 Tag · 8 Push", 4, 0, 1, 1, "accent"),
          ("reg", "Registry\nlocalhost:5000", 5, 0, 1, 1, "store"),
          ("deploy", "9 Deploy\ndocker | kubernetes", 4, 1, 1, 1, "accent"),
          ("app", "App :8000\nor k8s :30090", 5, 1, 1, 1, "good"),
          ("hc", "10 Health check\nhealth · smoke · version", 2, 1, 2, 1, "box"),
          ("rb", "11-12 Failure handling\nautomatic rollback", 2, 2, 2, 1, "bad"),
          ("prom", "Prometheus\n/metrics", 5, 2, 1, 1, "muted")],
         [("dev", "git"), ("git", "ci"), ("ci", "tag"), ("tag", "reg", "push"),
          ("tag", "deploy"), ("reg", "app", "pull"), ("deploy", "app"), ("deploy", "hc", "verify"),
          ("hc", "rb", "fail", "fail"), ("prom", "app", "scrape", "dashed")],
         [], cols=6, rows=3, height=78,
         caption="Figure 2. One push (the post-receive hook notifies Jenkins), twelve stages, verified deployment "
                 "with automatic rollback."),
    H2("4.2 Where each part runs"),
    DIAG([("jen", "jenkins container\nPython · Docker CLI · kubectl", 0, 0, 2, 1, "navy"),
          ("reg", "local-registry\n:5000", 2, 0, 1, 1, "store"), ("app", "cicd-demo-app\n:8000", 3, 0, 1, 1, "good"),
          ("prom", "prometheus\n:9091 (optional)", 4, 0, 1, 1, "muted"),
          ("k8s", "Kubernetes (optional)\nnamespace cicd-demo", 2, 1, 2, 1, "accent"),
          ("git", "/git (bind mount)\nbare repositories", 0, 1, 2, 1, "store")],
         [("jen", "reg", "push"), ("reg", "app", "pull", "dashed"), ("jen", "k8s", "kubeconfig\ncredential")],
         [("Docker host", 0, 0, 5, 1)], cols=6, rows=2, height=46,
         caption="Figure 3. Jenkins drives the host's Docker daemon; health checks reach apps via host.docker.internal."),
    H2("4.3 Folder structure"),
    CODE("""04-cicd-poc/
├── Jenkinsfile                        # the 12-stage pipeline
├── VERSION                            # semantic version, first part of the image tag
├── app/                               # Inventory API, tests, Dockerfile, setup.cfg (tool configuration)
├── k8s/                               # namespace, configmap, deployment (IMAGE_PLACEHOLDER), service
├── scripts/                           # create-local-repo, deploy_docker, deploy_k8s,
│                                      # rollback_docker, rollback_k8s, health_check
├── infra/docker-compose.registry.yml  # local registry:2
├── monitoring/                        # Prometheus scraping the deployed app
├── .github/workflows/                 # optional GitHub Actions workflow (not used locally)
├── .env.example  .gitignore  .gitattributes""", "folder structure (26 files)"),

    # =====================================================================================
    H1("5. Step-by-step hands-on implementation"),
    H2("5.1 The application"),
    P("An *Inventory* API that reports its build metadata and exposes health, readiness and metrics. "
      "`APP_BROKEN=true` (baked in at build time when you simulate a bad release) makes `/health` and `/ready` fail."),
    FILE(POC, "app/app.py"),
    FILE(POC, "app/tests/test_app.py"),
    P("`setup.cfg` configures flake8, pytest and coverage in one place:"),
    FILE(POC, "app/setup.cfg"),
    FILE(POC, "app/requirements.txt"),
    FILE(POC, "app/requirements-dev.txt"),
    FILE(POC, "app/Dockerfile"),
    FILE(POC, "app/.dockerignore"),
    FILE(POC, "VERSION"),
    H2("5.2 The pipeline"),
    P("Read it together with section 6.3, which explains every stage. Helper functions at the top decide the branch, "
      "whether this build deploys, whether it is a manual rollback, and how to roll back."),
    FILE(POC, "Jenkinsfile"),
    T(["Parameter", "Default", "Effect"],
      [["`DEPLOY_TARGET`", "`docker`", "`docker` (port 8000) or `kubernetes` (NodePort 30090)"],
       ["`REGISTRY`", "`localhost:5000`", "Or `docker.io/<user>` (needs credential `registry-credentials`)"],
       ["`SIMULATE_BAD_RELEASE`", "`false`", "Builds an image whose health check fails"],
       ["`ROLLBACK_TO_TAG`", "empty", "Skip the build and redeploy an existing tag"]], [0.27, 0.2, 0.53]),
    H2("5.3 Deployment, verification and rollback scripts"),
    FILE(POC, "scripts/deploy_docker.sh"),
    FILE(POC, "scripts/rollback_docker.sh"),
    FILE(POC, "scripts/health_check.sh"),
    FILE(POC, "scripts/deploy_k8s.sh"),
    FILE(POC, "scripts/rollback_k8s.sh"),
    P("`create-local-repo.sh` is the same script as in POC 3:"),
    FILE(POC, "scripts/create-local-repo.sh"),
    H2("5.4 Kubernetes manifests"),
    FILE(POC, "k8s/namespace.yaml"),
    FILE(POC, "k8s/configmap.yaml"),
    FILE(POC, "k8s/deployment.yaml"),
    FILE(POC, "k8s/service.yaml"),
    H2("5.5 Registry, monitoring and repository files"),
    FILE(POC, "infra/docker-compose.registry.yml"),
    FILE(POC, "monitoring/docker-compose.monitoring.yml"),
    FILE(POC, "monitoring/prometheus.yml"),
    FILE(POC, ".env.example"),
    FILE(POC, ".gitignore"),
    FILE(POC, ".gitattributes"),

    # =====================================================================================
    H1("6. Execution and validation"),
    H2("6.1 Start the registry and push the project to the local Git server"),
    CODE("""cd /c/Sunil/devops-labs/04-cicd-poc
docker compose -f infra/docker-compose.registry.yml up -d
curl -s localhost:5000/v2/_catalog ; echo                # {"repositories":[]}

git init -b main
git add -A && git commit -m "CI/CD POC: app, Jenkinsfile, scripts, manifests"
bash scripts/create-local-repo.sh cicd-poc
git remote add local ../git-server/cicd-poc.git
git push -u local main"""),
    H2("6.2 Create the Jenkins job"),
    T(["Field", "Value"],
      [["New Item", "`cicd-poc` → **Pipeline**"], ["Definition", "Pipeline script from SCM"],
       ["SCM / Repository URL", "Git · `file:///git/cicd-poc.git`"], ["Branch Specifier", "`*/main`"],
       ["Script Path", "`Jenkinsfile`"]], [0.3, 0.7]),
    P("**Build Now** once. The first build uses the parameter defaults and registers the parameters and triggers; "
      "from then on use **Build with Parameters**, or simply push."),
    CHECK("Build #1 is green and `curl -s localhost:8000/` returns `\"version\":\"1.0.0-1-<sha>\"`."),
    H2("6.3 The twelve stages: what you see and how to verify"),
    T(["#", "Stage", "Console evidence (recorded while validating)", "Verify yourself"],
      [["1", "Checkout", "`Branch main | target docker | registry localhost:5000` · `Image tag 1.0.0-1-869685a`",
        "Build description shows `tag -> docker`"],
       ["2", "Install Dependencies", "`python3 -m venv .venv`, `pip install -q -r requirements-dev.txt`",
        "-"],
       ["3", "Build", "`tar czf dist/cicd-demo-app-1.0.0-1-869685a.tar.gz`", "Build page → Build Artifacts"],
       ["4", "Unit Tests", "`8 passed` · `Required test coverage of 80% reached. Total coverage: 97.92%`",
        "Test Result and Coverage pages"],
       ["5", "Code Quality", "flake8 silent · bandit `No issues identified.` · `Dockerfile OK` · "
        "`4 resources ... Valid: 4`", "Warnings (flake8) report"],
       ["6", "Docker Build", "`docker build --build-arg APP_VERSION=1.0.0-1-869685a ...`",
        "`docker images cicd-demo-app`"],
       ["7", "Docker Tag", "Three tags listed by `docker images localhost:5000/cicd-demo-app`", "-"],
       ["8", "Push Image", "`1.0.0-1-869685a: digest: sha256:... size: 856`",
        "`curl localhost:5000/v2/cicd-demo-app/tags/list`"],
       ["9", "Deploy", "`==> Previous image: <none - first deployment>` · `Container started`",
        "`docker ps --filter name=cicd-demo-app`"],
       ["10", "Health Check", "`attempt 1: 200 OK` · five `PASS` lines · `PASS running version = ...` · `HEALTHY`",
        "`curl localhost:8000/`"],
       ["11", "Failure handling", "Only on failure (6.4)", "-"],
       ["12", "Rollback", "Only on failure or with `ROLLBACK_TO_TAG` (6.4)", "-"]],
      [0.04, 0.17, 0.5, 0.29]),
    H3("Push-triggered release"),
    CODE("""sed -i 's/"Monitor", "quantity": 30/"Monitor", "quantity": 31/' app/app.py
git commit -am "feat: more monitors in stock"
git push                                   # remote: post-receive: Jenkins notified ..."""),
    CODE("""Started by an SCM change
...
[SUCCESS] Deployed localhost:5000/cicd-demo-app:1.0.0-3-f51576e to docker, verified.""",
         "console of the new build (recorded while validating)"),
    CODE("""curl -s localhost:8000/ ; echo
curl -s localhost:8000/api/items/2 ; echo        # quantity 31
curl -s localhost:5000/v2/cicd-demo-app/tags/list ; echo"""),
    CHECK("The build started by itself, all stages are green, the running `git_commit` equals `git rev-parse "
          "--short HEAD`, and the registry lists the new tags."),
    H2("6.4 Failure handling and rollback"),
    H3("Demo A: a bad release is rolled back automatically"),
    P("**Build with Parameters** → tick **SIMULATE_BAD_RELEASE** → Build. The code is fine and every gate passes; the "
      "*release* is broken (`APP_BROKEN=true` baked into the image, like a bad configuration value)."),
    CODE("""==> Previous image: localhost:5000/cicd-demo-app:1.0.0-3-f51576e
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
Finished: FAILURE""", "console output (recorded while validating)"),
    CODE("""curl -s localhost:8000/ ; echo              # still the previous version
curl -s localhost:5000/v2/cicd-demo-app/tags/list ; echo   # bad tag exists, latest NOT moved"""),
    P("Open the failed build → **Build Artifacts** → `.deploy/failed_container.log`: the logs of the broken "
      "container, your starting point for the post-mortem."),
    H3("Demo B: manual rollback by tag"),
    P("Pick an older tag from the tag list, then **Build with Parameters** → `ROLLBACK_TO_TAG = 1.0.0-1-<sha>`."),
    CODE("""Stage "Install Dependencies" skipped due to when conditional
Stage "Build" skipped due to when conditional
Stage "Unit Tests" skipped due to when conditional
...
==> Previous image: localhost:5000/cicd-demo-app:1.0.0-3-f51576e
==> HEALTHY
[SUCCESS] Deployed localhost:5000/cicd-demo-app:1.0.0-1-869685a to docker, verified.""",
         "console output (recorded while validating)"),
    H3("Demo C: first deployment fails (nothing to roll back to)"),
    CODE("""docker rm -f cicd-demo-app         # simulate an empty server
# Jenkins: Build with Parameters -> SIMULATE_BAD_RELEASE"""),
    CODE("""!! No previous image recorded - first deployment, nothing to roll back to.
   Removing the failed container so no broken version keeps running.
Rollback result: nothing-to-restore
[FAILED] Release 1.0.0-6-6767137 failed; rollback status 'nothing-to-restore'.
[FAILED] Manual action required!""", "console output (recorded while validating)"),
    P("Run a normal build (or push) to restore service."),
    H3("Demo D: a quality gate stops the pipeline before deployment"),
    CODE("""sed -i 's/host=os.getenv("HOST", "127.0.0.1")/host="0.0.0.0"/' app/app.py
git commit -am "chore: listen on all interfaces" && git push"""),
    P("The build fails in **Code Quality → Security (bandit)** with `B104: Possible binding to all interfaces`; "
      "stages 6–12 are skipped and the message is *Pipeline failed before deployment - the running app was NOT "
      "changed*. Revert with `git revert --no-edit HEAD && git push`."),
    CHECK("Demo A ended with the previous version serving traffic and an archived log; Demo B skipped the build "
          "stages; Demo C asked for manual action; Demo D never reached deployment."),
    H2("6.5 Optional: publish to Docker Hub"),
    N(["Docker Hub → Account settings → Personal access tokens → *Read & Write* token.",
       "Jenkins → Credentials → Global → Add: *Username with password*, ID `registry-credentials`.",
       "Build with Parameters → `REGISTRY = docker.io/<your-user>`.",
       "Console: `Login Succeeded`, three pushes, `docker logout`. The login is stored in the workspace "
       "(`DOCKER_CONFIG`) and never in `JENKINS_HOME`."]),
    H2("6.6 Optional: deploy to Kubernetes"),
    WARN("Not executed while writing this guide (no cluster was available). The manifests pass kubeconform and the "
         "scripts use standard kubectl commands, but expect to troubleshoot (section 7.2)."),
    N(["Enable Kubernetes in Docker Desktop and wait until `kubectl get nodes` shows `docker-desktop Ready`.",
       "Export a kubeconfig containing only that cluster: `kubectl config use-context docker-desktop` then "
       "`kubectl config view --minify --flatten > docker-desktop.kubeconfig` (git-ignored). Its server address is "
       "`https://kubernetes.docker.internal:6443`, which the POC 3 compose file maps to the Docker host.",
       "Jenkins → Credentials → Global → Add: *Secret file*, ID `kubeconfig`, upload the file; then delete the "
       "local copy.",
       "Check: `docker cp docker-desktop.kubeconfig jenkins:/tmp/kc && docker exec jenkins kubectl --kubeconfig "
       "/tmp/kc get nodes && docker exec jenkins rm /tmp/kc` (before deleting the file).",
       "Build with Parameters → `DEPLOY_TARGET = kubernetes`. Watch with `kubectl get pods -n cicd-demo -w`; "
       "`kubectl rollout history deployment/cicd-demo-app -n cicd-demo` lists each Jenkins build.",
       "With `SIMULATE_BAD_RELEASE`, the new Pod stays `0/1 READY`, old Pods keep serving (`maxUnavailable: 0`), "
       "`rollout status` fails and `rollback_k8s.sh` runs `kubectl rollout undo`."]),
    H2("6.7 Monitoring the deployment"),
    CODE("""docker compose -f monitoring/docker-compose.monitoring.yml up -d
# http://localhost:9091 -> Status -> Targets: host.docker.internal:8000 is UP
for i in $(seq 50); do curl -s localhost:8000/api/items > /dev/null; done
# Graph: sum by (endpoint, status) (rate(inventory_requests_total[1m]))"""),
    P("Run Demo A again while Prometheus is open: the `/health` 500 responses and the recovery after the rollback "
      "are visible in `inventory_requests_total{endpoint=\"/health\"}`."),
    H2("6.8 Final validation checklist and clean-up"),
    T(["#", "Check", "Evidence"],
      [["1", "Push triggers the pipeline", "Build cause *Started by an SCM change*"],
       ["2", "Gates work", "Coverage 97.92 %, bandit clean; Demo D stops at bandit"],
       ["3", "Traceable artifact", "Tag `1.0.0-N-sha` in registry and at `GET /`"],
       ["4", "Deployment verified", "`HEALTHY` and version check `PASS`"],
       ["5", "Automatic rollback", "Demo A: previous version serving, build FAILURE, log archived"],
       ["6", "Manual rollback", "Demo B: build stages skipped, older tag running"],
       ["7", "Monitoring", "Prometheus target UP and request metrics visible"]], [0.05, 0.35, 0.6]),
    CODE("""docker rm -f cicd-demo-app
docker compose -f monitoring/docker-compose.monitoring.yml down
docker compose -f infra/docker-compose.registry.yml down -v       # deletes all pushed images
kubectl delete namespace cicd-demo --ignore-not-found              # only if you used 6.6""", "clean up"),

    # =====================================================================================
    H1("7. Troubleshooting"),
    H2("7.1 Find the failing stage first"),
    P("Build page → Pipeline Overview → first red stage → its log. Then reproduce the same command inside Jenkins "
      "(`docker exec -it jenkins bash`)."),
    T(["Stage", "Symptom", "Root cause", "Solution"],
      [["Checkout", "`Couldn't find any revision to build`", "Branch specifier / empty repo", "`*/main`; push first"],
       ["Checkout", "`file:///git/... does not appear to be a git repository`", "Wrong URL or mount",
        "`docker exec jenkins ls /git`"],
       ["Install", "`Could not find a version that satisfies ...` / SSL errors", "Network or proxy", "Retry; proxy "
        "variables"],
       ["Unit Tests", "`Required test coverage of 80% not reached`", "New code without tests",
        "Add tests (`--cov-report=term-missing`)"],
       ["Code Quality", "`F401`, `B104`, `DL3008`, `... is not expected`", "Finding by flake8 / bandit / hadolint / "
        "kubeconform", "Fix the line; look up the rule ID"],
       ["Any", "`No such DSL method 'recordCoverage'`", "Old Jenkins image", "Rebuild POC 3's image "
        "(`docker compose build --pull && docker compose up -d`)"],
       ["Docker Build", "`permission denied ... docker.sock`", "`DOCKER_GID` wrong", "Fix `.env` in POC 3"],
       ["Push", "`connection refused` to `localhost:5000`", "Registry not running", "Start it (6.1)"],
       ["Push", "`denied` / `unauthorized`", "Docker Hub credential / namespace", "`REGISTRY=docker.io/<you>`; token "
        "with Write"],
       ["Deploy", "`Bind for 0.0.0.0:8000 failed`", "Port taken", "Free it or change `HOST_PORT`"],
       ["Deploy (k8s)", "`Unable to connect to the server`", "kubeconfig / cluster / host mapping",
        "Section 6.6 step 4"],
       ["Health Check", "`HTTP 000` on every attempt", "App unreachable from Jenkins",
        "`docker exec jenkins curl http://host.docker.internal:8000/health`"],
       ["Health Check", "`running version ... != expected`", "Old container still running", "`docker ps`; deploy logs"],
       ["Rollback", "`Rollback result: attempted`", "Rollback script itself failed", "Read the post-stage log; "
        "manual action"],
       ["Any", "`./scripts/...: Permission denied`", "No executable bit (Windows commit)", "Use `bash scripts/...` "
        "(already in the Jenkinsfile)"]],
      [0.13, 0.3, 0.25, 0.32]),
    H2("7.2 Diagnostics cheat-sheet"),
    CODE("""docker ps -a --filter name=cicd-demo-app
docker logs --tail 50 cicd-demo-app
docker inspect cicd-demo-app --format '{{.Config.Image}} {{.State.Health.Status}}'
curl -s localhost:5000/v2/cicd-demo-app/tags/list
kubectl get all -n cicd-demo
kubectl describe pod -n cicd-demo -l app=cicd-demo-app
kubectl rollout history deployment/cicd-demo-app -n cicd-demo"""),

    # =====================================================================================
    H1("8. Real-world use cases"),
    T(["Scenario", "How this pipeline maps to it"],
      [["Microservice delivery", "Each service has this pipeline; `main` releases continuously to a test or "
        "production cluster"],
       ["Regulated environments", "Traceable tags, archived artifacts, test/coverage reports and build history "
        "form the audit trail"],
       ["Security in the pipeline (DevSecOps)", "SAST (bandit), Dockerfile lint, later dependency and image "
        "scanning (pip-audit, Trivy), image signing"],
       ["Safe releases", "Readiness probes, post-deploy verification and automatic rollback keep the change failure "
        "rate and time to restore low (DORA)"],
       ["GitOps", "Instead of `kubectl` in the pipeline, the pipeline commits the new tag to a config repository "
        "and Argo CD / Flux deploy it; rollback becomes `git revert`"],
       ["Multiple registries and clouds", "Same stages with ECR/ACR/GHCR and EKS/AKS/GKE; only credentials and "
        "the registry parameter change"]],
      [0.28, 0.72]),

    # =====================================================================================
    H1("9. Learning outcomes"),
    B(["Explain and demonstrate a complete CI/CD pipeline, stage by stage.",
       "Design quality gates and explain why each belongs before the image build.",
       "Create immutable, traceable artifacts and use a registry as the hand-off between CI and CD.",
       "Deploy automatically and verify releases from outside the application.",
       "Handle failures: automatic rollback, manual rollback by tag, and the *nothing to roll back to* case.",
       "Connect the four POCs: Docker images (1), environments, smoke tests and Kubernetes (2), Jenkins + Git "
       "triggers (3), and the automated release workflow (4)."]),
    H2("9.1 Interview questions this POC prepares you for"),
    B(["**Walk me through your pipeline.** The twelve stages in section 1.2, with gates before the image build and "
       "verification + rollback after deployment.",
       "**Why immutable tags and why not deploy `latest`?** Traceability and reliable rollback.",
       "**Which quality gates, and why in parallel?** Tests + coverage, lint, SAST, Dockerfile lint, manifest "
       "validation; parallel = time of the slowest check.",
       "**How do you detect a failed deployment?** Deploy error, rollout timeout, failing health check or smoke "
       "test, or a version mismatch.",
       "**How does rollback work, and what if there is nothing to roll back to?** Previous image / rollout undo / "
       "manual tag; remove the broken release and alert.",
       "**What makes rollbacks hard in practice?** Database migrations and data written by the new version: use "
       "backward-compatible (expand/contract) migrations and feature flags.",
       "**How are credentials handled?** Jenkins Credentials by ID, scoped `withCredentials`, `--password-stdin`, "
       "per-build `DOCKER_CONFIG`, logout in `finally`.",
       "**Why are hadolint and kubeconform fed through stdin?** The Docker CLI in Jenkins talks to the host daemon, "
       "where the Jenkins workspace path does not exist, so bind mounts would be empty.",
       "**How would you scale this to many services?** Shared library, Organization Folders, ephemeral agents, "
       "central registry, GitOps."]),
    CHECK("**Done when:** every row of the checklist in 6.8 is satisfied. You have completed the series: Docker → "
          "DevOps practices → Jenkins and Git integration → end-to-end CI/CD."),

    # =====================================================================================
    H1("Appendix: optional GitHub Actions workflow"),
    P("Not used in the local setup. It shows the same test → build → push flow on GitHub Actions with credentials from "
      "**GitHub Secrets** (`DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`), and runs only when started manually."),
    FILE(POC, ".github/workflows/publish-dockerhub.yml"),
]
