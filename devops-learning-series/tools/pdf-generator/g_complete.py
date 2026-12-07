from guide_render import *
from nav_config import GH, GH_REPO, GH_TREE, GH_BLOB, GUIDES, RUNBOOKS, POCS, START_HERE

MASTER = "00-Complete-Implementation-Guide.pdf"

KICKER = "DEVOPS LEARNING SERIES · COMPLETE IMPLEMENTATION GUIDE"
TITLE = "Complete implementation guide · from clone to CI/CD"
SUBTITLE = ("One beginner-friendly walkthrough of the whole series: what each repository folder "
            "implements, exact local setup, the step sequence for every POC, how the pieces connect, "
            "how to validate, and where every guide and runbook lives.")
META = [
    ("Repository", f"[{GH}]({GH}) (private monorepo)"),
    ("Who this is for", "Someone cloning for the first time who wants to reproduce every hands-on POC locally"),
    ("Lab workspace", "`C:\\Sunil\\devops-labs\\` — copy each POC here; do **not** `git init` inside the monorepo for labs"),
    ("Companion index", f"[{START_HERE}]({START_HERE}) — short learning-path map"),
    ("Cost / mode", "Fully local · free tools · no cloud required for the default path"),
]
HEADER = "Complete implementation · Master guide"
FOOTER = "devops-learning-series · complete guide"
RELATED = {
    "doc_type": "Master",
    "poc_num": 0,
    "poc_folder": "",
    "pair": ("Short index", START_HERE, f"{GH_BLOB}/docs/{START_HERE}"),
    "prev": None,
    "next": ("Start POC 1 Guide", f"guides/{GUIDES[1]}", f"{GH_BLOB}/docs/guides/{GUIDES[1]}"),
    "start_here": ("Series index", START_HERE, f"{GH_BLOB}/docs/{START_HERE}"),
    "code": ("Monorepo root", "../", GH),
}

