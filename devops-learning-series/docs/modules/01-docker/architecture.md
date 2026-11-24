# Architecture

## 1. Where this repository fits in the learning journey

```mermaid
flowchart LR
    A["Application<br/>Development"] --> B["🐳 Dockerization<br/><b>docker-hands-on-poc</b><br/>(this repo)"]
    B --> C["⚙️ DevOps Practices<br/>devops-hands-on-poc"]
    C --> D["🔧 Jenkins + GitHub<br/>jenkins-github-integration-poc"]
    D --> E["🚀 Automated CI/CD<br/>end-to-end-cicd-pipeline-poc"]
    E --> F["Deployment"] --> G["Monitoring"]
    style B fill:#2496ed,color:#fff
```

| Repo | Produces | Used by the next repo as |
|---|---|---|
| **docker-hands-on-poc** | Dockerfile patterns, Compose, registry & tagging, deploy-with-health-check script | Every later repo containerizes its app the same way |
| devops-hands-on-poc | Branching, environments, config, monitoring, Kubernetes manifests | Jenkins/CI-CD repos deploy to these environments |
| jenkins-github-integration-poc | A running Jenkins wired to GitHub with webhooks | The CI/CD repo's pipeline runs on this Jenkins |
| end-to-end-cicd-pipeline-poc | Push → build → test → image → registry → deploy → health check → rollback | Ties everything together |

## 2. Docker architecture (Lab 01)
```mermaid
flowchart LR
    CLI["docker CLI"] -->|REST API| DAEMON["dockerd"]
    DAEMON --> CONTAINERD["containerd"] --> RUNC["runc"] --> KERNEL["Linux kernel<br/>namespaces + cgroups"]
    DAEMON <--> REG[("Registry")]
    DAEMON --> STORE[("images · volumes · networks")]
```

## 3. Application architecture by lab
| Lab | What runs |
|---|---|
| 01–03 | One container: `web` (Flask + gunicorn) |
| 04 | `web` + named volume `notes` |
| 05 | `web` + `redis` on user-defined network `appnet` |
| 06 | `nginx` → `web` ×N → `redis` (Compose, two networks, two volumes) |
| 07 | Local `registry:2` and/or Docker Hub |
| 08 | Multi-stage image deployed by `scripts/deploy.sh` with health check + rollback |

### Lab 06 – multi-container topology
```mermaid
flowchart LR
    U((User)) -->|:8080| NGINX
    subgraph frontend
        NGINX[nginx] --> WEB[web ×N]
    end
    subgraph backend
        WEB --> REDIS[(redis)]
    end
    REDIS --- RV[(redis-data)]
    WEB --- NV[(notes-data)]
```

## 4. Repository layout
```
docker-hands-on-poc/
├── app/                     # Sample Flask application (used in all labs)
│   ├── app.py
│   ├── tests/               # pytest unit tests
│   ├── requirements*.txt
│   ├── Dockerfile.basic     # Lab 02 – naive version
│   ├── Dockerfile           # Lab 02/03 – optimized, used by Compose
│   ├── Dockerfile.multistage# Lab 08 – tests inside the build
│   └── .dockerignore
├── compose/                 # Lab 06 – docker-compose.yml + nginx config
├── labs/01..08/             # Step-by-step guides
├── scripts/deploy.sh        # Lab 08 – deploy + health check + rollback
├── docs/                    # requirements, architecture, troubleshooting, interview Qs
├── .env.example             # template for compose/.env (real .env is git-ignored)
└── .gitignore / .gitattributes
```
