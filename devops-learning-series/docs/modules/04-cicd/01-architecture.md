# Architecture – How Everything Connects

## 1. The four repositories as one learning journey
```mermaid
flowchart LR
    A["💻 Application<br/>Development"] --> B["🐳 Dockerization<br/><i>01-docker-poc</i>"]
    B --> C["⚙️ DevOps Practices<br/><i>02-devops-poc</i>"]
    C --> D["🔧 Jenkins + GitHub<br/><i>03-jenkins-poc</i>"]
    D --> E["🚀 Automated CI/CD<br/><b>04-cicd-poc</b>"]
    E --> F["📦 Deployment<br/>Docker / Kubernetes"]
    F --> G["📈 Monitoring<br/>health checks · Prometheus"]
    style E fill:#27ae60,color:#fff
```

| Concept used in this pipeline | Learned in | Where it appears here |
|---|---|---|
| Optimized Dockerfile, non-root user, HEALTHCHECK, build args | Repo 1, Labs 02 & 08 | [`app/Dockerfile`](../../../04-cicd-poc/app/Dockerfile) |
| Tagging strategy, registries, push/pull | Repo 1, Lab 07 | Stages 7 & 8 |
| Deploy with health check + rollback (script version) | Repo 1, Lab 08 | [`scripts/deploy_docker.sh`](../../../04-cicd-poc/scripts/deploy_docker.sh), [`rollback_docker.sh`](../../../04-cicd-poc/scripts/rollback_docker.sh) |
| Branching, PRs, build once / deploy many, smoke tests | Repo 2, Modules 02–03 | `isDeployable()`, [`health_check.sh`](../../../04-cicd-poc/scripts/health_check.sh) |
| Kubernetes Deployment, Service, probes, rollout undo | Repo 2, Module 08 | [`k8s/`](../../../04-cicd-poc/k8s), [`deploy_k8s.sh`](../../../04-cicd-poc/scripts/deploy_k8s.sh), [`rollback_k8s.sh`](../../../04-cicd-poc/scripts/rollback_k8s.sh) |
| Metrics & monitoring | Repo 2, Module 06 | `/metrics`, [`monitoring/`](../../../04-cicd-poc/monitoring) |
| Jenkins in Docker, credentials, webhooks, PR builds, Jenkinsfile | Repo 3 | [`Jenkinsfile`](../../../04-cicd-poc/Jenkinsfile) runs on that Jenkins |

## 2. End-to-end flow
```mermaid
flowchart TB
    DEV["Developer"] -->|git push| GH[("GitHub<br/>private repo")]
    GH -->|webhook via smee| J["Jenkins<br/>(Repo 3 container)"]
    subgraph PIPE["Jenkinsfile"]
        S1["1 Checkout"] --> S2["2 Install deps"] --> S3["3 Build"] --> S4["4 Unit tests<br/>+ coverage ≥ 80%"]
        S4 --> S5["5 Quality gates<br/>flake8 · bandit · hadolint · kubeconform"]
        S5 --> S6["6 Docker build"] --> S7["7 Tag<br/>1.0.0-N-sha · sha-x · latest"] --> S8["8 Push"]
        S8 --> S9["9 Deploy"] --> S10{"10 Health check<br/>+ smoke + version"}
        S10 -- fail --> S12["11/12 Failure handling<br/>→ automatic rollback"]
    end
    J --> S1
    S8 --> REG[("Registry<br/>localhost:5000 or Docker Hub")]
    S9 -->|docker| HOST["Container :8000"]
    S9 -->|kubernetes| K8S["Deployment (2 Pods)<br/>Service :30090"]
    REG -. pull .-> HOST & K8S
    HOST & K8S -->|/metrics| PROM["Prometheus"]
    J -->|commit status ✔/✖| GH
```

## 3. Where things run (local machine)
```mermaid
flowchart LR
    subgraph DD["Docker host (Docker Desktop / Engine)"]
        JEN["jenkins container<br/>Python · Docker CLI · kubectl"]
        REGC["local-registry :5000"]
        APP["cicd-demo-app :8000"]
        PROMC["prometheus :9091 (optional)"]
        subgraph K["Kubernetes (optional)"]
            NS["namespace cicd-demo<br/>Deployment · Service · ConfigMap"]
        end
    end
    JEN -- "docker.sock" --> REGC & APP
    JEN -- "kubeconfig credential" --> K
```
- Jenkins uses the **host's Docker daemon** through the socket, so `localhost:5000` (registry) and published ports are those of the host.
- Inside the Jenkins container the host is reached as `host.docker.internal` (health checks).
- Kubernetes health checks use `kubectl port-forward`, which works on any cluster type.

## 4. Repository layout
```
04-cicd-poc/
├── Jenkinsfile                       # the 12-stage pipeline
├── VERSION                           # semantic version → image tag prefix
├── app/                              # Inventory API, tests, Dockerfile, setup.cfg (tool config)
├── k8s/                              # namespace, configmap, deployment (IMAGE_PLACEHOLDER), service
├── scripts/                          # deploy/rollback for docker & k8s, health_check.sh
├── infra/docker-compose.registry.yml # local registry:2
├── monitoring/                       # Prometheus scraping the deployed app
├── .github/workflows/                # optional GitHub Actions + GitHub Secrets demo
└── docs/                             # setup, stages, deployment, rollback, troubleshooting, interview Qs
```
