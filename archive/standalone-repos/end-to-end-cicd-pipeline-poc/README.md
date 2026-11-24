# 🚀 End-to-End CI/CD Pipeline POC

> **Repo 4 of 4** – the capstone that connects everything: **GitHub → Jenkins → tests & quality gates → Docker image → registry → deployment (Docker or Kubernetes) → health checks → automatic rollback → monitoring.**
> Runs 100% locally with free tools.

```mermaid
flowchart LR
    A[App Development] --> B[Dockerization] --> C[DevOps Practices] --> D[Jenkins + GitHub] --> E["🚀 Automated CI/CD<br/><b>THIS REPO</b>"] --> F[Deployment] --> G[Monitoring]
    style E fill:#27ae60,color:#fff
```

| # | Repository | What it contributes here |
|---|---|---|
| 1 | docker-hands-on-poc | Dockerfile patterns, tagging, registries, deploy-with-rollback script |
| 2 | devops-hands-on-poc | Branching, environments, smoke tests, Kubernetes, monitoring |
| 3 | jenkins-github-integration-poc | **The Jenkins instance this pipeline runs on**, credentials, webhooks, PR builds |
| **4** | **end-to-end-cicd-pipeline-poc** (you are here) | The complete automated workflow |

---

## 🎬 The pipeline
```mermaid
flowchart LR
    GH[("GitHub push")] -->|webhook| C1
    subgraph Jenkins["Jenkinsfile"]
        C1["1 Checkout"] --> C2["2 Install deps"] --> C3["3 Build artifact"] --> C4["4 Unit tests<br/>coverage ≥ 80%"]
        C4 --> C5["5 Quality gates ∥<br/>flake8 · bandit<br/>hadolint · kubeconform"]
        C5 --> C6["6 Docker build"] --> C7["7 Tag"] --> C8["8 Push"]
        C8 --> C9["9 Deploy<br/>docker | kubernetes"] --> C10{"10 Health +<br/>smoke + version"}
        C10 -- ✖ --> C11["11 Failure handling"] --> C12["12 Rollback"]
    end
    C8 --> REG[("Registry")]
    C10 -- ✔ --> LIVE["✅ Live"]
    C12 --> PREV["↩️ Previous version live"]
```

| # | Stage | Implementation |
|---|---|---|
| 1 | Source checkout from GitHub | `checkout scm` with the `github-pat` credential, tag `<semver>-<build>-<sha>` |
| 2 | Dependency installation | venv + pinned `requirements-dev.txt` |
| 3 | Application build | `compileall` + versioned `.tar.gz` artifact (archived, fingerprinted) |
| 4 | Unit testing | pytest + JUnit report + coverage report, **fails below 80 %** |
| 5 | Code quality & validation | **parallel:** flake8 (warnings-ng), bandit SAST, hadolint, kubeconform |
| 6 | Docker image creation | build args → version/commit/build visible at `GET /` |
| 7 | Image tagging | `1.0.0-12-a1b2c3d` (immutable), `sha-a1b2c3d`, `latest` |
| 8 | Publish to registry | local `registry:2` (default) or Docker Hub with `registry-credentials` |
| 9 | Automated deployment | local Docker server (:8000) **or** Kubernetes rolling update (:30090) |
| 10 | Post-deployment health checks | `/health` polling, smoke tests, running-version verification |
| 11 | Deployment failure handling | `post { failure }` handlers, timeouts, archived diagnostics, clear status |
| 12 | Rollback | automatic (previous image / `kubectl rollout undo`) + manual `ROLLBACK_TO_TAG` |

### Pipeline parameters
| Parameter | Default | Purpose |
|---|---|---|
| `DEPLOY_TARGET` | `docker` | `docker` or `kubernetes` |
| `REGISTRY` | `localhost:5000` | or `docker.io/<user>` |
| `SIMULATE_BAD_RELEASE` | `false` | builds an image whose `/health` fails → demonstrates automatic rollback |
| `ROLLBACK_TO_TAG` | *(empty)* | manual rollback: deploy an existing tag, skip the build |

## 🎯 Learning objectives
1. Explain every stage of a production-style CI/CD pipeline and why it exists.
2. Enforce quality with tests, coverage and security/lint/manifest gates.
3. Produce traceable, immutable images and publish them to a registry.
4. Deploy automatically to a Docker host or Kubernetes, with zero-downtime rolling updates.
5. Verify deployments and **roll back automatically** when verification fails.
6. Explain how this ties together Docker, DevOps practices, Jenkins and GitHub.

