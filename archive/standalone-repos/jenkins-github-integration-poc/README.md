# 🔧 Jenkins & GitHub Integration POC

> **Repo 3 of 4** in a practical learning journey from Docker basics to a complete automated CI/CD workflow.
> Run Jenkins locally, connect it to GitHub, and watch a `git push` automatically build, test and deploy an app.

```mermaid
flowchart LR
    A[App Development] --> B[Dockerization] --> C[DevOps Practices] --> D["🔧 Jenkins + GitHub<br/><b>THIS REPO</b>"] --> E[Automated CI/CD] --> F[Deployment] --> G[Monitoring]
    style D fill:#d33833,color:#fff
```

| # | Repository | Focus |
|---|---|---|
| 1 | docker-hands-on-poc | Images, containers, volumes, networks, Compose, registries |
| 2 | devops-hands-on-poc | Git workflows, environments, config, IaC, monitoring, Kubernetes |
| **3** | **jenkins-github-integration-poc** (you are here) | Jenkins, credentials, webhooks, PR builds, Jenkinsfile |
| 4 | end-to-end-cicd-pipeline-poc | Push → test → image → registry → deploy → health check → rollback (runs on *this* Jenkins) |

---

## 🎬 The complete flow this repo demonstrates
```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant GH as GitHub (private repo)
    participant R as smee relay
    participant J as Jenkins (local Docker)
    participant D as Docker host
    Dev->>GH: git push / open pull request
    GH->>R: webhook (push / pull_request)
    R->>J: POST /github-webhook/
    J->>GH: clone commit (credential: github-pat)
    J->>J: Setup Python → Lint → Unit Tests (JUnit report)
    J->>D: docker build jenkins-demo-app:<build>-<sha>
    alt branch == main (not a PR)
        J->>D: deploy container on :5001
        J->>D: health check /health
    end
    J->>GH: commit status ✔ / ✖ on the commit / PR
    Dev->>D: curl localhost:5001 → shows the pushed commit
```

## 🎯 Learning objectives
1. Install and configure Jenkins reproducibly (Docker, pre-installed plugins, persistent volume, backups).
2. Explain the architecture: controller, agents, executors, labels, jobs, builds, plugins, credentials.
3. Create Freestyle, Pipeline and Multibranch jobs; connect an agent; use all trigger types.
4. Integrate a **private** GitHub repo with least-privilege credentials.
5. Configure **webhooks** so every push triggers Jenkins automatically.
6. Build **pull requests** and report status checks back to GitHub.
7. Write and explain a declarative **Jenkinsfile** for build, test and basic deployment.
8. Use build history and logs to troubleshoot failures.

## 🗺️ Modules
| # | Module | Hands-on |
|---|---|---|
| 00 | [Requirements & cost](docs/00-requirements.md) | – |
| 01 | [Installation & initial configuration](docs/01-installation-and-setup.md) | `docker compose up`, setup wizard, security, backup |
| 02 | [Architecture & components](docs/02-architecture-and-components.md) | Concepts + diagrams |
| 03 | [Jobs, agents, triggers & pipelines](docs/03-jobs-agents-triggers.md) | Freestyle vs Pipeline, 6 example pipelines, inbound agent, cron |
| 04 | [GitHub credentials & secure configuration](docs/04-github-credentials.md) | Fine-grained PAT, Jenkins Credentials, masking |
| 05 | [Webhooks: auto-trigger on push](docs/05-webhooks-auto-trigger.md) | smee relay, webhook secret, **push → pipeline demo** |
| 06 | [Pull request builds](docs/06-pull-request-builds.md) | Multibranch, PR status checks, merge → deploy |
| 07 | [Jenkinsfile explained](docs/07-jenkinsfile-explained.md) | Line-by-line, quoting rules, linting |
| 08 | [Build, test & basic deployment](docs/08-build-test-deploy.md) | Deploy to :5001, break each stage on purpose |
| 09 | [Build history, logs & troubleshooting](docs/09-build-history-logs-troubleshooting.md) | Decision tree + common errors |

## ⚡ Quick start
```bash
git clone https://github.com/Sunil994923/jenkins-github-integration-poc.git
cd jenkins-github-integration-poc
cp .env.example .env
docker compose up -d --build                                   # ~3-5 min first time
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
# open http://localhost:8080 → unlock → "Select plugins" → None → create admin user
```
Then follow Modules 04 → 05 to connect GitHub and trigger builds by pushing.

**Expected end state** after a push to `main`:
```bash
curl http://localhost:5001/
{"git_commit":"d0e1a94","jenkins_build":"3","message":"Deployed by Jenkins!","service":"jenkins-demo-app","version":"3-d0e1a94"}
```

## 📁 Structure
```
jenkins-github-integration-poc/
├── Jenkinsfile                 # main pipeline: checkout → python → lint → test → image → deploy → verify
├── docker-compose.yml          # Jenkins controller (+ optional agent, smee webhook relay)
├── jenkins/
│   ├── Dockerfile              # Jenkins LTS + Python + Docker CLI + kubectl + plugins
│   ├── plugins.txt             # plugins as code
│   └── agent/Dockerfile        # inbound agent with Python
├── pipelines/01..06-*.groovy   # progressive learning pipelines (paste into Pipeline jobs)
├── app/                        # Calculator Flask service + pytest tests + Dockerfile
├── scripts/                    # deploy_local.sh, health_check.sh (called by the Jenkinsfile)
├── docs/                       # modules 00-09 + interview questions
└── .env.example                # local settings template (.env is git-ignored)
```

## 🔐 Security practices
- GitHub access via a **fine-grained, repo-scoped, expiring PAT** stored only in **Jenkins Credentials** (ID `github-pat`).
- Webhook payloads verified with a **shared secret** (HMAC).
- Secrets used with single-quoted `sh` steps → masked, never Groovy-interpolated.
- `.env`, backups (`*.tar.gz`) and keys are git-ignored; Jenkins runs as the non-root `jenkins` user.
- Documented trade-off: the Docker socket mount is root-equivalent – local lab only.

## 💰 Cost
Free. Jenkins, plugins and builds run locally. **smee.io** (free, no account) is optional; SCM polling works with no external service at all.

## ✅ Validated
The `Jenkinsfile` and all six `pipelines/*.groovy` files pass Jenkins' declarative linter. The main pipeline has been run end to end on the image built from `jenkins/`: 8/8 tests passed, the image was built, then deployed to :5001 and health-checked.

## ➡️ Next step
**Repo 4 – `end-to-end-cicd-pipeline-poc`**: on this Jenkins, add code-quality gates, a container registry, Kubernetes deployment, health checks, failure handling and rollback.
