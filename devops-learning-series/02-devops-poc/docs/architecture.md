# Architecture

## 1. Position in the learning journey
```mermaid
flowchart LR
    A[App Development] --> B["🐳 Dockerization<br/>docker-hands-on-poc"] --> C["⚙️ DevOps Practices<br/><b>devops-hands-on-poc</b>"] --> D["🔧 Jenkins + GitHub<br/>jenkins-github-integration-poc"] --> E["🚀 CI/CD<br/>end-to-end-cicd-pipeline-poc"] --> F[Deployment] --> G[Monitoring]
    style C fill:#f39c12,color:#fff
```
| Takes from Repo 1 | Gives to Repos 3 & 4 |
|---|---|
| Multi-stage Dockerfile with test gate, Compose, tagging, health checks | Branching model, environment/config strategy, smoke tests, Prometheus metrics, Kubernetes Deployment/Service/probes/rollback |

## 2. How Dev and Ops work together in this repo
```mermaid
flowchart LR
    subgraph DEV["Development"]
        DEVR["Developer"] -->|"feature branch + PR"| GH[("GitHub")]
        GH -->|"push / PR"| CI["GitHub Actions CI<br/>lint · test · image build"]
    end
    subgraph OPS["Operations (automated)"]
        BUILD["scripts/build.sh<br/>image 1.0.0-&lt;sha&gt;"] --> DEVENV["dev<br/>:8001"]
        BUILD --> QA["qa<br/>:8002"]
        BUILD --> PROD["prod<br/>:8003"]
        TF["Terraform<br/>infra/terraform"] -.-> IAC["IaC-managed containers<br/>:9101+"]
        K8S["kubectl apply -k<br/>k8s/overlays/*"] --> CLUSTER["Kubernetes<br/>devops-dev / qa / prod"]
    end
    subgraph MON["Monitoring"]
        PROM["Prometheus"] --> GRAF["Grafana"]
        PROM --> ALERT["Alert rules"]
    end
    CI -->|"green main"| BUILD
    DEVENV & QA & PROD -->|"/metrics"| PROM
    ALERT -. "feedback: incidents, post-mortems" .-> DEVR
```

## 3. Runtime topology (Compose)
```mermaid
flowchart TB
    subgraph net["docker network: devops-net"]
        D["devops-dev-app-1<br/>alias app-dev"]
        Q["devops-qa-app-1<br/>alias app-qa"]
        P["devops-prod-app-1<br/>alias app-prod"]
        PR["prometheus :9090"]
        GF["grafana :3000"]
    end
    PR --> D & Q & P
    GF --> PR
    H((Host)) -->|8001| D
    H -->|8002| Q
    H -->|8003| P
```

## 4. Kubernetes topology (Module 08)
```mermaid
flowchart LR
    U((User)) -->|"NodePort 30081"| S1
    subgraph ns1["namespace devops-dev"]
        S1["Service devops-poc-app"] --> P1["Pod"]
        CM1["ConfigMap"] -.-> P1
    end
    subgraph ns3["namespace devops-prod"]
        S3["Service :30083"] --> P3a["Pod"] & P3b["Pod"] & P3c["Pod"]
        CM3["ConfigMap"] -.-> P3a
        SEC["Secret devops-poc-secrets"] -.-> P3a
    end
```

## 5. Repository layout
```
devops-hands-on-poc/
├── .github/
│   ├── workflows/ci.yml            # GitHub Actions: lint, test, build, smoke test
│   └── pull_request_template.md
├── app/                            # Task Tracker API (Flask) + tests + Dockerfile
│   ├── app.py  config.py  logging_config.py  metrics.py
│   └── tests/
├── environments/                   # dev/qa/prod *.env.example (real *.env git-ignored)
├── docker-compose.yml              # one file, three environments
├── scripts/                        # build.sh, deploy.sh, smoke_test.sh, status.sh
├── infra/terraform/                # IaC with the local Docker provider
├── monitoring/                     # Prometheus, alert rules, Grafana provisioning + dashboard
├── k8s/                            # Kustomize base + dev/qa/prod overlays
├── docs/                           # Modules 00–08, architecture, troubleshooting, interview Qs
└── VERSION
```
