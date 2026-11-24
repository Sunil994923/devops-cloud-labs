# POC 1 — Docker

> **POC 1 of 4** · Containerize a Python app: images, layers, lifecycle, volumes, networking, Compose, registries, multi-stage builds, deploy with automatic rollback. Fully local · free tools only.

**Previous:** — · **Next:** [02-devops-poc](../02-devops-poc/README.md) · [Series home](../README.md)

## Overview

Hands-on Docker from first principles to a deployable image. You build and run everything on your laptop with Docker Desktop; Docker Hub appears only in optional Part B exercises.

## Project scope

- Flask sample API (`app/`) with health, notes (volume), and visits (Redis) endpoints
- Three Dockerfiles: basic → optimized → multi-stage
- Compose stack: nginx + Flask ×N + Redis
- Local registry publish; optional Docker Hub (Part B)
- `scripts/deploy.sh` with health check and automatic rollback
- Labs under `labs/01`–`08/` mirroring the guide modules

## Prerequisites

- Windows 10/11 with Docker Desktop (WSL 2) and Git Bash
- No prior Docker experience required
- Lab copy at `C:\Sunil\devops-labs\01-docker-poc` (see [series quick start](../README.md#quick-start))

## Quick start

```bash
# From your lab copy (not inside the monorepo git init flow)
cd C:/Sunil/devops-labs/01-docker-poc

cd app && python -m venv .venv && source .venv/Scripts/activate
pip install -r requirements-dev.txt && pytest -v && cd ..

docker build -t docker-poc:1.0 app
docker run -d --name web -p 5000:5000 docker-poc:1.0
curl http://localhost:5000/
docker rm -f web

cd compose && docker compose up -d --build
curl http://localhost:8080/visits
docker compose down -v
```

Read the **guide** first for concepts, then execute commands from the **runbook**.

| Document | Link |
|----------|------|
| Guide | [../docs/guides/POC-1-Guide-Docker.md](../docs/guides/POC-1-Guide-Docker.md) ([PDF](../docs/guides/POC-1-Guide-Docker.pdf)) |
| Runbook | [../docs/runbooks/POC-1-Runbook-Docker.md](../docs/runbooks/POC-1-Runbook-Docker.md) ([PDF](../docs/runbooks/POC-1-Runbook-Docker.pdf)) |

## Step-by-step

Follow the guide and runbook above. In-repo supplements:

| Resource | Path |
|----------|------|
| Requirements | [docs/requirements.md](docs/requirements.md) |
| Architecture | [docs/architecture.md](docs/architecture.md) |
| Labs | [labs/](labs/) |

## Validation

```bash
docker build -q -t docker-poc:1.0 app
docker build -q -f app/Dockerfile.multistage -t docker-poc:2.0.0 app
bash scripts/deploy.sh docker-poc:1.0
```

Confirm rollback by deploying a bad image; see guide § validation and runbook expected output.

## Troubleshooting

- [docs/troubleshooting.md](docs/troubleshooting.md)
- Guide PDF troubleshooting section
- Runbook “expected output” blocks after each step


## Markdown modules

All learning notes for this POC also appear in the series hub: [../docs/modules/01-docker/](../docs/modules/01-docker/) — full index: [../docs/README.md](../docs/README.md).

## Next

Continue with [02-devops-poc](../02-devops-poc/README.md) — Git workflows, environments, IaC, monitoring, and Kubernetes fundamentals.

**Previous:** — · **Next:** [02-devops-poc](../02-devops-poc/README.md) · [Series home](../README.md)