BLOCKS = [
    H1("1. How to use this document"),
    P("This guide is the **single entry point** for reproducing the DevOps Learning Series. "
      "The monorepo already contains four POC folders and eight deep-dive Markdown docs (four Guides + four Runbooks). "
      "Use this master guide for the big picture and the ordered checklist; open the linked Guide/Runbook "
      "when you need theory detail or screen-by-screen commands."),
    N(["Read **section 2** and install prerequisites once.",
       "Clone the monorepo (section 3), then **copy** each POC into `C:\\Sunil\\devops-labs` before working.",
       "Complete POCs **1 → 2 → 3 → 4** in order. POC 4 needs Jenkins from POC 3 still running.",
       "For each POC: skim purpose here → open the **Guide** for theory → follow the **Runbook** for commands → "
       "run the validation checklist.",
       "If something fails, jump to **section 9 Troubleshooting**."]),
    NOTE("Archived standalone repos (`docker-hands-on-poc`, etc.) are read-only history. "
         f"**All current work lives in** [{GH}]({GH})."),

    H1("2. Prerequisites and one-time local setup"),
    H2("2.1 Software to install"),
    T(["Tool", "Why", "Check"],
      [["Windows 10/11", "Target OS for these labs", "—"],
       ["Docker Desktop (WSL 2)", "Containers, Compose, local registry, Jenkins image",
        "`docker version` shows Client **and** Server"],
       ["Git for Windows / Git Bash", "All lab shells; LF line endings for scripts", "`git --version`"],
       ["Python 3.12+ (optional)", "Run unit tests without Docker", "`python --version`"]],
      [0.28, 0.42, 0.3]),
    B(["Start **Docker Desktop** and wait until the engine is running before any lab.",
       "In **every** Git Bash session, stop path mangling:",
       "`export MSYS_NO_PATHCONV=1`",
       "Keep this export in your session (or add it to `~/.bashrc`)."]),
    H2("2.2 Ports you will use"),
    T(["Port", "Service"],
      [["5000", "POC 1 single-container app (also used later by local registry — stop one before the other)"],
       ["8080", "POC 1 Compose nginx **or** POC 3/4 Jenkins (not both at once)"],
       ["8001 / 8002 / 8003", "POC 2 app in dev / qa / prod"],
       ["5001", "POC 3 Jenkins-deployed demo app"],
       ["5000", "POC 4 local Docker registry (`localhost:5000`)"],
       ["8000", "POC 4 pipeline-deployed app"],
       ["9090 / 3000", "POC 2 Prometheus / Grafana"],
       ["9091", "POC 4 optional Prometheus"]], [0.22, 0.78]),
    WARN("Port clashes are the most common beginner failure. Before POC 3, stop the POC 1 Compose stack "
         "(`docker compose down`). Before POC 4 registry on `:5000`, stop any POC 1 app still bound to `:5000`."),

    H1("3. Clone the monorepo and prepare lab folders"),
    CODE(f"""# PowerShell or Git Bash
git clone {GH_REPO}.git
cd devops-cloud-labs/devops-learning-series

# Create lab root once
mkdir -p /c/Sunil/devops-labs   # Git Bash
# mkdir C:\\Sunil\\devops-labs   # PowerShell"""),
    P(f"Browse the code on GitHub: {alink('devops-learning-series', GH)}. "
      f"Root README: {alink('README.md', GH_BLOB + '/README.md')}."),
    CHECK("You can open `docs/` and see this master guide plus `guides/` and `runbooks/`."),

    H1("4. How everything works together"),
    DIAG([("clone", "Monorepo\n(source of truth)", 0, 0, 1, 1, "store"),
          ("lab", "devops-labs\ncopies", 1, 0, 1, 1, "box"),
          ("d", "1 Docker", 2, 0, 1, 1, "accent"),
          ("v", "2 DevOps", 3, 0, 1, 1, "box"),
          ("j", "3 Jenkins", 4, 0, 1, 1, "navy"),
          ("c", "4 CI/CD", 5, 0, 1, 1, "good")],
         [("clone", "lab"), ("lab", "d"), ("d", "v"), ("v", "j"), ("j", "c")],
         [], cols=6, rows=1, height=36,
         caption="Clone once → copy each POC to devops-labs → complete in order."),
    B(["**Monorepo** = Markdown docs + validated code (+ optional `tools/pdf-generator`). Pull updates from GitHub here.",
       "**Lab copy** = where you `git init`, create bare remotes, and run deploys (avoids nesting remotes inside the monorepo).",
       "**POC 3 Jenkins** stays up and becomes the CI engine for **POC 4**.",
       "**Local Git server** (`../git-server/*.git` + post-receive hook) is the free local stand-in for GitHub webhooks."]),

    H1("5. Document map (guides, runbooks, modules)"),
    P(f"Full hub on GitHub: {alink('docs/README.md', GH_BLOB + '/docs/README.md')} — lists every guide, runbook, and every "
      f"Markdown module. Browse notes under {alink('docs/modules/', GH_TREE + '/docs/modules')} "
      "(same content as each POC’s `docs/` folder, gathered in one place)."),
    T(["POC", "Code folder", "Guide (theory)", "Runbook (do it)", "Markdown modules"],
      [["1 Docker",
        alink(POCS[1], f"{GH_TREE}/{POCS[1]}"),
        alink(GUIDES[1], f"guides/{GUIDES[1]}"),
        alink(RUNBOOKS[1], f"runbooks/{RUNBOOKS[1]}"),
        alink("01-docker/", f"{GH_TREE}/docs/modules/01-docker")],
       ["2 DevOps",
        alink(POCS[2], f"{GH_TREE}/{POCS[2]}"),
        alink(GUIDES[2], f"guides/{GUIDES[2]}"),
        alink(RUNBOOKS[2], f"runbooks/{RUNBOOKS[2]}"),
        alink("02-devops/", f"{GH_TREE}/docs/modules/02-devops")],
       ["3 Jenkins",
        alink(POCS[3], f"{GH_TREE}/{POCS[3]}"),
        alink(GUIDES[3], f"guides/{GUIDES[3]}"),
        alink(RUNBOOKS[3], f"runbooks/{RUNBOOKS[3]}"),
        alink("03-jenkins/", f"{GH_TREE}/docs/modules/03-jenkins")],
       ["4 CI/CD",
        alink(POCS[4], f"{GH_TREE}/{POCS[4]}"),
        alink(GUIDES[4], f"guides/{GUIDES[4]}"),
        alink(RUNBOOKS[4], f"runbooks/{RUNBOOKS[4]}"),
        alink("04-cicd/", f"{GH_TREE}/docs/modules/04-cicd")]],
      [0.12, 0.2, 0.24, 0.24, 0.2]),
    P(f"Short index: {alink(START_HERE, START_HERE)}. "
      f"Example — the POC 4 notes you saw in the archived repo "
      f"(`00-requirements.md` … `08-github-actions-and-secrets.md`) are here: "
      f"{alink('docs/modules/04-cicd/', GH_TREE + '/docs/modules/04-cicd')}."),

    # ---------- POC 1 ----------
    H1("6. POC 1 · Docker — what was implemented"),
    P(f"Folder: {alink(POCS[1], GH_TREE + '/' + POCS[1])}. "
      f"Guide: {alink(GUIDES[1], 'guides/' + GUIDES[1])}. "
      f"Runbook: {alink(RUNBOOKS[1], 'runbooks/' + RUNBOOKS[1])}."),
    H2("6.1 Purpose"),
    P("Teach Docker from first principles: images vs containers, layers, volumes, networks, Compose, "
      "registries, multi-stage builds, and a deploy script with health check + automatic rollback."),
    H2("6.2 What you build"),
    B([f"Flask API — {alink('app/app.py', GH_BLOB + '/' + POCS[1] + '/app/app.py')}",
       f"Dockerfiles basic / optimized / multi-stage — {alink('app/', GH_TREE + '/' + POCS[1] + '/app')}",
       f"Compose stack nginx + app replicas + Redis — {alink('compose/', GH_TREE + '/' + POCS[1] + '/compose')}",
       f"Deploy + rollback — {alink('scripts/deploy.sh', GH_BLOB + '/' + POCS[1] + '/scripts/deploy.sh')}",
       f"Eight labs — {alink('labs/', GH_TREE + '/' + POCS[1] + '/labs')}"]),
    H2("6.3 Step sequence"),
    N(["Copy folder to `C:\\Sunil\\devops-labs\\01-docker-poc`.",
       "Verify Docker: `docker version`, run `hello-world`.",
       "Build `Dockerfile.basic` then optimized image; compare sizes.",
       "Run on `:5000`, exercise lifecycle, volumes, networks.",
       "Bring up Compose (`:8080`), scale, tear down.",
       "Tag/push to a local registry (optional Docker Hub Part B).",
       "Multi-stage build; `bash scripts/deploy.sh docker-poc:1.0`; simulate bad image and confirm rollback."]),
    H2("6.4 Local setup commands"),
    CODE("""export MSYS_NO_PATHCONV=1
cp -r /c/Sunil/my_github/devops-learning-series/01-docker-poc /c/Sunil/devops-labs/
cd /c/Sunil/devops-labs/01-docker-poc

docker build -t docker-poc:1.0 app
bash scripts/deploy.sh docker-poc:1.0
# wait until healthy, then:
curl.exe http://localhost:5000/

cd compose && docker compose up -d --build
curl.exe http://localhost:8080/visits
docker compose down -v"""),
    H2("6.5 Validation"),
    CHECK("`docker inspect` shows **healthy**. Bad tag (`alpine` retagged) fails health and **rolls back**. "
          "Compose `/visits` increments."),

    # ---------- POC 2 ----------
    H1("7. POC 2 · DevOps practices — what was implemented"),
    P(f"Folder: {alink(POCS[2], GH_TREE + '/' + POCS[2])}. "
      f"Guide: {alink(GUIDES[2], 'guides/' + GUIDES[2])}. "
      f"Runbook: {alink(RUNBOOKS[2], 'runbooks/' + RUNBOOKS[2])}."),
    H2("7.1 Purpose"),
    P("Practice the DevOps loop locally: Git with a bare remote, a pre-push CI gate, build-once/deploy-many "
      "across dev/qa/prod, secrets, Terraform, Prometheus/Grafana, troubleshooting drills, and Kubernetes manifests."),
    H2("7.2 What you build"),
    B([f"Task Tracker API + config/metrics — {alink('app/', GH_TREE + '/' + POCS[2] + '/app')}",
       f"`scripts/ci.sh` + install-git-hooks — {alink('scripts/', GH_TREE + '/' + POCS[2] + '/scripts')}",
       f"Environments — {alink('environments/', GH_TREE + '/' + POCS[2] + '/environments')}",
       f"Terraform — {alink('infra/terraform/', GH_TREE + '/' + POCS[2] + '/infra/terraform')}",
       f"Monitoring — {alink('monitoring/', GH_TREE + '/' + POCS[2] + '/monitoring')}",
       f"Kubernetes base + overlays — {alink('k8s/', GH_TREE + '/' + POCS[2] + '/k8s')}"]),
    H2("7.3 Step sequence"),
    N(["Copy to `devops-labs/02-devops-poc` (+ `git-server`).",
       "Init Git, create bare remote, install pre-push hook, push (CI must pass).",
       "Prove a broken test is **blocked** by the hook.",
       "`bash scripts/build.sh` then `deploy.sh` to dev and qa (same image tag).",
       "Prod fails without real secret; set secret; redeploy; toggle feature flag.",
       "Terraform init/plan/apply/drift/destroy via official Terraform image.",
       "Start Prometheus + Grafana; trace a request in JSON logs.",
       "Optional: render/validate Kubernetes with kustomize/kubeconform."]),
    H2("7.4 Local setup commands"),
    CODE("""export MSYS_NO_PATHCONV=1
cp -r /c/Sunil/my_github/devops-learning-series/02-devops-poc /c/Sunil/devops-labs/
mkdir -p /c/Sunil/devops-labs/git-server
cd /c/Sunil/devops-labs/02-devops-poc

bash scripts/build.sh
bash scripts/deploy.sh dev
bash scripts/smoke_test.sh http://localhost:8001
bash scripts/ci.sh
bash scripts/install-git-hooks.sh"""),
    H2("7.5 Validation"),
    CHECK("Smoke test PASSED on `:8001`. Pre-push rejects a failing change. "
          "Terraform plan is empty after apply. `promtool` accepts config/rules when checked in the guide."),

    # ---------- POC 3 ----------
    H1("8. POC 3 · Jenkins + local Git — what was implemented"),
    P(f"Folder: {alink(POCS[3], GH_TREE + '/' + POCS[3])}. "
      f"Guide: {alink(GUIDES[3], 'guides/' + GUIDES[3])}. "
      f"Runbook: {alink(RUNBOOKS[3], 'runbooks/' + RUNBOOKS[3])}."),
    H2("8.1 Purpose"),
    P("Run Jenkins in Docker with plugins as code, connect a **local bare Git repo** whose post-receive hook "
      "notifies Jenkins, and build a six-job Freestyle chain that deploys on every push. "
      "GitHub webhooks are optional Part B."),
    H2("8.2 What you build"),
    B([f"Jenkins image — {alink('jenkins/Dockerfile', GH_BLOB + '/' + POCS[3] + '/jenkins/Dockerfile')}",
       f"Compose — {alink('docker-compose.yml', GH_BLOB + '/' + POCS[3] + '/docker-compose.yml')}",
       f"Local Git helper — {alink('scripts/create-local-repo.sh', GH_BLOB + '/' + POCS[3] + '/scripts/create-local-repo.sh')}",
       f"Six Freestyle scripts — {alink('freestyle-jobs/', GH_TREE + '/' + POCS[3] + '/freestyle-jobs')}",
       f"Declarative Jenkinsfile + pipeline examples — {alink('Jenkinsfile', GH_BLOB + '/' + POCS[3] + '/Jenkinsfile')}"]),
    H2("8.3 Step sequence"),
    N(["Copy to `devops-labs/03-jenkins-poc`. Free ports **8080** and **5001**.",
       "`cp .env.example .env` → `docker compose up -d --build` → unlock Jenkins (plugins: None).",
       "`bash scripts/create-local-repo.sh jenkins-poc` → `git remote add local …` → push.",
       "Create Freestyle jobs 01→06 (Poll SCM empty on 01 only; each triggers the next).",
       "Push a trivial commit; watch 01→06; `curl.exe http://localhost:5001/`.",
       "Optionally create a Pipeline job from `Jenkinsfile`.",
       "**Leave Jenkins running** for POC 4."]),
    H2("8.4 Local setup commands"),
    CODE("""export MSYS_NO_PATHCONV=1
cp -r /c/Sunil/my_github/devops-learning-series/03-jenkins-poc /c/Sunil/devops-labs/
cd /c/Sunil/devops-labs/03-jenkins-poc
cp .env.example .env
docker compose up -d --build
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
# Open http://localhost:8080

git init -b main && git add -A
git -c user.name=lab -c user.email=lab@local commit -m "initial"
bash scripts/create-local-repo.sh jenkins-poc
git remote add local ../git-server/jenkins-poc.git
git push -u local main"""),
    H2("8.5 Validation"),
    CHECK("Push output includes `post-receive: Jenkins notified…`. Job 01 starts with *SCM change*. "
          "After 06: JSON on `:5001` with `Deployed by Jenkins!`."),
    NOTE("If Jenkins checks out the **whole monorepo** instead of a lab copy, set Script Path to "
         "`devops-learning-series/03-jenkins-poc/Jenkinsfile` (learning path prefers the lab copy with Script Path `Jenkinsfile`)."),

    # ---------- POC 4 ----------
    H1("9. POC 4 · End-to-end CI/CD — what was implemented"),
    P(f"Folder: {alink(POCS[4], GH_TREE + '/' + POCS[4])}. "
      f"Guide: {alink(GUIDES[4], 'guides/' + GUIDES[4])}. "
      f"Runbook: {alink(RUNBOOKS[4], 'runbooks/' + RUNBOOKS[4])}."),
    H2("9.1 Purpose"),
    P("Capstone pipeline on **the same Jenkins**: dependencies → build → tests + coverage gate → quality gates → "
      "image → registry → deploy → health → automatic rollback. Prove a bad release rolls back and a manual "
      "`ROLLBACK_TO_TAG` works."),
    H2("9.2 What you build"),
    B([f"12-stage Jenkinsfile — {alink('Jenkinsfile', GH_BLOB + '/' + POCS[4] + '/Jenkinsfile')}",
       f"Local registry compose — {alink('infra/docker-compose.registry.yml', GH_BLOB + '/' + POCS[4] + '/infra/docker-compose.registry.yml')}",
       f"Deploy / health / rollback scripts — {alink('scripts/', GH_TREE + '/' + POCS[4] + '/scripts')}",
       f"Optional K8s manifests — {alink('k8s/', GH_TREE + '/' + POCS[4] + '/k8s')}"]),
    H2("9.3 Step sequence"),
    N(["Confirm Jenkins from POC 3 at http://localhost:8080.",
       "Copy to `devops-labs/04-cicd-poc`; start registry on `:5000`.",
       "Create local Git remote `cicd-poc` (same hook pattern as POC 3).",
       "New Pipeline job → SCM `file:///git/cicd-poc.git` → Script Path `Jenkinsfile` → Build Now.",
       "Push a change; confirm green release on `:8000` and tags in the registry.",
       "Build with `SIMULATE_BAD_RELEASE=true` → build FAILS, traffic stays on previous version.",
       "Build with `ROLLBACK_TO_TAG=<good-tag>` → app serves that tag.",
       "Optional: monitoring compose; optional Kubernetes target."]),
    H2("9.4 Local setup commands"),
    CODE("""export MSYS_NO_PATHCONV=1
cp -r /c/Sunil/my_github/devops-learning-series/04-cicd-poc /c/Sunil/devops-labs/
cd /c/Sunil/devops-labs/04-cicd-poc
cp .env.example .env
docker compose -f infra/docker-compose.registry.yml up -d

git init -b main && git add -A
git -c user.name=lab -c user.email=lab@local commit -m "initial"
bash scripts/create-local-repo.sh cicd-poc
git remote add local ../git-server/cicd-poc.git
git push -u local main

# After the Jenkins job exists:
curl.exe http://localhost:8000/
curl.exe http://localhost:5000/v2/cicd-demo-app/tags/list"""),
    H2("9.5 Validation"),
    CHECK("Console shows coverage ≥ 80 % and quality Valid: 4. Healthy deploy on `:8000`. "
          "Bad release rolls back. Manual rollback tag matches `curl` JSON `version`."),

    H1("10. Full-series validation checklist"),
    T(["#", "Check", "Pass when"],
      [["1", "Docker deploy + rollback", "Healthy app; bad image restores previous"],
       ["2", "DevOps CI gate", "Failing test cannot push; build/deploy/smoke OK"],
       ["3", "Jenkins Freestyle", "Push → 01…06 → `:5001` shows commit"],
       ["4", "CI/CD pipeline", "Green release; auto-rollback; manual tag rollback"]],
      [0.08, 0.42, 0.5]),
    CODE("""# Optional automated suite (from monorepo, Git Bash):
# Stop anything on 8080/5000 first.
bash tools/validate_all.sh /c/Sunil/devops-learning-series/_validate_scratch"""),

    H1("11. Troubleshooting (series-wide)"),
    T(["Symptom", "Likely cause", "Fix"],
      [["`Bind … port is already allocated`", "Compose/Jenkins/registry clash",
        "Identify with `docker ps`; `compose down` or stop the other stack"],
       ["Docker: no Server version", "Desktop not running", "Start Docker Desktop; retry"],
       ["Git Bash rewrites `/git/...` paths", "MSYS path conversion", "`export MSYS_NO_PATHCONV=1`"],
       ["Push: could not reach Jenkins", "Jenkins down", "`docker compose up -d` in POC 3 lab folder"],
       ["Hook notified but job idle", "Poll SCM / wrong URL", "Job 01: Poll SCM empty; URL `file:///git/<name>.git`"],
       ["`permission denied` on docker.sock", "GID mismatch", "Set `DOCKER_GID=0` in `.env` (Docker Desktop), recreate"],
       ["Registry connection refused", "Registry not up", "Start `infra/docker-compose.registry.yml`"],
       ["Health check HTTP 000", "App not reachable from Jenkins", "Confirm host port; scripts use `host.docker.internal`"],
       ["LF/CRLF script failures", "Line endings", "Respect `.gitattributes` (LF for `*.sh`, Dockerfiles, YAML)"]],
      [0.3, 0.28, 0.42]),

    H1("12. Clean up"),
    CODE("""# POC 4
docker rm -f cicd-demo-app 2>/dev/null
docker compose -f /c/Sunil/devops-labs/04-cicd-poc/infra/docker-compose.registry.yml down -v

# POC 3 (when finished with Jenkins)
cd /c/Sunil/devops-labs/03-jenkins-poc && docker compose down -v
docker rm -f jenkins-demo-app 2>/dev/null

# POC 2 / 1
docker compose -p devops-dev down 2>/dev/null
cd /c/Sunil/devops-labs/01-docker-poc/compose && docker compose down -v"""),

    H1("13. What to open next"),
    B([f"Short map: {alink(START_HERE, START_HERE)}",
       f"Begin hands-on: {alink('POC 1 Runbook', 'runbooks/' + RUNBOOKS[1])} "
       f"(theory: {alink('POC 1 Guide', 'guides/' + GUIDES[1])})",
       f"Series README: {alink('README.md', GH_BLOB + '/README.md')}",
       f"Regenerate Markdown docs: {alink('tools/pdf-generator', GH_TREE + '/tools/pdf-generator')} → `python export_md.py`"]),
    CHECK("You can clone the monorepo, copy POC folders to `devops-labs`, and complete POCs 1–4 "
          "using only this guide plus the linked Guides and Runbooks — no external course required."),
]
