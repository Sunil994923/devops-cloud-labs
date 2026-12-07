from guide_render import *

POC = "04-cicd-poc"
KICKER = "DEVOPS LEARNING SERIES · POC 4 OF 4 · HANDS-ON RUNBOOK"
TITLE = "POC 4 · End-to-end CI/CD pipeline runbook"
SUBTITLE = ("Reuse Jenkins from POC 3, add a local registry, create a 12-stage Pipeline job, then prove: "
            "push → green release, bad release → automatic rollback, and manual rollback by tag.")
META = [
    ("Machine", "Windows laptop: Docker Desktop + Git Bash + **Jenkins from POC 3** still running on :8080"),
    ("Working folder", "`C:\\Sunil\\devops-labs\\04-cicd-poc` (+ shared `git-server` from POC 3)"),
    ("Companion guide", "[POC-4-Guide-CICD.pdf](../guides/POC-4-Guide-CICD.pdf) — every stage explained"),
    ("Code", "[04-cicd-poc](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/04-cicd-poc)"),
    ("Depends on", "POC 3 Jenkins compose stack — this repo does **not** ship its own Jenkins"),
]
HEADER = "Hands-on runbook · POC 4"
FOOTER = "devops-learning-series · CI/CD runbook"

BLOCKS = [
    H1("Project scope"),
    N(["Jenkins Pipeline (`Jenkinsfile` from SCM) on the POC 3 controller",
       "Local Git bare repo + post-receive → `git/notifyCommit` (same pattern as POC 3)",
       "Local Docker registry on `localhost:5000`",
       "Twelve stages: deps → build → tests + coverage gate → quality gates → image → tag → push → deploy → "
       "health → failure handling → rollback",
       "Deploy target **docker** on `:8000` (Kubernetes optional, not required here)"]),
    DIAG([("dev", "git push", 0, 0, 1, 1, "actor"), ("git", "Local Git\ncicd-poc.git", 1, 0, 1, 1, "store"),
          ("ci", "Jenkins 1–8\nbuild · test · quality · image", 2, 0, 2, 1, "navy"),
          ("reg", "Registry\n:5000", 4, 0, 1, 1, "store"), ("app", "App :8000", 5, 0, 1, 1, "good"),
          ("hc", "Health fail\n→ rollback", 4, 1, 2, 1, "bad")],
         [("dev", "git"), ("git", "ci"), ("ci", "reg"), ("reg", "app"), ("app", "hc", None, "dashed")],
         [], cols=6, rows=2, height=40, caption="Happy path and automatic rollback path."),
    T(["Port", "Used by"],
      [["8080", "Jenkins (from POC 3)"], ["5000", "Local registry"], ["8000", "Deployed CI/CD demo app"],
       ["9091", "Optional Prometheus for this app"]], [0.2, 0.8]),

    H1("Step 1 · Prerequisites"),
    B(["POC 3 Jenkins is up: open http://localhost:8080 and log in",
       "If Jenkins is down: `cd /c/Sunil/devops-labs/03-jenkins-poc && docker compose up -d`",
       "Git Bash with `MSYS_NO_PATHCONV=1`"]),
    CODE("""export MSYS_NO_PATHCONV=1
mkdir -p /c/Sunil/devops-labs/git-server
cp -r /c/Sunil/my_github/devops-learning-series/04-cicd-poc /c/Sunil/devops-labs/
cd /c/Sunil/devops-labs/04-cicd-poc
cp .env.example .env"""),
    NOTE("Preferred learning mode: copy the POC folder to `devops-labs` so Jenkins Script Path stays `Jenkinsfile`. "
         "If Jenkins checks out the whole monorepo, use Script Path `devops-learning-series/04-cicd-poc/Jenkinsfile` and wrap work in "
         "`dir('devops-learning-series/04-cicd-poc')`."),

    H1("Step 2 · Local registry + local Git remote"),
    CODE("""cd /c/Sunil/devops-labs/04-cicd-poc
docker compose -f infra/docker-compose.registry.yml up -d
curl.exe -s http://localhost:5000/v2/_catalog
# Expect: {"repositories":[]}

git init -b main
git add -A
git -c user.name=lab -c user.email=lab@local commit -m "initial"
bash scripts/create-local-repo.sh cicd-poc
git remote add local ../git-server/cicd-poc.git
git push -u local main"""),
    CHECK("Push prints `post-receive: Jenkins notified about file:///git/cicd-poc.git`. Registry answers on `:5000`."),
    NOTE("Same `create-local-repo.sh` pattern as POC 3; only the repo name (`cicd-poc`) changes."),

    H1("Step 3 · Create the Pipeline job in Jenkins"),
    T(["Field", "Value"],
      [["New Item", "Name `cicd-poc` → type **Pipeline** → OK"],
       ["Description", "End-to-end CI/CD: build, test, quality, image, registry, deploy, verify, rollback"],
       ["Definition", "**Pipeline script from SCM**"],
       ["SCM", "Git"],
       ["Repository URL", "`file:///git/cicd-poc.git` (Credentials: none)"],
       ["Branch Specifier", "`*/main`"],
       ["Script Path", "`Jenkinsfile`"],
       ["Lightweight checkout", "leave unchecked (or as default for your Jenkins version)"]], [0.28, 0.72]),
    B(["**Save**, then click **Build Now** once",
       "Build #1 loads the Jenkinsfile, registers parameters, and should go green end-to-end on a clean tree",
       "After #1, the job shows **Build with Parameters**"]),
    T(["Parameter", "Default", "Purpose"],
      [["`DEPLOY_TARGET`", "`docker`", "`docker` (:8000) or `kubernetes` (optional)"],
       ["`REGISTRY`", "`localhost:5000`", "Local registry; Docker Hub only if you change this (Part B)"],
       ["`SIMULATE_BAD_RELEASE`", "`false`", "Build an image whose `/health` fails → auto-rollback"],
       ["`ROLLBACK_TO_TAG`", "(empty)", "Skip build; redeploy an existing tag"]], [0.28, 0.22, 0.5]),

    H1("Step 4 · Push a change: automatic release"),
    CODE("""cd /c/Sunil/devops-labs/04-cicd-poc
echo "# release $(date -Iseconds)" >> VERSION
git add VERSION
git commit -m "chore: trigger release pipeline"
git push local main"""),
    B(["Jenkins should start a new build (*SCM change* / poll after notifyCommit)",
       "Follow **Console Output** or Stage View until all stages succeed",
       "Confirm deployment:"]),
    CODE("""curl.exe http://localhost:8000/
curl.exe http://localhost:8000/health
curl.exe http://localhost:5000/v2/cicd-demo-app/tags/list"""),
    CHECK("JSON on `:8000` includes `version` / `git_commit` matching the push. Registry lists the new tags. "
          "Console shows coverage ≥ 80 % and quality gates Valid: 4."),

    H2("What the 12 stages do (quick map)"),
    T(["#", "Stage", "Pass criteria"],
      [["1", "Checkout", "SCM clone succeeds"],
       ["2", "Install dependencies", "pip install from requirements"],
       ["3", "Build", "Package / prepare artifact"],
       ["4", "Unit tests + coverage", "pytest green; coverage ≥ 80 %"],
       ["5", "Code quality (parallel)", "flake8, bandit, hadolint, kubeconform"],
       ["6–8", "Docker build / tag / push", "Image in `REGISTRY`"],
       ["9", "Deploy", "`scripts/deploy_docker.sh` (or k8s)"],
       ["10", "Health + smoke", "`scripts/health_check.sh` against `:8000`"],
       ["11–12", "Failure handling / rollback", "On health failure: restore previous tag"]],
      [0.08, 0.32, 0.6]),

    H1("Step 5 · Bad release → automatic rollback"),
    B(["In Jenkins: **Build with Parameters**",
       "Tick **SIMULATE_BAD_RELEASE** = true",
       "Leave `ROLLBACK_TO_TAG` empty, `DEPLOY_TARGET=docker`, `REGISTRY=localhost:5000`",
       "Click **Build**"]),
    CODE("""# While it runs, watch Console Output for lines like:
#   [WARNING] Deployment of ... failed
#   ==> ROLLBACK: restoring localhost:5000/cicd-demo-app:<previous>
#   [FAILED] Release ... was ROLLED BACK.

# After the build finishes (expected FAILURE):
curl.exe http://localhost:8000/
# version must still be the previous good tag — not the bad release"""),
    CHECK("Build result is **FAILURE**, but traffic still serves the last healthy version. "
          "`latest` is not left pointing at the broken image."),

    H1("Step 6 · Manual rollback by tag"),
    CODE("""# Read the good tag currently serving (or from a previous green build):
curl.exe -s http://localhost:8000/ | python -c "import sys,json; print(json.load(sys.stdin)['version'])"
# Example: 1.0.0-1-f84e03d"""),
    B(["**Build with Parameters** → set `ROLLBACK_TO_TAG` to that tag (e.g. `1.0.0-1-f84e03d`)",
       "Leave `SIMULATE_BAD_RELEASE` false → **Build**",
       "Pipeline skips the normal build path and redeploys that tag"]),
    CODE("""curl.exe http://localhost:8000/
# Confirm version equals ROLLBACK_TO_TAG"""),
    CHECK("Build **SUCCESS** and the app reports the tag you requested."),

    H1("Step 7 · Optional monitoring"),
    CODE("""cd /c/Sunil/devops-labs/04-cicd-poc
docker compose -f monitoring/docker-compose.monitoring.yml up -d
# Prometheus: http://localhost:9091"""),
    NOTE("Optional. Skip if you only need the pipeline + rollback proofs."),

    H1("Part B (optional) · GitHub / Docker Hub"),
    B(["Point the job SCM at the private GitHub URL + `github-pat` credential",
       "Use GitHub webhook / smee instead of the local post-receive hook",
       "Set `REGISTRY=docker.io/<user>` and configure `registry-credentials`",
       "Not required for the local learning path"]),

    H1("Troubleshooting"),
    T(["Symptom", "Fix"],
      [["Push: `could not reach Jenkins`", "Start POC 3 compose; confirm :8080"],
       ["`connection refused` to `:5000` on Push stage", "Step 2: start `infra/docker-compose.registry.yml`"],
       ["`Permission denied` on scripts", "Call with `bash scripts/...`; ensure LF line endings (`.gitattributes`)"],
       ["Missing DSL `recordCoverage` / publishers", "Rebuild POC 3 Jenkins image (`plugins.txt`)"],
       ["Health check `HTTP 000` from agent", "App must listen on host; Jenkins uses `host.docker.internal`"],
       ["Job never starts after push", "Pipeline job needs pollSCM/githubPush triggers from Jenkinsfile; URL must be "
        "`file:///git/cicd-poc.git`"]], [0.42, 0.58]),

    H1("Clean up"),
    CODE("""# Demo app + registry + optional monitoring (POC 4)
docker rm -f cicd-demo-app 2>/dev/null
docker compose -f /c/Sunil/devops-labs/04-cicd-poc/monitoring/docker-compose.monitoring.yml down 2>/dev/null
docker compose -f /c/Sunil/devops-labs/04-cicd-poc/infra/docker-compose.registry.yml down -v

# When finished with Jenkins entirely (POC 3 + 4):
cd /c/Sunil/devops-labs/03-jenkins-poc && docker compose down -v
docker rm -f jenkins-demo-app 2>/dev/null"""),
    CHECK("**Done when:** (1) a push produces a green release on `:8000`, (2) `SIMULATE_BAD_RELEASE` fails the build "
          "but rolls back automatically, (3) `ROLLBACK_TO_TAG` redeploys a known good version."),
]
