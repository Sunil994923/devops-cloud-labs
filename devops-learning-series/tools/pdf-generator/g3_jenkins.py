from guide_render import *

POC = "03-jenkins-poc"
KICKER = "DEVOPS LEARNING SERIES · POC 3 OF 4 · LOCAL HANDS-ON GUIDE"
TITLE = "POC 3 · Jenkins and Git integration"
SUBTITLE = ("Jenkins as code, a local Git server, and a git push that automatically lints, tests, builds, "
            "deploys and verifies the app. Branch builds, credentials, agents and triggers; GitHub optional.")
META = [
    ("Working folder", "`C:\\Sunil\\devops-labs\\03-jenkins-poc`  (+ `C:\\Sunil\\devops-labs\\git-server`)"),
    ("Prerequisites", "POC 1 (Docker) completed; POC 2 recommended. Docker Desktop and Git Bash"),
    ("Mode", "Fully local by default: a bare Git repository with a post-receive hook replaces GitHub webhooks. "
             "Part B (optional) connects a GitHub repository"),
    ("Time", "About 5–7 hours"),
    ("Status", "Written 2026-11-24. The Jenkins image, the push-triggered pipeline and local branch builds were "
               "executed while writing; all Jenkinsfiles pass the Jenkins declarative linter. The agent and the "
               "GitHub part were not executed."),
]
HEADER = "Local hands-on guide · POC 3"
FOOTER = "devops-learning-series · Jenkins"

