# Module 01 – DevOps Fundamentals & Lifecycle

**Level:** Beginner · **Time:** ~30 min (reading + one hands-on walkthrough)

## Learning objectives
- Define DevOps and explain the problem it solves.
- Walk through the DevOps lifecycle and map each phase to a file in this repo.
- Explain how developers and operations collaborate on one change, end to end.

---

## 1. What is DevOps?
DevOps is a **culture + set of practices + tooling** that brings **Dev**elopment (build features) and **Op**eration**s** (keep systems running) together, so software is delivered **faster, more often and more reliably**.

## 2. Why is it required?
| Before DevOps ("wall of confusion") | With DevOps |
|---|---|
| Devs "throw code over the wall" to Ops | One team owns the service from code to production |
| Big, risky releases every few months | Small, frequent, low-risk releases |
| Manual servers, manual deploy steps | Everything automated and in Git (code, config, infra, pipelines) |
| "It works on my machine" | Same container image in every environment |
| Problems found by customers | Monitoring + alerts find problems first |
| Blame after outages | Blameless post-mortems, continuous improvement |

## 3. How it works – the lifecycle (∞ loop)
```mermaid
flowchart LR
    P[Plan] --> C[Code] --> B[Build] --> T[Test] --> R[Release] --> D[Deploy] --> O[Operate] --> M[Monitor]
    M -. feedback .-> P
```

| Phase | What happens | Where in this repo |
|---|---|---|
| **Plan** | Issues, user stories, priorities | GitHub Issues, PR template [`.github/pull_request_template.md`](../../../02-devops-poc/.github/pull_request_template.md) |
| **Code** | Branch, commit, review | [Module 02 – Git workflows](02-git-github-workflows.md) |
| **Build** | Compile/package into an artifact (image) | [`scripts/build.sh`](../../../02-devops-poc/scripts/build.sh), [`app/Dockerfile`](../../../02-devops-poc/app/Dockerfile) |
| **Test** | Lint, unit tests – automatically | [`app/tests/`](../../../02-devops-poc/app/tests), [`.github/workflows/ci.yml`](../../../02-devops-poc/.github/workflows/ci.yml) |
| **Release** | Version + tag the artifact | [`VERSION`](../../../02-devops-poc/VERSION), image tag `1.0.0-<git-sha>` |
| **Deploy** | Same artifact to dev → qa → prod | [`scripts/deploy.sh`](../../../02-devops-poc/scripts/deploy.sh), [`k8s/overlays/`](../../../02-devops-poc/k8s/overlays) |
| **Operate** | Config, scaling, infrastructure | [`environments/`](../../../02-devops-poc/environments), [`infra/terraform/`](../../../02-devops-poc/infra/terraform) |
| **Monitor** | Metrics, logs, alerts | [`monitoring/`](../../../02-devops-poc/monitoring) |

### Key principles (CALMS)
- **C**ulture – shared ownership, blameless.
- **A**utomation – if you do it twice, script it.
- **L**ean – small batches, remove waste and waiting.
- **M**easurement – measure everything (see DORA below).
- **S**haring – docs, runbooks, knowledge in the repo.

### How success is measured – DORA metrics
| Metric | Meaning | Elite teams |
|---|---|---|
| Deployment frequency | How often you deploy to prod | On demand, many per day |
| Lead time for changes | Commit → running in prod | < 1 day |
| Change failure rate | % of deployments causing incidents | 0–15 % |
| Time to restore service | How fast you recover | < 1 hour |

## 4. Real-world usage
Netflix, Amazon and most SaaS companies deploy hundreds of times per day using exactly these building blocks: Git-based workflow → CI → immutable artifacts → automated deploys → monitoring → fast rollback.

---

## 5. Hands-on: one change, from developer to operations
This walkthrough touches every phase. Commands are explained in detail in later modules.

```bash
# PLAN: open a GitHub issue "Add environment name to greeting" (via GitHub UI)

# CODE (Dev)
git switch -c feature/greeting-env
# edit app/app.py - e.g. change "Task Tracker API" to "Task Tracker API (DevOps POC)"
#   and update the assertion in app/tests/test_app.py::test_index accordingly
cd app && python -m pytest -q && cd ..                  # TEST locally
git commit -am "feat: show POC name in greeting"
git push -u origin feature/greeting-env                # CI runs automatically (GitHub Actions tab)

# REVIEW: open a Pull Request, CI must be green, teammate approves, merge to main

# BUILD + RELEASE (automation)
git switch main && git pull
./scripts/build.sh                                     # devops-poc-app:1.0.0-<sha>

# DEPLOY (Ops - but fully scripted)
./scripts/deploy.sh dev                                # verify in dev
./scripts/deploy.sh qa                                 # promote SAME image to qa

# MONITOR
docker compose -f monitoring/docker-compose.monitoring.yml up -d
# open http://localhost:3000 -> dashboard "DevOps POC - Task Tracker"
```
**What to notice:** the developer never logged into a server, and operations never edited code. Both worked through **Git + automation**. That is DevOps.

## 6. Verification
- [ ] You can draw the lifecycle loop and name one tool per phase.
- [ ] You can explain "build once, deploy many".
- [ ] You can name the four DORA metrics.

➡️ Next: [Module 02 – Git & GitHub Workflows](02-git-github-workflows.md)
