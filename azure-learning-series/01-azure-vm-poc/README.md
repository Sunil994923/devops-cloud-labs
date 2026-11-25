# POC-1 · Azure VM: end-to-end infrastructure and deployment

> **POC 1** of the [Azure Learning Series](../README.md) · Next: `02-azure-load-balancer-appgw` (planned)

Build a single Ubuntu VM in Azure, secure it, install Docker, and host a multi-container application behind a reverse proxy with optional HTTPS. Then operate it: monitor it, back it up, restore it, keep costs down, and tear it all down.

**Application-independent:** the bundled [sample app](sample-app/) (web + worker + queue + database) exists to exercise the platform. Replace it with your own app by following [bring-your-own-app.md](docs/bring-your-own-app.md): layers 1–3 stay unchanged.

```mermaid
flowchart LR
    you["Browser<br/>(you + teammates)"] -->|"HTTP :8080 or HTTPS :443<br/>NSG: your IP only"| pip["Public IP<br/>+ DNS label"]
    subgraph vm["Azure VM · Ubuntu · Docker"]
        proxy["proxy<br/>Caddy"] --> web["web<br/>Flask + gunicorn"]
        web --> queue[("queue<br/>Redis")]
        web --> db[("db<br/>PostgreSQL")]
        worker["worker<br/>(no port)"] --> queue
        worker --> db
    end
    pip --> proxy
```

## What you will learn

| # | Topic | Document | Scripts / files |
|---|-------|----------|-----------------|
| 1 | Subscription and resource group | [01](docs/01-subscription-and-resource-group.md) | `infra/azure-cli/01-resource-group.sh`, `shared/scripts/az-preflight.sh` |
| 2 | VNet, subnets, NSG, public/private IP | [02](docs/02-networking.md) | `02-network.sh`, `03-nsg.sh`, `update-my-ip.sh` |
| 3 | VM creation and sizing | [03](docs/03-vm-provisioning-and-sizing.md) | `04-vm.sh`, `infra/cloud-init/docker-host.yaml` |
| 4 | OS configuration and SSH | [04](docs/04-os-and-ssh.md) | `host/harden-ssh.sh`, `host/os-updates.sh`, `host/swap.sh` |
| 5 | Docker on the VM | [05](docs/05-docker-on-the-vm.md) | `host/install-docker.sh` |
| 6 | Deployment and reverse proxy | [06](docs/06-deployment-and-reverse-proxy.md) | `platform/`, `ops/deploy.sh`, `ops/sync.ps1` |
| 7 | Domain and HTTPS/TLS | [07](docs/07-domain-and-https.md) | `platform/caddy/https.Caddyfile`, `PROXY_MODE=https` |
| 8 | Container networking | [08](docs/08-container-networking.md) | `edge` / `backend` networks in compose |
| 9 | Multi-user access | [09](docs/09-multi-user-access.md) | the shared job board |
| 10 | Monitoring, logging, health checks | [10](docs/10-monitoring-logging-health.md) | `ops/status.sh`, `06-monitoring-alerts.sh` |
| 11 | Backup, recovery, persistent storage | [11](docs/11-backup-recovery-storage.md) | `ops/backup.sh`, `ops/restore.sh`, `08-snapshot.sh` |
| 12 | Security best practices | [12](docs/12-security-best-practices.md) | across all layers |
| 13 | Cost and VM lifecycle | [13](docs/13-cost-and-vm-lifecycle.md) | `05-auto-shutdown.sh`, `07-lifecycle.sh` |
| 14 | Troubleshooting and performance | [14](docs/14-troubleshooting-and-performance.md) | `ops/status.sh`, `/api/slow` |
| 15 | Cleanup and decommissioning | [15](docs/15-cleanup-and-decommission.md) | `99-teardown.sh`, `shared/scripts/cleanup-rg.sh` |

Also: [architecture](docs/architecture.md) · [case study](docs/case-study-multi-container-app.md) · [interview questions](docs/interview-questions.md) · [requirements](docs/00-requirements.md)

**Real-world reference:** [Azure VM beginner guide](docs/reference/azure-vm-beginner-guide.md): the full walkthrough used for an actual 5-container app deployment (anonymised), with a section comparing it to POC-1.

**Do it:** [POC-1 runbook](../docs/runbooks/POC-1-Runbook-Azure-VM.md) · **Understand it:** [POC-1 guide](../docs/guides/POC-1-Guide-Azure-VM.md)

## Folder layout: reusable vs application-specific

```text
01-azure-vm-poc/
├── infra/                      LAYER 1 · Azure resources            (reusable, app-agnostic)
│   ├── azure-cli/              vars.env.example + numbered scripts 01→08, 99-teardown, update-my-ip
│   └── cloud-init/             docker-host.yaml (first-boot Docker install)
├── host/                       LAYER 2 · VM operating system         (reusable, app-agnostic)
│                               install-docker, harden-ssh, os-updates, swap
├── platform/                   LAYER 3 · reverse proxy               (reusable, configured by env)
│   ├── compose.proxy.yaml      proxy service (only container with host ports)
│   ├── compose.http.yaml       :8080            ┐ chosen by PROXY_MODE
│   ├── compose.https.yaml      :80 + :443       ┘
│   └── caddy/                  http.Caddyfile, https.Caddyfile, common.caddy
├── sample-app/                 LAYER 4 · APPLICATION                 (swappable)
│   ├── compose.app.yaml        web, worker, queue, db + networks + volumes
│   ├── Dockerfile, sampleapp/, tests/
├── ops/                        operations (work with any app)
│   ├── compose.sh / .ps1       docker compose with all layers merged
│   ├── deploy.sh, smoke-test.sh, status.sh, backup.sh, restore.sh, install-release.sh   (VM)
│   └── package.ps1, sync.ps1                                                            (PC)
├── .env.example                settings for layers 3 + 4 (copy to .env, never commit .env)
└── docs/                       topic documents 00–15, architecture, case study
    └── reference/              real-world beginner guide (anonymised Markdown edition of a PDF)
```

## Quick start (local, free)

```powershell
# PC (PowerShell), Docker Desktop running
cd 01-azure-vm-poc
Copy-Item .env.example .env
# edit .env: set POSTGRES_PASSWORD and REDIS_PASSWORD to long random hex strings
.\ops\compose.ps1 up -d --build --wait
.\ops\compose.ps1 ps                  # 5 containers, web/worker/db/queue "healthy"
start http://localhost:8080           # submit a job, watch the worker finish it
.\ops\compose.ps1 down                # stop (add -v to also delete data)
```

If port 8080 is busy, set `HTTP_PORT=8088` and `PUBLIC_BASE_URL=http://localhost:8088` in `.env`.

## Status

| Part | Tested |
|------|--------|
| Sample app unit tests (15) | ✅ locally + CI |
| Full stack build → healthy → smoke test through the proxy | ✅ locally (Docker Desktop) + CI |
| Backup → change data → restore drill; bad archive does not wipe data | ✅ locally + CI |
| Network isolation (worker/db/queue have no internet, db/queue not on host) | ✅ locally |
| Oversized upload → fast 413 (not a proxy hang) | ✅ locally |
| Caddyfiles (http + https) and compose (both modes) valid | ✅ locally + CI |
| shellcheck on every script | ✅ locally + CI |
| `infra/azure-cli/*` against a live subscription, cloud-init on a real VM, Let's Encrypt on a real DNS label | ⏳ **not yet run**: first runbook pass records it |
