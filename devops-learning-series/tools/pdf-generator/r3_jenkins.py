from guide_render import *

POC = "03-jenkins-poc"
KICKER = "DEVOPS LEARNING SERIES · POC 3 OF 4 · HANDS-ON RUNBOOK"
TITLE = "POC 3 · Jenkins Freestyle jobs end-to-end runbook"
SUBTITLE = ("Install Jenkins locally, connect a local Git server, create a six-job Freestyle chain, "
            "and confirm every git push runs validate → test → coverage → docs → image → deploy.")
META = [
    ("Machine", "Windows laptop: Docker Desktop + Git Bash. Jenkins in Docker. Fully local."),
    ("Working folder", "`C:\\Sunil\\devops-labs\\03-jenkins-poc` (+ `git-server`)"),
    ("Companion guide", "[POC-3-Guide-Jenkins.pdf](../guides/POC-3-Guide-Jenkins.pdf) — theory and every file"),
    ("Code", f"[03-jenkins-poc](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/{POC})"),
    ("Evidence", "Terminal captures and Jenkins screenshots from 2026-11-24. IDs and times differ on your machine."),
]
HEADER = "Hands-on runbook · POC 3"
FOOTER = "devops-learning-series · Jenkins runbook"


def job(num, name, desc, script, publishers, trigger_next, cfg_shot):
    rows = [["General → Description", desc],
            ["Source Code Management", "Git · Repository URL `file:///git/jenkins-poc.git` · Credentials: none · "
                                       "Branch Specifier `*/main`"],
            ["Build Triggers", "**Poll SCM**, Schedule left **empty** (the push hook triggers it)" if num == "01"
             else "none (started by the upstream job)"],
            ["Build Steps", f"Add build step → **Execute shell** → content of `freestyle-jobs/{script}`"]]
    rows += [["Post-build Actions", p] for p in publishers]
    if trigger_next:
        rows.append(["Post-build Actions", f"**Build other projects** → `{trigger_next}` → *Trigger only if build is "
                                           f"stable*"])
    return [H2(f"Job {num} · {name}"),
            P(f"**New Item** → Name: `{name}` → **Freestyle project** → OK."),
            T(["Tab / field", "Value"], rows, [0.28, 0.72]),
            FILE(POC, f"freestyle-jobs/{script}"),
            SHOT(cfg_shot, f"http://localhost:8080/job/{name}/configure", f"Configuration of {name}"),
            ]


