# Docker Hands-On POC

> **Repo 1 of 4** · Containerize a Python app locally: images, layers, lifecycle, volumes, networking, Compose, registries, multi-stage builds, deploy with automatic rollback.
> Fully local · free tools only · no cloud account required.

**Previous:** — · **Next:** [devops-hands-on-poc](https://github.com/Sunil994923/devops-hands-on-poc)

## Learning path

| # | Repository | Focus |
|---|---|---|
| **1** | **[docker-hands-on-poc](https://github.com/Sunil994923/docker-hands-on-poc)** (you are here) | Images, containers, volumes, networks, Compose, registries, deploy + rollback |
| 2 | [devops-hands-on-poc](https://github.com/Sunil994923/devops-hands-on-poc) | Git workflows, environments, IaC, monitoring, Kubernetes |
| 3 | [jenkins-github-integration-poc](https://github.com/Sunil994923/jenkins-github-integration-poc) | Jenkins + local Git server (GitHub optional Part B) |
| 4 | [end-to-end-cicd-pipeline-poc](https://github.com/Sunil994923/end-to-end-cicd-pipeline-poc) | 12-stage CI/CD with health checks and rollback |

## Overview

Hands-on Docker from first principles to a deployable image. You build and run everything on your laptop with Docker Desktop; Docker Hub is optional in one exercise.

## Project scope

- Flask sample API (`app/`) with health, notes (volume) and visits (Redis) endpoints
- Three Dockerfiles: basic → optimized → multi-stage
- Compose stack: nginx + Flask ×N + Redis
- Local registry publish; optional Docker Hub (Part B)
- `scripts/deploy.sh` with health check and automatic rollback

## Documents

| Document | Location | Purpose |
|---|---|---|
| Guide PDF | [`docs/POC-1-Docker-Fundamentals-to-Deployment.pdf`](docs/POC-1-Docker-Fundamentals-to-Deployment.pdf) | Theory, every file explained, validation, interview questions (~29 pages) |
| Runbook PDF | [`docs/Runbook-POC-1-Docker-HandsOn.pdf`](docs/Runbook-POC-1-Docker-HandsOn.pdf) | Step-by-step commands with real terminal output (~14 pages) |
| Local source of truth | `C:\Sunil\devops-poc-guides\` | Generator + `reference-solution\01-docker-poc` |

Also in this repo: [`docs/requirements.md`](docs/requirements.md), [`docs/architecture.md`](docs/architecture.md), [`docs/troubleshooting.md`](docs/troubleshooting.md), [`docs/interview-questions.md`](docs/interview-questions.md), and labs under [`labs/`](labs/).

## Prerequisites

- Windows 10/11 with Docker Desktop (WSL 2) and Git for Windows / Git Bash
- No prior Docker knowledge required
- See [docs/requirements.md](docs/requirements.md) for hardware and cost notes

## Quick start

```bash
git clone https://github.com/Sunil994923/docker-hands-on-poc.git
cd docker-hands-on-poc

# optional: unit tests without Docker
cd app && python -m venv .venv && . .venv/Scripts/activate   # Git Bash: . .venv/bin/activate
pip install -r requirements-dev.txt && pytest -v && cd ..

# single container
docker build -t docker-poc:1.0 app
docker run -d --name web -p 5000:5000 docker-poc:1.0
curl.exe http://localhost:5000/
docker rm -f web

# Compose stack
cd compose && docker compose up -d --build
curl.exe http://localhost:8080/visits
docker compose down -v
```

Working folder used in the PDFs: `C:\Sunil\devops-labs\01-docker-poc` (copy this repo there if you follow the guide from scratch).

## Step-by-step

Follow the **guide PDF** and **runbook PDF** in [`docs/`](docs/). Lab folders mirror the same path:

| Lab | Topic |
|---|---|
| [01](labs/01-docker-fundamentals/README.md) | Architecture, first containers |
| [02](labs/02-images-and-dockerfiles/README.md) | Dockerfiles, layers, build cache |
| [03](labs/03-container-lifecycle/README.md) | Lifecycle, logs, limits, restart |
| [04](labs/04-volumes-and-storage/README.md) | Volumes and bind mounts |
| [05](labs/05-networking/README.md) | Networks and DNS by name |
| [06](labs/06-docker-compose/README.md) | Multi-container Compose |
| [07](labs/07-registry-and-publishing/README.md) | Local registry; Docker Hub optional |
| [08](labs/08-build-and-deploy/README.md) | Multi-stage build, deploy + rollback |

## Validation

```bash
docker build -q -t docker-poc:1.0 app
docker build -q -f app/Dockerfile.multistage -t docker-poc:2.0.0 app
bash scripts/deploy.sh docker-poc:1.0
# wait for healthy, then simulate a bad release and confirm rollback:
docker tag alpine:3.20 docker-poc:bad
HEALTH_RETRIES=5 bash scripts/deploy.sh docker-poc:bad   # should fail and roll back
```

## Troubleshooting

- [docs/troubleshooting.md](docs/troubleshooting.md)
- Guide PDF §7 and Runbook expected-output sections

## Next

Continue with **Repo 2**: [devops-hands-on-poc](https://github.com/Sunil994923/devops-hands-on-poc) — Git workflows, environments, Terraform, Prometheus/Grafana, Kubernetes.

**Previous:** — · **Next:** [devops-hands-on-poc](https://github.com/Sunil994923/devops-hands-on-poc)
