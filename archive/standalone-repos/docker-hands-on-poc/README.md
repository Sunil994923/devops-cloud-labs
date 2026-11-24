# 🐳 Docker Hands-On POC

> **Repo 1 of 4** in a practical learning journey from Docker basics to a complete automated CI/CD workflow.
> Beginner-friendly · runs 100% locally · free tools only.

```mermaid
flowchart LR
    A[App Development] --> B["🐳 Dockerization<br/><b>THIS REPO</b>"] --> C[DevOps Practices] --> D[Jenkins + GitHub] --> E[Automated CI/CD] --> F[Deployment] --> G[Monitoring]
    style B fill:#2496ed,color:#fff
```

| # | Repository | Focus |
|---|---|---|
| **1** | **docker-hands-on-poc** (you are here) | Images, containers, volumes, networks, Compose, registries |
| 2 | devops-hands-on-poc | Git workflows, environments, config, monitoring, Kubernetes |
| 3 | jenkins-github-integration-poc | Jenkins, webhooks, PR builds, Jenkinsfile |
| 4 | end-to-end-cicd-pipeline-poc | Push → test → image → registry → deploy → health check → rollback |

---

## 🎯 Learning objectives
By the end of this repo you can:
1. Explain Docker's architecture (Client, Daemon, containerd, runc, registry) and how containers differ from VMs.
2. Write optimized, secure Dockerfiles and explain image layers and the build cache.
3. Manage the full container lifecycle: run, inspect, debug, limit, restart and clean up.
4. Persist data with volumes and connect services with Docker networks.
5. Run a multi-container application (nginx + Flask ×N + Redis) with Docker Compose.
6. Tag and publish images to a local registry and to Docker Hub.
7. Build with multi-stage Dockerfiles and deploy with health checks and automatic rollback.

## 🧩 The sample application
A small Flask API in [`app/app.py`](app/app.py) that grows with the labs:

| Endpoint | Used in | Demonstrates |
|---|---|---|
| `GET /` | all labs | Greeting + **container hostname** (shows which replica answered) |
| `GET /health` | 02, 06, 08 | Docker `HEALTHCHECK`, deployment verification |
| `GET /info` | 03, 08 | Configuration via environment variables |
| `POST/GET /notes` | 04 | Persistent storage in a volume (`/data`) |
| `GET /visits` | 05, 06 | Container-to-container networking (Redis) |

## 🗺️ Labs (do them in order)
| Lab | Topic | Key commands |
|---|---|---|
| [01](labs/01-docker-fundamentals/README.md) | Architecture: Engine, Client, Daemon, images vs containers | `docker version`, `run`, `ps -a` |
| [02](labs/02-images-and-dockerfiles/README.md) | Dockerfiles, image layers, build cache, optimization | `docker build`, `history`, `inspect` |
| [03](labs/03-container-lifecycle/README.md) | Lifecycle & management: logs, exec, limits, restart policies | `logs`, `exec`, `stats`, `--restart` |
| [04](labs/04-volumes-and-storage/README.md) | Volumes, bind mounts, tmpfs, backup/restore | `-v`, `docker volume` |
| [05](labs/05-networking/README.md) | Bridge/host/none, DNS by name, isolation, port publishing | `docker network`, `-p` |
| [06](labs/06-docker-compose/README.md) | Docker Compose, multi-container app, scaling | `docker compose up/ps/logs/down` |
| [07](labs/07-registry-and-publishing/README.md) | Registries, Docker Hub, tagging strategy, publishing | `tag`, `push`, `pull`, `login` |
| [08](labs/08-build-and-deploy/README.md) | Multi-stage builds, deployment, health check, rollback | `scripts/deploy.sh` |

Every lab follows the same structure: **What → Why → How it works internally → Real-world usage → Hands-on steps → Expected output → Verification checklist → Common errors.**

---

## ⚡ Quick start
**Before you start:** check the [hardware, software and cost requirements](docs/requirements.md).

```bash
git clone https://github.com/Sunil994923/docker-hands-on-poc.git
cd docker-hands-on-poc

# 1. (optional) run the unit tests without Docker
cd app && python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt && pytest -v && cd ..

# 2. build and run a single container
docker build -t docker-poc:1.0 app
docker run -d --name web -p 5000:5000 docker-poc:1.0
curl http://localhost:5000/            # Windows PowerShell: curl.exe
docker rm -f web

# 3. full multi-container stack
cd compose && docker compose up -d --build
curl http://localhost:8080/visits
docker compose down -v
```

**Expected:**
```json
{"hostname":"3f2a9c1b7d4e","message":"Hello from Docker!","version":"1.0.0"}
{"served_by":"8b1e2f0c9a77","visits":1}
```

## 🏗️ Architecture
```mermaid
flowchart LR
    U((User)) -->|":8080"| NGINX[nginx]
    subgraph fe["frontend network"]
        NGINX --> WEB["web (Flask) ×N"]
    end
    subgraph be["backend network"]
        WEB --> REDIS[(redis)]
    end
    REDIS --- RV[(volume: redis-data)]
    WEB --- NV[(volume: notes-data)]
```
More diagrams, including how the four repos connect: [docs/architecture.md](docs/architecture.md)

## 📁 Repository structure
```
docker-hands-on-poc/
├── app/                      # Sample Flask app + tests + 3 Dockerfiles (basic → optimized → multi-stage)
├── compose/                  # docker-compose.yml + nginx reverse proxy config
├── labs/01..08/              # Step-by-step hands-on guides
├── scripts/deploy.sh         # Deploy with health check + automatic rollback
├── docs/
│   ├── requirements.md       # Hardware / software / cost – read first
│   ├── architecture.md       # Diagrams + how the 4 repos relate
│   ├── troubleshooting.md    # Systematic debugging guide
│   └── interview-questions.md
├── .env.example              # Template – copy to compose/.env (real .env is git-ignored)
└── .gitignore / .gitattributes
```

## 🔐 Security practices used here
- Non-root `USER` in images, read-only root filesystem demo, pinned base-image tags.
- `.dockerignore` keeps `.env`, `.git` and virtualenvs out of images.
- `.env` files are git-ignored; only `.env.example` is committed.
- Registry login uses **access tokens via stdin**, never passwords in files.

## 💰 Cost
Everything runs locally with free tools. The only optional external service is a **free Docker Hub account** (Lab 07 Part B). See the Docker Desktop licensing note in [docs/requirements.md](docs/requirements.md).

## 🛠️ Troubleshooting & interview prep
- [docs/troubleshooting.md](docs/troubleshooting.md) – decision tree + common errors
- [docs/interview-questions.md](docs/interview-questions.md) – 28 questions with answers, linked to labs

## ➡️ Next step
Continue with **Repo 2 – `devops-hands-on-poc`**: Git workflows, environments, configuration, monitoring and Kubernetes.
