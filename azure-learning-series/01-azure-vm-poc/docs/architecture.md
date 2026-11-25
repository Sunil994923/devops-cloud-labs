# POC-1 architecture

## 1. Azure view

```mermaid
flowchart TB
    user["Browser: you and invited teammates"]
    admin["Your PC: SSH, scp, az CLI"]
    subgraph sub["Azure subscription"]
        subgraph rg["Resource group rg-azlab-dev-cin  (tags: workload=azlab, env=dev ...)"]
            pip["Public IP pip-vm-azlab-dev-cin<br/>Standard · static · DNS label"]
            subgraph vnet["VNet vnet-azlab-dev-cin 10.10.0.0/16"]
                subgraph snetapp["Subnet snet-app 10.10.1.0/24 · NSG nsg-azlab-app-dev-cin"]
                    vm["VM vm-azlab-dev-cin<br/>Ubuntu 24.04 · Standard_B2s<br/>OS disk 64 GiB Standard SSD"]
                end
                snetdata["Subnet snet-data 10.10.2.0/24<br/>(reserved for private services, POC-4)"]
            end
            mon["Azure Monitor<br/>host metrics + CPU alert"]
            snap["Snapshots<br/>(on demand)"]
        end
    end
    user -->|"8080 (http mode) or 443 (https mode)"| pip
    admin -->|"22 (SSH)"| pip
    pip --> vm
    vm -.-> mon
    vm -.-> snap
```

NSG inbound rules (`infra/azure-cli/03-nsg.sh`):

| Priority | Name | Port | Source | Why |
|----------|------|------|--------|-----|
| 300 | allow-ssh-from-admin | 22 | your IP /32 | Administration |
| 310 | allow-app-from-admin | 8080 | your IP /32 (add teammates' IPs) | The app in http mode |
| 320 | allow-http-acme-internet | 80 | Internet | *https mode only*: Let's Encrypt challenge + redirect |
| 330 | allow-https | 443 | your IP /32, or Internet for a public site | *https mode only* |
| 65000+ | (Azure defaults) | | VNet / load balancer / deny all | Everything else from the internet is denied |

## 2. Inside the VM: containers and networks

```mermaid
flowchart LR
    host(("VM host ports<br/>8080 or 80/443"))
    subgraph edge["Docker network: edge (normal bridge)"]
        proxy["proxy · caddy:2-alpine<br/>the ONLY published ports"]
        web["web · azlab-sample-app<br/>gunicorn :8000 (expose only)"]
    end
    subgraph backend["Docker network: backend (internal: true, no internet)"]
        web2["web (same container,<br/>on both networks)"]
        worker["worker · same image<br/>python -m sampleapp.worker<br/>no port"]
        queue[("queue · redis:7-alpine<br/>password, AOF persistence")]
        db[("db · postgres:16-alpine")]
    end
    host --> proxy --> web
    web2 --> queue
    web2 --> db
    worker --> queue
    worker --> db
    vols[["volumes: db_data · queue_data · uploads (web+worker) · caddy_data"]]
```

`web` and `web2` are the same container drawn twice: it is attached to both networks.

## 3. The four layers

| Layer | Folder | Responsibility | Changes when you swap the app? |
|-------|--------|----------------|-------------------------------|
| 1 Azure infrastructure | `infra/` | RG, VNet, subnets, NSG, public IP + DNS, VM, auto-shutdown, alerts, snapshots, teardown | No (only `APP_PORT` if different) |
| 2 VM host | `host/`, `infra/cloud-init/` | Docker Engine + log rotation, SSH hardening, OS updates, swap | No |
| 3 Platform | `platform/` | Reverse proxy, HTTP/HTTPS, certificates, timeouts, body size limit, security headers, access logs | No: set `UPSTREAM` |
| 4 Application | `sample-app/` | Containers, image, app settings, data volumes | **Replaced** |
| Ops (cross-cutting) | `ops/` | Deploy, smoke test, status, backup/restore, sync from PC | Paths configurable (`APP_COMPOSE`) |

## 4. Request and job flow

```mermaid
sequenceDiagram
    autonumber
    participant B as Browser
    participant N as NSG
    participant P as proxy (Caddy)
    participant W as web
    participant Q as queue (Redis)
    participant K as worker
    participant D as db (Postgres)
    B->>N: POST /api/jobs (file)
    N->>P: allowed (source IP matches rule)
    P->>W: forward to web:8000 (timeouts 130 s)
    W->>W: save file to uploads volume
    W->>D: INSERT job (status=queued)
    W->>Q: LPUSH job id
    W-->>B: 202 Accepted + Location: PUBLIC_BASE_URL/api/jobs/{id}
    K->>Q: BRPOP (blocks until a job arrives)
    K->>D: status=processing
    K->>K: read file from uploads volume, analyse
    K->>D: status=done + result
    loop every 3 s
        B->>P: GET /api/jobs
        P->>W: forward
        W->>D: SELECT latest jobs
        W-->>B: everyone's jobs (shared board)
    end
```

Design choices worth noticing:

- **Request time ≠ processing time.** The browser gets `202` straight away; slow work happens in the worker. Long synchronous requests would need ever-longer proxy timeouts (see the [case study](case-study-multi-container-app.md)).
- **The database is the source of truth; the queue carries only ids.** If queue data is lost, the worker re-queues stale jobs from the database on start and every `STALE_SECONDS`.
- **Shared volume.** web writes uploads and the worker reads them, so both must mount the same storage. On several VMs this becomes Blob Storage or Azure Files (POC-3).

## 5. This VM vs a production "managed services" target

POC-1 deliberately runs everything on one VM, using cheap equivalents for managed services. This table shows what each part would become in a production-grade Azure design, and which POC covers it.

| Concern | POC-1 (this VM) | Production-grade Azure target | Covered in |
|---------|-----------------|-------------------------------|------------|
| Entry point | Public IP → Caddy on VM | Application Gateway + WAF (or Front Door) with a custom domain | POC-2 |
| TLS | Caddy + Let's Encrypt, DNS label | Certificate in Key Vault, on the gateway | POC-2 / 4 |
| Admin access | SSH from your IP | Azure Bastion, no public port 22, Entra ID login | POC-4 |
| Database | `postgres` container + volume | Azure Database for PostgreSQL Flexible Server, private access, automated backups | POC-4 |
| File storage | Docker volume `uploads` | Blob Storage via private endpoint + managed identity | POC-3 / 4 |
| Queue | `redis` container | Azure Cache for Redis or Service Bus | later |
| Secrets | `.env` on the VM disk | Key Vault + managed identity | POC-4 |
| Outbound traffic | Default (via the VM's public IP) | NAT Gateway / firewall, outbound locked down | POC-4 |
| Logs and metrics | `docker compose logs`, host metrics, CPU alert | Azure Monitor Agent → Log Analytics, workbooks, alerts | POC-5 |
| Backup | `pg_dump` + volume tar + disk snapshots | Azure Backup vault, PaaS point-in-time restore | POC-6 |
| Scale and availability | One VM | VM Scale Set / several VMs across zones behind a load balancer | POC-2 / 7 |
| Provisioning | `az` scripts | Terraform / Bicep | POC-8 |
| Deployment | `sync.ps1` + `deploy.sh` | CI/CD pipeline with OIDC, image registry | POC-9 |

The **container split** (proxy · web · worker · queue · db) already matches the production shape. Moving to managed services replaces where each part *runs*, not how the application is divided.