## 🗺️ Modules
| # | Module |
|---|---|
| 00 | [Requirements & cost](docs/00-requirements.md) |
| 01 | [Architecture – how all 4 repos connect](docs/01-architecture.md) |
| 02 | [Setup: registry, Jenkins job, webhook, credentials, kubeconfig](docs/02-setup.md) |
| 03 | [The 12 pipeline stages explained](docs/03-pipeline-stages.md) |
| 04 | [Registry & tagging](docs/04-registry-and-tagging.md) |
| 05 | [Deployment: Docker & Kubernetes](docs/05-deployment-docker-and-kubernetes.md) |
| 06 | [Health checks, failure handling & rollback (demos)](docs/06-health-checks-failure-rollback.md) |
| 07 | [Monitoring the deployment](docs/07-monitoring.md) |
| 08 | [Optional: GitHub Actions & GitHub Secrets](docs/08-github-actions-and-secrets.md) |
| – | [Troubleshooting](docs/troubleshooting.md) · [Interview questions](docs/interview-questions.md) |

## ⚡ Quick start
**Prerequisite:** Jenkins from `jenkins-github-integration-poc` running, with the `github-pat` credential.
```bash
git clone https://github.com/Sunil994923/end-to-end-cicd-pipeline-poc.git
cd end-to-end-cicd-pipeline-poc
docker compose -f infra/docker-compose.registry.yml up -d        # local registry on :5000
```
In Jenkins: **New Item → `end-to-end-cicd` → Pipeline → Pipeline script from SCM** (this repo, `github-pat`, `*/main`) → **Build Now** ([details](docs/02-setup.md)).

**Expected:**
```
Required test coverage of 80% reached. Total coverage: 97.92%
Summary: 4 resources found parsing stdin - Valid: 4, Invalid: 0, Errors: 0, Skipped: 0
1.0.0-2-3fce1da: digest: sha256:a2f5ff26... size: 856
    PASS running version = 1.0.0-2-3fce1da
==> HEALTHY
✅ Deployed localhost:5000/cicd-demo-app:1.0.0-2-3fce1da to docker and verified it.
```
```bash
curl http://localhost:8000/
{"build":"2","environment":"docker","git_commit":"3fce1da","service":"cicd-demo-app","version":"1.0.0-2-3fce1da"}
```
Then run the **bad release demo**: Build with Parameters → ✅ `SIMULATE_BAD_RELEASE` → see the automatic rollback ([Module 06](docs/06-health-checks-failure-rollback.md)).

## 📁 Structure
```
├── Jenkinsfile                        # 12-stage pipeline
├── VERSION                            # semantic version
├── app/                               # Inventory API + tests + Dockerfile + tool config (setup.cfg)
├── k8s/                               # namespace, configmap, deployment, service
├── scripts/                           # deploy_docker / deploy_k8s / rollback_* / health_check
├── infra/docker-compose.registry.yml  # local registry
├── monitoring/                        # Prometheus scraping the deployed app
├── .github/workflows/                 # optional Actions workflow (GitHub Secrets demo)
└── docs/                              # modules 00-08, troubleshooting, interview questions
```

## ✅ Validated
Run on the Jenkins image from Repo 3 with the Docker target:
| Scenario | Result |
|---|---|
| Quality gate | First run **failed at bandit (B104)** → fixed in code |
| Normal release | ✅ all 12 stages, image pushed with 3 tags, deployed, verified |
| `SIMULATE_BAD_RELEASE` | `/health` 500 ×15 → **automatic rollback** to the previous tag → re-verified → build FAILURE with a clear message |
| `ROLLBACK_TO_TAG` | build stages skipped, old tag redeployed and verified |

The Kubernetes manifests pass `kubeconform -strict`. The Kubernetes deployment path follows the same scripts but needs a local cluster, which you enable yourself (see [Module 02](docs/02-setup.md), Step 6).

## 🔐 Security & cost
- No secrets in Git: GitHub token, registry token and kubeconfig live in **Jenkins Credentials** (or **GitHub Secrets** for the optional workflow); `.env`, kubeconfigs and deployment state are git-ignored.
- Registry logins are scoped to the build (`DOCKER_CONFIG` in the workspace) and logged out in `finally`.
- Non-root containers, resource limits, SAST and Dockerfile linting in every build.
- **Cost: $0.** Local registry, local Jenkins, local Docker/Kubernetes. Docker Hub and GitHub Actions are optional free-tier extras.

🎓 **Journey complete:** you can now build, containerize, test, publish, deploy, verify, roll back and monitor an application automatically, and explain every step.