BLOCKS = [
    H1("Project scope"),
    N(["Git + local Git server (bare repository with a post-receive hook)",
       "Jenkins LTS in Docker (plugins as code, Python, Docker CLI)",
       "Six Freestyle jobs chained with *Build other projects*",
       "Flask calculator API on port 5001 after deploy",
       "Keep Jenkins running for POC 4"]),
    DIAG([("push", "git push", 0, 0, 1, 1, "actor"), ("j1", "01 Validate\n+ Lint", 1, 0, 1, 1, "box"),
          ("j2", "02 Unit\nTesting", 2, 0, 1, 1, "box"), ("j3", "03 Code\nCoverage", 3, 0, 1, 1, "box"),
          ("j4", "04 Docu-\nmentation", 4, 0, 1, 1, "box"), ("j5", "05 Build\nImage", 5, 0, 1, 1, "accent"),
          ("j6", "06 Deploy\n+ Verify", 5, 1, 1, 1, "good"), ("app", "App\n:5001", 4, 1, 1, 1, "good")],
         [("push", "j1"), ("j1", "j2"), ("j2", "j3"), ("j3", "j4"), ("j4", "j5"), ("j5", "j6"), ("j6", "app")],
         [], cols=6, rows=2, height=44,
         caption="Push starts job 01; each stable job starts the next."),

    H1("Step 1 · Install Jenkins"),
    CODE("""export MSYS_NO_PATHCONV=1
mkdir -p /c/Sunil/devops-labs/git-server
cp -r /c/Sunil/my_github/devops-learning-series/03-jenkins-poc /c/Sunil/devops-labs/
cd /c/Sunil/devops-labs/03-jenkins-poc
cp .env.example .env
docker compose up -d --build"""),
    TERM("p3_install"),
    B(["Open http://localhost:8080 and paste the initial admin password:",
       "**Customize Jenkins** → *Select plugins to install* → **None** → create admin → Start using Jenkins"]),
    SHOT("p3_unlock", "http://localhost:8080/login?from=%2F"),
    TERM("p3_tools"),
    CHECK("Jenkins UI loads; `python3`, `git` and `docker` work inside the container."),

    H1("Step 2 · Local Git repository with a push hook"),
    CODE("""cd /c/Sunil/devops-labs/03-jenkins-poc
git init -b main && git add -A
git -c user.name=lab -c user.email=lab@local commit -m "initial"
bash scripts/create-local-repo.sh jenkins-poc
git remote add local ../git-server/jenkins-poc.git
git push -u local main"""),
    TERM("p3_repo"),
    NOTE("The post-receive hook calls `http://localhost:8080/git/notifyCommit?url=file:///git/jenkins-poc.git`. "
         "Job 01 must use that exact URL and **Poll SCM** with an empty schedule."),
    FILE(POC, "scripts/create-local-repo.sh"),

    H1("Step 3 · Create the six Freestyle jobs"),
    P("Create the jobs in order. Paste each shell script from `freestyle-jobs/` into **Execute shell**."),
    *job("01", "01-Validate-and-Lint",
         "Validate: py_compile + flake8.",
         "01-validate-and-lint.sh", [], "02-UnitTesting", "p3_cfg_01"),
    *job("02", "02-UnitTesting", "Unit tests + JUnit report.",
         "02-unit-testing.sh", ["**Publish JUnit test result report** → `app/reports/junit.xml`"],
         "03-CodeCoverage", "p3_cfg_02"),
    *job("03", "03-CodeCoverage", "Coverage gate 80 % (Cobertura).",
         "03-code-coverage.sh",
         ["**Record code coverage results** → Cobertura → `app/reports/coverage.xml`",
          "**Archive the artifacts** → `app/reports/htmlcov/**`"], "04-Documentation", "p3_cfg_03"),
    *job("04", "04-Documentation", "Generate API docs (pydoc) and archive them.",
         "04-documentation.sh", ["**Archive the artifacts** → `app/docs/*.html`"], "05-BuildImage", "p3_cfg_04"),
    *job("05", "05-BuildImage", "Build `jenkins-demo-app:fs-<build>` and `:latest`.",
         "05-build-image.sh", [], "06-DeployAndVerify", "p3_cfg_05"),
    *job("06", "06-DeployAndVerify", "Deploy on port 5001 and health-check.",
         "06-deploy-and-verify.sh", [], None, "p3_cfg_06"),

    H1("Step 4 · Push code: the chain runs by itself"),
    CODE("""echo "# demo $(date -Iseconds)" >> app/CHANGELOG.md
git add app/CHANGELOG.md && git commit -m "chore: trigger Freestyle chain"
git push local main"""),
    TERM("p3_push"),
    CHECK("No click in Jenkins: the push started job 01 and the chain completed."),
    SHOT("p3_dashboard", "http://localhost:8080/", "Dashboard: all six jobs green"),
    SHOT("p3_history", "http://localhost:8080/view/all/builds", "Build History: 01 → 06"),
    TERM("p3_history"),

    H1("Step 5 · Results of each job"),
    H3("01-Validate-and-Lint"),
    TERM("p3_01_console_text", title="Console Output (excerpt) · 01-Validate-and-Lint"),
    SHOT("p3_01_project", "http://localhost:8080/job/01-Validate-and-Lint/"),
    H3("02-UnitTesting"),
    SHOT("p3_02_tests", "http://localhost:8080/job/02-UnitTesting/lastCompletedBuild/testReport/",
         "Test Result"),
    SHOT("p3_02_project", "http://localhost:8080/job/02-UnitTesting/"),
    H3("03-CodeCoverage"),
    SHOT("p3_03_coverage", "http://localhost:8080/job/03-CodeCoverage/lastBuild/coverage/", "Coverage report"),
    SHOT("p3_03_project", "http://localhost:8080/job/03-CodeCoverage/"),
    H3("04-Documentation"),
    SHOT("p3_04_artifacts", "http://localhost:8080/job/04-Documentation/lastSuccessfulBuild/", "Build artifacts"),
    SHOT("p3_04_doc", "http://localhost:8080/job/04-Documentation/lastSuccessfulBuild/artifact/app/docs/app.html",
         "Generated API documentation"),
    H3("05-BuildImage and 06-DeployAndVerify"),
    SHOT("p3_05_console", "http://localhost:8080/job/05-BuildImage/lastBuild/console", "05 console"),
    TERM("p3_06_console_text", title="Console Output (excerpt) · 06-DeployAndVerify"),
    SHOT("p3_app", "http://localhost:5001/", width=0.62),
    CODE("curl.exe http://localhost:5001/"),

    H1("Step 6 · Break it on purpose"),
    T(["Change, commit and push", "Result"],
      [["Unused `import os` in `app/app.py`", "01 fails (flake8); rest skip"],
       ["Break `add` to subtract", "02 fails; JUnit shows assertion"],
       ["Drop coverage below 80 %", "03 fails at coverage gate"],
       ["Typo in Dockerfile base image", "05 fails; `:5001` stays on previous image"]],
      [0.5, 0.5]),
    CODE("git revert --no-edit HEAD && git push local main"),

    H1("Clean up and troubleshooting"),
    CODE("""# Keep Jenkins up if you continue to POC 4.
# When finished with POC 3 and 4:
# cd /c/Sunil/devops-labs/03-jenkins-poc && docker compose down -v
# docker rm -f jenkins-demo-app"""),
    T(["Symptom", "Fix"],
      [["Push: could not reach Jenkins", "`docker compose up -d`"],
       ["01 does not start", "Poll SCM empty + URL `file:///git/jenkins-poc.git`"],
       ["python3 not found", "Use image from `jenkins/Dockerfile`"],
       ["docker.sock permission denied", "`DOCKER_GID=0` in `.env` on Docker Desktop"]], [0.42, 0.58]),
    CHECK("**Done when:** a push runs 01→06 and http://localhost:5001 shows your commit. "
          "Continue with [POC 4 Runbook](../runbooks/POC-4-Runbook-CICD.pdf)."),
]
