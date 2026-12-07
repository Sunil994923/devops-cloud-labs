from guide_render import *
from nav_config import GH, GH_BLOB, GH_TREE, GUIDES, RUNBOOKS, POCS, START_HERE, COMPLETE_GUIDE

KICKER = "DEVOPS LEARNING SERIES · INDEX"
TITLE = "Start here · DevOps learning series"
SUBTITLE = ("Four local, free hands-on POCs: Docker → DevOps practices → Jenkins → end-to-end CI/CD. "
            "Each POC has a theory guide, a step-by-step runbook, and working code in this repository.")
META = [
    ("Repository", f"[devops-learning-series]({GH}) (private)"),
    ("Mode", "Fully local on your Windows laptop. No cloud account. Free tools only."),
    ("Labs folder", "`C:\\Sunil\\devops-labs\\` — copy a POC folder here to work; do **not** run `git init` inside this monorepo for the labs."),
    ("Time", "POC 1 ≈ 5–6 h · POC 2 ≈ 7–9 h · POC 3 ≈ 5–7 h · POC 4 ≈ 5–6 h"),
]
HEADER = "Series index · Start here"
FOOTER = "devops-learning-series"
RELATED = {
    "doc_type": "Index",
    "poc_num": 0,
    "poc_folder": "",
    "pair": None,
    "prev": None,
    "next": ("First guide: POC 1 Docker", f"guides/{GUIDES[1]}", f"{GH_BLOB}/docs/guides/{GUIDES[1]}"),
    "start_here": None,
    "code": ("Monorepo root", "../../", f"{GH}"),
}

BLOCKS = [
    H1("What you will learn"),
    P("This series takes you from container basics to a push-triggered CI/CD pipeline with automatic rollback. "
      "Everything runs on Docker Desktop and Git Bash. GitHub webhooks and Docker Hub are optional Part B."),
    DIAG([("d", "1 Docker", 0, 0, 1, 1, "accent"), ("v", "2 DevOps", 1, 0, 1, 1, "box"),
          ("j", "3 Jenkins", 2, 0, 1, 1, "navy"), ("c", "4 CI/CD", 3, 0, 1, 1, "good")],
         [("d", "v"), ("v", "j"), ("j", "c")], [], cols=4, rows=1, height=32,
         caption="Learning path: complete each POC before the next."),

    H1("How to use the series"),
    P(f"New to the series? Open the consolidated walkthrough first: "
      f"{alink(COMPLETE_GUIDE, COMPLETE_GUIDE)} "
      f"(GitHub: {alink(COMPLETE_GUIDE, GH_BLOB + '/docs/' + COMPLETE_GUIDE)}). "
      "It covers prerequisites, every POC in order, validation, troubleshooting, and links to all Guides/Runbooks."),
    N(["**Read the Guide** for that POC (theory, architecture, every file explained).",
       "**Follow the Runbook** step by step (commands, expected results, CHECK boxes).",
       "**Compare with the code** under `01-docker-poc` … `04-cicd-poc` if something differs.",
       "When a runbook says to copy the project, copy from this monorepo into `C:\\Sunil\\devops-labs\\<poc>`."]),
    NOTE("Prefer the lab copy under `devops-labs` for `git init` / local remotes. Keep this monorepo as the "
         "source of truth you pull from GitHub."),

    H1("Documents and code"),
    T(["POC", "Guide", "Runbook", "Code", "You will build"],
      [["1 Docker",
        alink(GUIDES[1], f"guides/{GUIDES[1]}"),
        alink(RUNBOOKS[1], f"runbooks/{RUNBOOKS[1]}"),
        alink(POCS[1], f"{GH_TREE}/{POCS[1]}"),
        "Images, Compose, registry, deploy + rollback"],
       ["2 DevOps",
        alink(GUIDES[2], f"guides/{GUIDES[2]}"),
        alink(RUNBOOKS[2], f"runbooks/{RUNBOOKS[2]}"),
        alink(POCS[2], f"{GH_TREE}/{POCS[2]}"),
        "Local Git + CI gate, env config, Terraform, monitoring, K8s manifests"],
       ["3 Jenkins",
        alink(GUIDES[3], f"guides/{GUIDES[3]}"),
        alink(RUNBOOKS[3], f"runbooks/{RUNBOOKS[3]}"),
        alink(POCS[3], f"{GH_TREE}/{POCS[3]}"),
        "Jenkins in Docker, Freestyle chain, local push hook (GitHub optional)"],
       ["4 CI/CD",
        alink(GUIDES[4], f"guides/{GUIDES[4]}"),
        alink(RUNBOOKS[4], f"runbooks/{RUNBOOKS[4]}"),
        alink(POCS[4], f"{GH_TREE}/{POCS[4]}"),
        "12-stage pipeline, registry, health checks, auto + manual rollback"]],
      [0.12, 0.22, 0.22, 0.18, 0.26]),
    P(f"GitHub fallback for this index: {alink(START_HERE, GH_BLOB + '/docs/' + START_HERE)}. "
      f"PDF viewers that block relative file links can open the files from the repo instead."),

    H1("Prerequisites"),
    B(["Windows 10/11 with Docker Desktop (WSL 2) and Git for Windows / Git Bash",
       "Export `MSYS_NO_PATHCONV=1` in Git Bash before path-heavy commands",
       "No prior Docker/Jenkins required for POC 1; each later POC assumes the previous one",
       "POC 4 needs Jenkins from POC 3 still running on http://localhost:8080"]),

    H1("Monorepo layout"),
    CODE("""devops-learning-series/
├── docs/00-Start-Here.md           ← you are here
├── docs/guides/POC-*-Guide-*.md
├── docs/runbooks/POC-*-Runbook-*.md
├── 01-docker-poc/ … 04-cicd-poc/   ← working code
└── tools/pdf-generator/            ← export_md.py / optional PDF build"""),

    H1("Optional: Jenkins Script Path in this monorepo"),
    P("The learning path copies each POC to `devops-labs` so Script Path stays `Jenkinsfile`. "
      "If you point Jenkins at this monorepo instead, use Script Path `devops-learning-series/04-cicd-poc/Jenkinsfile` "
      "(and wrap pipeline work in `dir('devops-learning-series/04-cicd-poc')`), or the equivalent for POC 3."),

    CHECK("Start with [POC 1 Guide](guides/" + GUIDES[1] + ") then [POC 1 Runbook](runbooks/" + RUNBOOKS[1] + ")."),
]