BLOCKS = [
    # =====================================================================================
    H1("1. Introduction and objectives"),
    H2("1.1 What this POC is about"),
    P("**Jenkins** is an open-source automation server. Its main job in most companies is **continuous "
      "integration**: whenever someone changes the code in a Git repository, Jenkins fetches the change, builds it, "
      "runs the tests and reports the result, and often deploys it. The connection between the Git server and "
      "Jenkins is what makes this automatic."),
    P("In this POC you run Jenkins in Docker with all plugins defined as code, create a Git server on your own disk, "
      "and wire them together so that `git push` triggers a pipeline within seconds. The pipeline is defined in a "
      "`Jenkinsfile` stored next to the application code."),
    H2("1.2 What you will build"),
    T(["Part", "What you build", "Concept"],
      [["Jenkins as code", "Custom Jenkins image (Python, Docker CLI, kubectl, plugins) + Compose file",
        "Installation, architecture, reproducibility"],
       ["Practice pipelines", "Six small pipelines (parameters, agents, parallel, credentials, approval)",
        "Jobs, executors, Declarative syntax"],
       ["Local Git server", "Bare repository with a `post-receive` hook that notifies Jenkins",
        "Push-triggered builds without internet"],
       ["Main pipeline", "`Jenkinsfile`: checkout → venv → lint → tests (JUnit) → image → deploy → verify",
        "Automated build, test and basic deployment"],
       ["Branch builds", "Multibranch Pipeline: every branch built and tested, only `main` deployed",
        "Pull-request-style validation"],
       ["Part B (optional)", "GitHub repo, fine-grained token, webhook via smee.io, PR status checks",
        "GitHub credentials, webhooks, PR builds"]],
      [0.18, 0.47, 0.35]),
    H2("1.3 Final demonstration"),
    P("You change one line of the app, run `git commit` and `git push`. The push output prints "
      "`post-receive: Jenkins notified`, a build appears in Jenkins with the cause **Started by an SCM change**, the "
      "stages turn green, and `curl localhost:5001` returns JSON containing the commit you just pushed. Pushing a "
      "feature branch builds and tests it but does **not** deploy."),
    H2("1.4 Learning objectives"),
    N(["Install and configure Jenkins reproducibly (Docker, plugins as code, persistent volume, backup).",
       "Explain Jenkins architecture: controller, agents, executors, labels, jobs, builds, plugins, credentials.",
       "Create Freestyle, Pipeline and Multibranch jobs; use manual, polling, cron and push triggers.",
       "Connect Jenkins to a Git repository and trigger builds automatically on every push.",
       "Write and explain a Declarative Jenkinsfile for automated build, test and deployment.",
       "Build branches (and pull requests) without deploying them.",
       "Store and use credentials safely; understand masking.",
       "Read build history, console logs and test reports to troubleshoot failures."]),
    NOTE("POC 3 of 4. The Jenkins you build here is reused by POC 4 (end-to-end CI/CD), so keep it after finishing."),

    # =====================================================================================
    H1("2. Theoretical concepts"),
    H2("2.1 Continuous integration and the role of Jenkins"),
    P("**Continuous integration (CI)** means every change is merged often and verified automatically. A CI server "
      "watches the repository, runs the pipeline for each change and reports pass/fail back to the developer, ideally "
      "within minutes. Jenkins, GitHub Actions, GitLab CI and Azure Pipelines are CI servers; Jenkins is self-hosted "
      "and extended through about 2,000 plugins."),
    H2("2.2 Jenkins architecture"),
    DIAG([("git", "Git server\nbare repo / GitHub", 0, 0, 1, 1, "store"),
          ("ui", "Web UI + REST API\n/git/notifyCommit", 1, 0, 1, 1, "navy"),
          ("queue", "Build queue", 2, 0, 1, 1, "box"), ("sched", "Scheduler\nlabels → nodes", 3, 0, 1, 1, "box"),
          ("cred", "Credentials\nencrypted", 1, 1, 1, 1, "store"), ("home", "JENKINS_HOME\njobs, builds, logs", 2, 1, 1, 1, "store"),
          ("exec0", "Built-in node\n2 executors", 3, 1, 1, 1, "accent"),
          ("agent", "Agent\nexecutor + workspace", 5, 0, 1, 1, "accent"),
          ("docker", "Docker host\nimages, app :5001", 5, 1, 1, 1, "good")],
         [("git", "ui", "notify / webhook"), ("ui", "queue"), ("queue", "sched"), ("sched", "agent", "WebSocket"),
          ("sched", "exec0"), ("exec0", "docker", "docker.sock")],
         [("Jenkins controller (container jenkins)", 1, 0, 3, 1)], cols=6, rows=2, height=56,
         caption="Figure 1. The controller schedules work; executors on nodes run it."),
    T(["Component", "What it is"],
      [["Controller", "The Jenkins server: UI, configuration, scheduling, storing results (formerly *master*)"],
       ["Agent / node", "A machine or container that runs build steps (formerly *slave*); the controller's own "
        "*built-in node* is also a node"],
       ["Executor", "One build slot on a node; N executors = N parallel builds"],
       ["Label", "Tag on a node (`python`, `linux`) used to choose where a stage runs"],
       ["Workspace", "Directory on the node where a build checks out and works on code"],
       ["Job / project", "Configured task: Freestyle, Pipeline, Multibranch Pipeline, Organization Folder"],
       ["Build", "One run of a job (#1, #2 ...) with console log, test results, artifacts"],
       ["Pipeline / Jenkinsfile", "The job's steps as Groovy-based code stored in the repository"],
       ["Plugin", "Extension that adds SCMs, steps, reports (Git, JUnit, Pipeline ...)"],
       ["Credentials", "Encrypted secrets referenced by ID and masked in logs"],
       ["Trigger", "What starts a build: manual, SCM change, cron, upstream job, API call"]], [0.22, 0.78]),
    H2("2.3 Job types"),
    T(["Type", "Configured in", "Use"],
      [["Freestyle", "Web forms", "Legacy simple jobs (not versioned)"],
       ["Pipeline", "Jenkinsfile (inline or from SCM)", "One branch, one pipeline (Part A)"],
       ["Multibranch Pipeline", "Jenkinsfile in each branch", "One sub-job per branch and pull request (Part A, 6.6)"],
       ["Organization Folder", "Scans a whole GitHub/GitLab organization", "Every repo with a Jenkinsfile becomes a job"]],
      [0.24, 0.36, 0.4]),
    H2("2.4 Declarative pipelines"),
    CODE("""pipeline {                          // the whole pipeline
    agent any                       // where: any free executor
    options { timeout(time: 20, unit: 'MINUTES') }
    triggers { pollSCM('') }        // when: on SCM notification
    environment { APP_NAME = 'demo' }
    stages {
        stage('Test') {             // a named phase, shown in the UI
            steps { sh 'pytest' }   // what: steps run on the executor
            post { always { junit 'reports/*.xml' } }
        }
        stage('Deploy') {
            when { branch 'main' }  // condition
            steps { sh './deploy.sh' }
        }
    }
    post { failure { echo 'notify the team' } }
}"""),
    P("The Jenkinsfile is executed by the controller in a sandboxed **CPS** engine (so pipelines survive controller "
      "restarts); steps like `sh` run on the executor. **Declarative** syntax (above) is structured and validated "
      "before running; **Scripted** syntax (`node { ... }`) is plain Groovy. Quoting rule: `sh 'echo $VAR'` lets the "
      "shell expand variables (use this for secrets); `sh \"echo ${env.VAR}\"` lets Groovy interpolate first."),
    H2("2.5 How Git integration and triggers work"),
    T(["Trigger", "Mechanism", "Notes"],
      [["Manual", "Build Now / Build with Parameters", "Ad hoc runs"],
       ["Push notification (used here)", "Git server calls Jenkins → Jenkins polls only that repo → builds if new commits",
        "Local: `post-receive` hook → `/git/notifyCommit`. GitHub: webhook → `/github-webhook/`"],
       ["Poll SCM", "Jenkins asks Git every N minutes", "Works through firewalls; delayed and wasteful"],
       ["Cron", "`triggers { cron('H 2 * * *') }`", "Nightly builds"],
       ["Upstream", "Another job finished", "Chaining"],
       ["Branch indexing", "Multibranch scan discovers branches/PRs", "Also triggered by notifications"]],
      [0.24, 0.46, 0.30]),
    DIAG([("dev", "Developer\ngit push", 0, 0, 1, 1, "actor"),
          ("bare", "Bare repo\ngit-server/jenkins-poc.git", 1, 0, 1, 1, "store"),
          ("hook", "hooks/post-receive\ncurl notifyCommit", 2, 0, 1, 1, "box"),
          ("jen", "Jenkins\npoll file:///git/...", 3, 0, 1, 1, "navy"),
          ("build", "Build #N\nStarted by an SCM change", 4, 0, 1, 1, "accent"),
          ("app", "Deployed app\nlocalhost:5001", 5, 0, 1, 1, "good")],
         [("dev", "bare"), ("bare", "hook", "runs"), ("hook", "jen", "HTTP"), ("jen", "build", "new commit"),
          ("build", "app", "main only")],
         [], cols=6, rows=1, height=26,
         caption="Figure 2. The local equivalent of a GitHub webhook: the push runs the hook, the hook calls Jenkins "
                 "over HTTP, Jenkins polls the repository, finds the new commit and builds; only main is deployed."),
    P("`notifyCommit` is the Git plugin's standard notification endpoint: it does not build directly; it tells every "
      "job that uses that repository URL and has an SCM-polling trigger to poll now. With "
      "`NOTIFY_COMMIT_ACCESS_CONTROL=disabled-for-polling` the hook needs no token because it can only trigger "
      "polling. GitHub webhooks follow the same pattern through the GitHub plugin."),
    H2("2.6 Credentials and security"),
    B(["Credentials are encrypted in `JENKINS_HOME` with a master key; a backup of `jenkins_home` therefore contains "
       "secrets.",
       "Pipelines refer to credentials **by ID** (`credentials('github-pat')`, `withCredentials`); values are masked "
       "as `****` in logs.",
       "Least privilege: fine-grained, repository-scoped, expiring tokens.",
       "Mounting the Docker socket into Jenkins gives anyone who can run a pipeline root-equivalent access to the "
       "host. Acceptable for a personal lab; real installations use isolated agents, rootless builders (Kaniko, "
       "BuildKit) or ephemeral Kubernetes agents."]),

    # =====================================================================================
    H1("3. Prerequisites and environment setup"),
    T(["Resource", "Minimum", "Recommended", "Notes"],
      [["CPU", "2 cores", "4 cores", "Builds run on the same machine"],
       ["RAM", "8 GB", "16 GB", "Jenkins `-Xmx1g`, agent ~300 MB, Docker Desktop VM"],
       ["Disk", "10 GB free", "20 GB free", "Jenkins image ~1.3 GB; build history (capped at 20 builds)"]],
      [0.14, 0.18, 0.18, 0.5]),
    T(["Software", "Purpose", "Note"],
      [["Docker Desktop + Compose v2", "Runs Jenkins, agent and the deployed app", "From POC 1"],
       ["Git for Windows (Git Bash)", "Git, `curl` and bash for the hooks/scripts", "From POC 1"],
       ["A browser", "Jenkins UI at http://localhost:8080", "-"],
       ["GitHub account + smee.io relay (runs in a container)", "Part B only", "Optional, free"]], [0.3, 0.42, 0.28]),
    T(["Port", "Used by"], [["8080", "Jenkins UI, `/git/notifyCommit`, `/github-webhook/`, agent WebSocket"],
                            ["5001", "App deployed by the pipeline"]], [0.15, 0.85]),
    H2("3.1 Create the folders"),
    CODE("""export MSYS_NO_PATHCONV=1           # see WATCH OUT below
mkdir -p /c/Sunil/devops-labs/git-server
mkdir -p /c/Sunil/devops-labs/03-jenkins-poc
cd /c/Sunil/devops-labs/03-jenkins-poc
mkdir -p jenkins/agent app/tests pipelines scripts""", "Git Bash"),
    WARN("**Git Bash path conversion:** Git Bash rewrites arguments that start with `/` into Windows "
         "paths (`/data` becomes `C:/Program Files/Git/data`), which breaks commands such as "
         "`docker exec web cat /tmp/x`. Run `export MSYS_NO_PATHCONV=1` in every new Git Bash window "
         "(or add that line to `~/.bashrc`), and use `$(pwd -W)` instead of `$PWD` in volume mounts."),
    P("**Cost:** free. Jenkins, plugins and builds are local. Part B uses GitHub's free plan and smee.io (free, no "
      "account)."),

    # =====================================================================================
    H1("4. Architecture and workflow"),
    H2("4.1 Components and how they interact"),
    DIAG([("dev", "Developer\nGit Bash", 0, 0, 1, 1, "actor"),
          ("bare", "git-server/\njenkins-poc.git", 1, 1, 1, 1, "store"),
          ("jenkins", "jenkins container\nJenkins LTS + Python\nDocker CLI + kubectl", 2, 0, 2, 1, "navy"),
          ("home", "volume\njenkins_home", 2, 1, 1, 1, "store"),
          ("agent", "agent\n(optional)", 3, 1, 1, 1, "accent"),
          ("daemon", "Docker daemon\n(host)", 4, 0, 1, 1, "box"),
          ("app", "jenkins-demo-app\n:5001", 5, 0, 1, 1, "good"),
          ("img", "images\nN-sha tags", 5, 1, 1, 1, "store")],
         [("dev", "bare", "git push"), ("bare", "jenkins", "notify\n+ clone"),
          ("jenkins", "home"), ("jenkins", "agent", None, "dashed"), ("jenkins", "daemon"),
          ("daemon", "app", "run"), ("daemon", "img", "build")],
         [("Your machine (Docker Desktop)", 1, 0, 5, 1)], cols=6, rows=2, height=62,
         caption="Figure 3. Everything runs on one machine. Jenkins reads the bare repositories through a read-only "
                 "/git mount and drives the host's Docker daemon through docker.sock."),
    H2("4.2 The main pipeline"),
    DIAG([("c", "Checkout\ngit info, tag", 0, 0, 1, 1, "box"), ("s", "Setup Python\nvenv + deps", 1, 0, 1, 1, "box"),
          ("l", "Lint\nflake8", 2, 0, 1, 1, "box"), ("t", "Unit Tests\npytest + JUnit", 3, 0, 1, 1, "box"),
          ("b", "Build Image\nN-sha tag", 4, 0, 1, 1, "accent"), ("q", "main and\nnot a PR?", 5, 0, 1, 1, "actor"),
          ("d", "Deploy\ncontainer :5001", 5, 1, 1, 1, "navy"), ("v", "Verify\nhealth check", 4, 1, 1, 1, "good"),
          ("p", "post: success / failure\ncleanWs", 2, 1, 2, 1, "muted")],
         [("c", "s"), ("s", "l"), ("l", "t"), ("t", "b"), ("b", "q"), ("q", "d", "yes"), ("d", "v"), ("v", "p")],
         [], cols=6, rows=2, height=50,
         caption="Figure 4. Feature branches stop after Build Image; main deploys and verifies."),
    H2("4.3 Folder structure"),
    CODE("""devops-labs/
├── git-server/jenkins-poc.git         # created by scripts/create-local-repo.sh
└── 03-jenkins-poc/
    ├── docker-compose.yml             # jenkins (+ optional agent, smee relay)
    ├── .env.example                   # local settings (copied to .env)
    ├── jenkins/
    │   ├── Dockerfile                 # Jenkins LTS + Python + Docker CLI + kubectl
    │   ├── plugins.txt                # plugins as code
    │   └── agent/Dockerfile           # inbound agent with Python
    ├── Jenkinsfile                    # the main pipeline
    ├── pipelines/01..06-*.groovy      # practice pipelines
    ├── app/                           # calculator API + tests + Dockerfile
    ├── scripts/                       # create-local-repo.sh deploy_local.sh health_check.sh
    ├── .gitignore  .gitattributes""", "folder structure"),

    # =====================================================================================
    H1("5. Step-by-step hands-on implementation"),
    H2("5.1 Jenkins as code"),
    P("The custom image extends the official LTS image. Python builds the app, the Docker CLI talks to the host "
      "daemon, kubectl is used by POC 4, and `safe.directory` lets Git read the mounted local repositories."),
    FILE(POC, "jenkins/Dockerfile"),
    FILE(POC, "jenkins/plugins.txt"),
    T(["Plugin", "Why"],
      [["workflow-aggregator, pipeline-stage-view, pipeline-graph-view", "Pipelines and their visualization"],
       ["git, github, github-branch-source", "Git SCM, `/git/notifyCommit`, GitHub webhooks and PR discovery"],
       ["credentials-binding, matrix-auth", "Secrets in pipelines, fine-grained permissions"],
       ["junit, coverage, warnings-ng", "Test, coverage and lint reports (coverage/warnings used in POC 4)"],
       ["timestamper, ws-cleanup, build-timeout, pipeline-utility-steps", "Console timestamps, cleanup, timeouts, helpers"]],
      [0.5, 0.5]),
    FILE(POC, "jenkins/agent/Dockerfile"),
    H3("Compose file"),
    FILE(POC, "docker-compose.yml"),
    T(["Setting", "Meaning"],
      [["`jenkins_home` volume", "All Jenkins state; survives container rebuilds"],
       ["`/var/run/docker.sock` + `group_add`", "Docker-outside-of-Docker without running Jenkins as root"],
       ["`${GIT_SERVER_DIR}:/git:ro`", "Local bare repositories visible to Jenkins as `file:///git/<name>.git`"],
       ["`ALLOW_LOCAL_CHECKOUT=true`", "Git plugin may clone `file://` URLs (blocked by default for security)"],
       ["`NOTIFY_COMMIT_ACCESS_CONTROL=disabled-for-polling`", "Hook may call `/git/notifyCommit` without a token"],
       ["`extra_hosts: host.docker.internal`", "Pipelines reach apps published on the host (health checks)"],
       ["profiles `agent`, `webhook`", "Optional services started only on request"]], [0.45, 0.55]),
    FILE(POC, ".env.example"),
    H2("5.2 The sample application"),
    FILE(POC, "app/app.py"),
    FILE(POC, "app/tests/test_app.py"),
    FILE(POC, "app/pytest.ini"),
    FILE(POC, "app/requirements.txt"),
    FILE(POC, "app/requirements-dev.txt"),
    FILE(POC, "app/Dockerfile"),
    FILE(POC, "app/.dockerignore"),
    H2("5.3 The main Jenkinsfile"),
    FILE(POC, "Jenkinsfile"),
    T(["Element", "Explanation"],
      [["`currentBranch()`", "Multibranch jobs set `BRANCH_NAME`; plain Pipeline jobs only know `GIT_BRANCH` "
        "(`origin/main`), copied from `checkout scm`"],
       ["`isDeployable()`", "`main` and not a pull request (`CHANGE_ID` empty)"],
       ["`triggers { pollSCM(''); githubPush() }`", "No schedule: poll only when notified (local hook or GitHub)"],
       ["`skipDefaultCheckout()` + `checkout scm`", "Explicit checkout so the returned git variables can be used"],
       ["`IMAGE_TAG = BUILD_NUMBER-GIT_SHORT`", "Unique, traceable tag such as `2-0602c04`"],
       ["`python3 -m venv .venv`", "Isolated dependencies per build"],
       ["`post { always { junit ... } }`", "Test report even when tests fail"],
       ["`when { expression { isDeployable() } }`", "Deploy/Verify are skipped (grey) for branches"],
       ["`bash scripts/...`", "Calls scripts through bash, so no executable bit is needed (Windows commits)"],
       ["`cleanWs()`", "Keeps the workspace small"]], [0.36, 0.64]),
    H2("5.4 Scripts"),
    FILE(POC, "scripts/create-local-repo.sh"),
    FILE(POC, "scripts/deploy_local.sh"),
    FILE(POC, "scripts/health_check.sh"),
    H2("5.5 Practice pipelines"),
    P("Each file is pasted into a Pipeline job's *Pipeline script* box in exercise 6.3."),
    FILE(POC, "pipelines/01-hello-world.groovy"),
    FILE(POC, "pipelines/02-parameters-and-environment.groovy"),
    FILE(POC, "pipelines/03-agents-and-labels.groovy"),
    FILE(POC, "pipelines/04-parallel-retry-post.groovy"),
    FILE(POC, "pipelines/05-credentials.groovy"),
    FILE(POC, "pipelines/06-manual-approval.groovy"),
    H2("5.6 Repository files"),
    FILE(POC, ".gitignore"),
    FILE(POC, ".gitattributes"),

    # =====================================================================================
    H1("6. Execution and validation"),
    H2("6.1 Start Jenkins and complete the setup wizard"),
    CODE("""cd /c/Sunil/devops-labs/03-jenkins-poc
cp .env.example .env          # Linux hosts only: set DOCKER_GID=$(stat -c %g /var/run/docker.sock)
docker compose up -d --build  # first build 3-5 minutes
docker compose logs -f jenkins          # wait for "Jenkins is fully up and running", then Ctrl+C
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword"""),
    N(["Open http://localhost:8080 and paste the password.",
       "**Customize Jenkins** → *Select plugins to install* → **None** → Install (plugins are already in the image).",
       "Create the first admin user (for example `admin` + a strong password).",
       "Instance configuration: `http://localhost:8080/` → Save and Finish → Start using Jenkins."]),
    CODE("""docker compose exec jenkins sh -c "python3 --version && docker version --format '{{.Server.Version}}' \\
  && kubectl version --client && ls -ld /git\"""", "verify the tools inside Jenkins"),
    CHECK("Python 3.13, the host Docker version (the socket works), a kubectl client version and the `/git` mount "
          "are printed. **Manage Jenkins → Plugins → Installed** lists Git, GitHub, Pipeline and JUnit."),
    H3("Recommended settings"),
    B(["Manage Jenkins → Security → Agents → TCP port for inbound agents: **Disable** (the agent uses WebSocket).",
       "Manage Jenkins → Nodes → Built-In Node → Configure: 2 executors (production would use 0 and only agents)."]),
    H2("6.2 Create the local Git repository and push the project"),
    CODE("""git init -b main
git add -A
git commit -m "Jenkins POC: Jenkins as code, Jenkinsfile, app"
bash scripts/create-local-repo.sh jenkins-poc
git remote add local ../git-server/jenkins-poc.git
git push -u local main"""),
    CODE("""Created bare repository: ../git-server/jenkins-poc.git
Installed post-receive hook -> http://localhost:8080/git/notifyCommit
Jenkins repository URL for this repo: file:///git/jenkins-poc.git
remote: post-receive: Jenkins notified about file:///git/jenkins-poc.git""", "expected output"),
    NOTE("The hook already notified Jenkins, but no job uses that URL yet, so nothing happens. That is expected."),
    H2("6.3 Jobs, agents and triggers"),
    H3("A Freestyle job (to see why pipelines replaced it)"),
    P("New Item → `00-freestyle` → **Freestyle project** → Build Steps → *Execute shell*: "
      "`echo \"Hello from $NODE_NAME\" && python3 --version` → Save → **Build Now** → `#1` → **Console Output**. The "
      "configuration lives only in the UI: not versioned, not reviewable."),
    H3("The practice pipelines"),
    P("For each file in `pipelines/`: New Item → name like the file → **Pipeline** → Definition *Pipeline script* → "
      "paste → Save → Build Now. Open each build's **Pipeline Overview** to see stages and per-stage logs."),
    T(["Pipeline", "What to observe"],
      [["01-hello-world", "`echo` vs `sh`, built-in variables `BUILD_NUMBER`, `JOB_NAME`, `WORKSPACE`"],
       ["02-parameters-and-environment", "First run registers parameters; then *Build with Parameters*; skipped stages"],
       ["03-agents-and-labels", "Needs the agent below; `stash`/`unstash` across nodes; archived artifact"],
       ["04-parallel-retry-post", "Three parallel branches; `retry(3)` re-runs a flaky step; `post` conditions"],
       ["05-credentials", "Create the credentials first (comment at the top); secrets printed as `****`"],
       ["06-manual-approval", "The build pauses; click **Deploy** or **Abort** on the build page"]], [0.32, 0.68]),
    H3("Add an agent (optional)"),
    N(["Manage Jenkins → Nodes → **New Node** → `agent-1` → Permanent Agent.",
       "Executors `1`; Remote root `/home/jenkins/agent`; Labels `python linux`; Usage *Only build jobs with label "
       "expressions matching this node*; Launch *by connecting it to the controller* with **Use WebSocket** ticked.",
       "Save, open `agent-1`, copy the secret into `.env` as `JENKINS_AGENT_SECRET=...`.",
       "`docker compose --profile agent up -d --build` → `docker compose logs agent` shows `Connected`.",
       "Run `03-agents-and-labels`: the first stage logs `Running on agent-1`."]),
    H3("A scheduled trigger"),
    P("Add `triggers { cron('H/5 * * * *') }` to `01-hello-world`, run it once to register the trigger, and within "
      "five minutes a build starts with the cause *Started by timer*. Remove it again afterwards."),
    H2("6.4 The main pipeline: triggered by git push"),
    H3("Create the job"),
    T(["Field", "Value"],
      [["New Item", "`jenkins-poc` → **Pipeline**"],
       ["Definition", "Pipeline script from SCM"],
       ["SCM / Repository URL", "Git · `file:///git/jenkins-poc.git` (no credentials needed locally)"],
       ["Branch Specifier", "`*/main`"], ["Script Path", "`Jenkinsfile`"]], [0.3, 0.7]),
    P("Save → **Build Now** once. This first run registers the `triggers` block from the Jenkinsfile."),
    CODE("""Branch: main | PR: no | Image tag: 1-d330fd7
============================== 8 passed in 0.12s ===============================
==> Deploying jenkins-demo-app:1-d330fd7 as container 'jenkins-demo-app' on port 5001 (previous: none)
==> Healthy: http://host.docker.internal:5001/health (attempt 1)
[SUCCESS] main build #1 (image jenkins-demo-app:1-d330fd7)""", "console output (excerpt)"),
    H3("The automatic flow"),
    CODE("""sed -i 's/Deployed by Jenkins!/Deployed by Jenkins on push!/' app/app.py
git commit -am "feat: new greeting"
git push"""),
    CODE("""remote: post-receive: Jenkins notified about file:///git/jenkins-poc.git""", "push output"),
    P("Within a few seconds build #2 starts. Its page says **Started by an SCM change**. When it is green:"),
    CODE("""curl -s localhost:5001/ ; echo
git rev-parse --short HEAD"""),
    CODE("""{"git_commit":"c049fe1","jenkins_build":"2","message":"Deployed by Jenkins on push!",
 "service":"jenkins-demo-app","version":"2-c049fe1"}
c049fe1""", "expected output (recorded while validating; sha differs)"),
    CHECK("The `git_commit` in the response equals your local `HEAD`: the code you pushed is running, and nobody "
          "clicked anything in Jenkins."),
    H2("6.5 Build results, history and logs"),
    B(["Build page → **Pipeline Overview** / Stage View: duration of each stage; click a stage for its log only.",
       "**Test Result**: 8 tests; job page → *Test Result Trend*.",
       "**Changes**: commits included since the previous build.",
       "Console Output: every command (`+ ...`) with timestamps.",
       "Useful URLs: `/job/jenkins-poc/lastBuild/consoleText`, `/job/jenkins-poc/api/json?pretty=true`."]),
    H3("Break each stage on purpose (then revert and push again)"),
    T(["Change", "Red stage"],
      [["Add an unused `import os` at the top of `app/app.py`", "Lint: `F401 'os' imported but unused`"],
       ["Change `return a + b` to `return a - b`", "Unit Tests: `test_add` fails; Test Result shows the assertion"],
       ["`FROM python:3.12-slimm` in `app/Dockerfile`", "Build Image"],
       ["Change the gunicorn port in `app/Dockerfile` CMD to `6000`", "Verify: health check never passes"]],
      [0.6, 0.4]),
    H2("6.6 Branch builds (local pull-request validation)"),
    P("A **Multibranch Pipeline** creates one job per branch. Feature branches are built and tested; only `main` "
      "deploys. This is how pull requests are validated before merging."),
    T(["Field", "Value"],
      [["New Item", "`jenkins-poc-branches` → **Multibranch Pipeline**"],
       ["Branch Sources", "Add source → **Git** → Project Repository `file:///git/jenkins-poc.git`"],
       ["Behaviours", "Discover branches (default)"],
       ["Build Configuration", "by Jenkinsfile, Script Path `Jenkinsfile`"]], [0.3, 0.7]),
    WARN("Both jobs now watch the same repository and both deploy `main`. Disable the `jenkins-poc` job (job page → "
         "*Disable Project*) while you use the multibranch job."),
    CODE("""git switch -c feature/multiply
echo "# feature work" >> app/CHANGELOG.md
git add -A && git commit -m "feat: start multiply feature"
git push -u local feature/multiply"""),
    CODE("""Branch: feature/multiply | PR: no | Image tag: 1-d330fd7
============================== 8 passed in 0.13s ===============================
Stage "Deploy" skipped due to when conditional
Stage "Verify" skipped due to when conditional
[SUCCESS] feature/multiply build #1 (image jenkins-demo-app:1-d330fd7)""",
         "console of jenkins-poc-branches » feature/multiply (recorded while validating)"),
    P("Merge the branch locally and push `main`: the `main` sub-job builds **and deploys**."),
    CODE("""git switch main && git merge --no-ff feature/multiply -m "merge: feature/multiply" && git push"""),
    CHECK("The feature branch got its own job that tested without deploying; the merge to `main` deployed."),
    H2("6.7 Backup and restore Jenkins"),
    CODE("""docker run --rm -v jenkins-lab_jenkins_home:/data -v "$(pwd -W):/backup" alpine \\
  tar czf /backup/jenkins-backup.tar.gz -C /data .
ls -lh jenkins-backup.tar.gz           # contains encrypted credentials: never commit (*.tar.gz is ignored)"""),
    H2("6.8 Part B (optional): GitHub integration"),
    P("Do this part only if you want to practise with GitHub. It needs a free GitHub account and creates a "
      "**private** repository under your account. Nothing in Part A depends on it."),
    N(["Create an empty **private** repository on GitHub, for example `jenkins-poc`. Add it as a second remote and "
       "push: `git remote add origin https://github.com/<you>/jenkins-poc.git && git push -u origin main`.",
       "Create a **fine-grained personal access token**: only that repository; permissions Contents *read*, "
       "Metadata *read*, Commit statuses *read & write*, Pull requests *read*; expiry 30–90 days.",
       "Jenkins → Manage Jenkins → Credentials → Global → Add: *Username with password*, username = your GitHub "
       "login, password = the token, ID `github-pat`.",
       "Webhook relay: open https://smee.io/new, put the URL into `.env` as `SMEE_URL=...`, run "
       "`docker compose --profile webhook up -d`.",
       "GitHub repo → Settings → Webhooks → Add: Payload URL = smee URL, content type `application/json`, a random "
       "secret, events *Pushes* and *Pull requests*.",
       "Jenkins → Manage Jenkins → System → GitHub → Advanced → Shared secret: a *Secret text* credential with the "
       "same webhook secret.",
       "Create a Multibranch Pipeline with Branch Source **GitHub** (credentials `github-pat`, repository URL), "
       "behaviours *Discover branches* and *Discover pull requests from origin*.",
       "Open a pull request: Jenkins builds job `PR-1` (Deploy skipped because `CHANGE_ID` is set) and the PR shows "
       "a Jenkins status check. Merge it: the `main` job deploys."]),
    WARN("Anyone who knows your smee URL can read the webhook payloads (repository name, commit messages). Do not "
         "share it; for sensitive code stay with Part A."),

    # =====================================================================================
    H1("7. Troubleshooting"),
    H2("7.1 Jenkins and Git integration"),
    T(["Symptom", "Root cause", "Solution"],
      [["`./scripts/...: Permission denied` (exit 126)", "Script committed from Windows without the executable bit",
        "Call scripts with `bash scripts/...` (as the Jenkinsfile does) or `git update-index --chmod=+x`"],
       ["`fatal: detected dubious ownership in repository`", "Mounted repo owned by another user",
        "The image runs `git config --system --add safe.directory '*'`; rebuild the image"],
       ["`file:///git/... is not allowed` / local checkout refused", "`ALLOW_LOCAL_CHECKOUT` missing",
        "Check `JAVA_OPTS` in `docker-compose.yml`; `docker compose up -d`"],
       ["Push prints `could not reach Jenkins`", "Jenkins stopped or another port", "Start Jenkins; set `JENKINS_URL` "
        "and re-run `create-local-repo.sh`"],
       ["Hook says *notified* but no build", "Job never ran (trigger not registered), URL differs, or no new commit",
        "Run the job once manually; URL must be exactly `file:///git/jenkins-poc.git`"],
       ["`ls: cannot access /git` inside Jenkins", "Wrong `GIT_SERVER_DIR`", "Must point to `../git-server` relative "
        "to the compose file"],
       ["`permission denied ... docker.sock`", "Wrong group id", "Docker Desktop: `DOCKER_GID=0`; Linux: "
        "`stat -c %g /var/run/docker.sock`"],
       ["`Waiting for next available executor on 'python'`", "No online node with that label", "Start the agent or "
        "fix the label"],
       ["Agent log `None of the protocols were accepted`", "WebSocket not enabled on the node", "Tick *Use WebSocket*"],
       ["`No such DSL method 'xyz'`", "Plugin missing", "Add to `plugins.txt`, rebuild the image"],
       ["`Scripts not permitted to use method ...`", "Groovy sandbox", "Approve in *In-process Script Approval* only "
        "if trusted"],
       ["`Health check UNHEALTHY`", "App did not start", "`docker logs jenkins-demo-app`"],
       ["`Bind for 0.0.0.0:5001 failed`", "Port in use", "Stop the other process or change `APP_PORT`"],
       ["Build twice per push", "Two jobs watch the same repo / poll + webhook", "Disable one job / one trigger"]],
      [0.34, 0.3, 0.36]),
    H2("7.2 Where to look"),
    T(["Need", "Location"],
      [["Why a build started", "Top of the build page (*Started by ...*)"],
       ["First error", "Pipeline Overview → first red stage → its log"],
       ["Hook / notification activity", "Push output (`remote: post-receive: ...`); Manage Jenkins → System Log"],
       ["Multibranch discovery", "Multibranch job → Scan Repository Log"],
       ["Jenkins itself", "`docker compose logs -f jenkins`"]], [0.35, 0.65]),
    P("**Golden rule:** reproduce the failing command inside the same environment: "
      "`docker compose exec jenkins bash`, then `cd /var/jenkins_home/workspace/jenkins-poc` (before `cleanWs`)."),

    # =====================================================================================
    H1("8. Real-world use cases"),
    T(["Scenario", "How it is done in practice"],
      [["Pull-request validation", "Multibranch / Organization Folder jobs build every PR and report a required "
        "status check; merging is blocked until green"],
       ["Push-to-deploy for `main`", "Webhook-triggered pipeline builds, tests and deploys `main` to a test "
        "environment automatically"],
       ["Jenkins as code", "Image with `plugins.txt`, Configuration-as-Code plugin (JCasC) and Jenkinsfiles in Git: "
        "Jenkins can be rebuilt from scratch"],
       ["Scaling builds", "Controller with 0 executors, ephemeral agents in Kubernetes or cloud VMs, labelled by "
        "toolchain"],
       ["Secrets", "Folder-scoped credentials, GitHub Apps instead of personal tokens, Vault integration"],
       ["Self-hosted Git", "GitLab, Gitea or Bitbucket Server notify Jenkins exactly like the local hook "
        "(`/git/notifyCommit` or plugin-specific webhooks)"]],
      [0.27, 0.73]),

    # =====================================================================================
    H1("9. Learning outcomes"),
    B(["Install Jenkins reproducibly and explain every part of the Compose file and image.",
       "Explain controller, agents, executors, labels, workspaces, jobs, builds, plugins and credentials.",
       "Create Freestyle, Pipeline and Multibranch jobs and choose the right trigger.",
       "Connect a Git server to Jenkins so that every push builds automatically, and explain how notifications work.",
       "Write, read and debug a Declarative Jenkinsfile with conditions, post actions and test reports.",
       "Validate branches (pull requests) without deploying them.",
       "Use credentials safely and explain masking and least privilege.",
       "Troubleshoot builds from the first red stage, with logs, test reports and the build cause."]),
    H2("9.1 Interview questions this POC prepares you for"),
    B(["**Controller vs agent?** The controller orchestrates and stores; agents execute steps on executors.",
       "**Freestyle vs Pipeline vs Multibranch?** UI-configured / Jenkinsfile / one job per branch and PR.",
       "**Declarative vs Scripted?** Structured and validated vs free-form Groovy.",
       "**Webhook vs polling?** Push notification (instant, needs reachability) vs periodic asking (delayed, works "
       "behind firewalls). `notifyCommit` combines both: a push notification that triggers a targeted poll.",
       "**What happens when a developer pushes?** Hook/webhook → Jenkins matches the repo URL → poll/scan → build "
       "queued → executor checks out the commit → stages → status reported.",
       "**How do you avoid deploying pull requests?** `when` conditions on branch / `CHANGE_ID`, and no deploy "
       "credentials for PR builds.",
       "**How are credentials protected?** Encrypted store, referenced by ID, masked, scoped, least privilege.",
       "**Risk of mounting docker.sock?** Root-equivalent access to the host.",
       "**Build waits for an executor: why?** No node with that label online or all executors busy.",
       "**How do you make Jenkins reproducible?** Image + `plugins.txt` + JCasC + Jenkinsfiles + backups."]),
    CHECK("**Done when:** a push to `main` builds and deploys automatically (6.4), a feature branch builds without "
          "deploying (6.6), and you can explain every stage of the Jenkinsfile. Keep Jenkins running for POC 4."),
]
