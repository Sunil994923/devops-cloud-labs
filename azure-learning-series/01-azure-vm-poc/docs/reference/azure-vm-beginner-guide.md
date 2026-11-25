# Multi-container app on an Azure VM: end-to-end beginner guide

**Free-trial friendly · definitions · Create VM wizard · NSG · Docker · demo login**
*Shareable runbook for engineers and demo owners*

> **About this document.** This is the Markdown edition of a PDF guide written for a real project that hosted a 5-container document-processing web app on one Azure VM. The structure, sections, tables and commands follow the original one-to-one. **It has been anonymised:** organisation, client and product names, demo credentials and personal paths are replaced with generic values (`docapp`, `<DEMO_ADMIN_EMAIL>`, `C:\Users\YOU\...`).
>
> It is kept as a **reference** that shows how one real deployment was done. The maintained, application-independent version of the same material is POC-1 itself ([README](../../README.md), [runbook](../../../docs/runbooks/POC-1-Runbook-Azure-VM.md)); §14 lists where the two differ. The lessons learned are summarised in the [case study](../case-study-multi-container-app.md).

| | |
|---|---|
| **Audience** | Someone new to Azure who already runs (or will run) the app locally with Docker |
| **Outcome** | One Ubuntu VM hosting the same five containers as local Path A, reachable at `http://<PUBLIC_IP>:8080` |
| **Not included** | The full UAT target (Bastion, PostgreSQL Flexible Server, private endpoints, Azure OpenAI); see the target deployment architecture diagram (a separate document, not part of this repository) |

## Document map (read in order)

1. [Definitions](#1-definitions-read-once-before-clicking-azure): Azure and Docker terms used in this guide
2. [What you build](#2-what-you-build): architecture and free-trial do/don't
3. [Prerequisites](#3-prerequisites), [free trial](#4-create-azure-free-trial-summary), [Create VM wizard](#5-create-the-virtual-machine-portal-wizard), [NSG](#6-lock-the-firewall-nsg-after-create), [commands](#7-commands-where--what-end-to-end), [smoke test](#7b-smoke-test-pc-browser)
4. [Architecture diagram mapped to Docker + VM](#8-architecture-diagram--our-docker--vm-verified), component by component
5. [Cost · security · performance · backups · multi-user sharing](#9-cost-security-performance-and-sharing-practical) (verified vs pending)
6. [Sync local code changes to the VM](#10-sync-local-code-changes-to-the-vm) (deploy updates)
7. [Stop / start VM lifecycle](#11-vm-management-stop-when-idle) (cost and what survives)
8. [Troubleshooting](#12-troubleshooting) and [end-to-end checklist](#13-end-to-end-checklist)

**Companion diagram:** the target deployment architecture (Azure UAT target). [§8](#8-architecture-diagram--our-docker--vm-verified) maps every box on that diagram to files/containers in `docker-compose.stack.yml` and the free-trial VM.

```mermaid
flowchart LR
    subgraph A["Laptop (local Path A)"]
        a1["Docker Desktop · docapp-stack<br/>http://localhost:8080"]
    end
    subgraph B["Azure VM (this guide)"]
        b1["Ubuntu + Docker Engine<br/>http://PUBLIC_IP:8080"]
    end
    A -- "copy + run" --> B
```

*Figure A: Local proof first, then the same stack on one Azure VM.*

---

## 1. Definitions (read once before clicking Azure)

These terms appear throughout the portal and commands. Understanding them removes most "what do I click?" confusion.

### 1.1 Azure building blocks

| Term | Plain-language meaning | In this POC |
|------|------------------------|-------------|
| Azure | Microsoft's cloud: rent computers, networks, and storage in a data centre | We use Free Trial credit |
| Subscription | Billing container. Free Trial vs Pay-As-You-Go | Select Free Trial when creating resources |
| Resource group (RG) | Folder that groups related resources so you can delete them together | `rg-docapp-poc` |
| Region | Physical geography of the data centre (latency + availability of VM sizes) | Prefer **Central India** |
| Virtual Machine (VM) | A rented computer (CPU, RAM, disk) running an OS you manage, here Ubuntu Linux | `vm-docapp-poc` · size B2s |
| Image | OS template used to create the VM (Ubuntu, Windows, etc.) | Ubuntu Server 22.04 LTS x64 |
| Size (SKU) | How powerful the VM is (vCPU / RAM): the main cost driver | **Standard_B2s** (2 vCPU / 4 GiB) |
| OS disk | The VM's hard drive holding the operating system and (for us) Docker data | 64 GiB Premium SSD recommended |
| Data disk | Extra attached disk. Optional; not needed when the DB runs in Docker on the OS disk | **Do not add** for this POC |
| Public IP | Internet address of the VM so your browser/SSH can reach it | Prefer **Static** Standard SKU |
| VNet / Subnet | Private virtual network / slice inside Azure (like a private LAN) | Wizard default VNet is fine |
| NIC | Network Interface Card of the VM: attaches to a subnet and (optionally) a public IP | Created automatically |
| NSG | Network Security Group: firewall rules (allow/deny ports) | Allow your IP on 22 and 8080 only |
| Inbound rule | One firewall line: who may connect to which destination port | Two rules: SSH + app |
| Source vs Destination port | Source = port on your PC (usually `*`). Destination = port on the VM (22 or 8080) | Never put 8080 in SSH Source port |
| SSH | Secure Shell: encrypted remote terminal login to Linux | `ssh -i key.pem azureuser@IP` |
| `.pem` key | Private key file proving you own the VM login. Keep secret; lock Windows ACLs | Downloaded at Create time |
| Deallocate / Stop | Stops VM compute billing while keeping the disk (may change a dynamic public IP) | Stop when not demoing |
| Auto-shutdown | Azure stops the VM daily at a set time; saves free-trial credit | Enable in Management tab |

### 1.2 Docker and application terms

| Term | Plain-language meaning | In this POC |
|------|------------------------|-------------|
| Docker | Runs apps in isolated packages called containers on Linux | Installed on the VM with `get.docker.com` |
| Container | A running instance of an image (lightweight process + filesystem) | proxy, app, worker, queue, postgres |
| Image | Read-only template used to start containers | `docapp:local`, caddy, redis, postgres |
| Docker Compose | One YAML file that starts many containers together as a stack | `docker-compose.stack.yml` |
| Proxy (Caddy) | Front door: receives browser traffic on 8080, long timeout for AI uploads | Only published host port |
| App | Next.js staff + customer UI, APIs, live document AI on upload | No host port (via proxy) |
| Worker | Background jobs: submission decisioning, backfill, reminders. No listening port | Must run or cases stick |
| Queue (Redis) | Job broker between App and Worker | Password; internal only |
| Postgres | Database: source of truth for entities, cases, users | Inside Compose (not Flexible Server) |
| `OPENAI_API_KEY` | Key for the OpenAI vision model used to read documents | Required: no offline OCR stub |
| `APP_URL` | Public base URL used when minting customer links | `http://PUBLIC_IP:8080` |
| `.env.stack` | Environment file Compose injects into containers | Copied from `.env.stack.example` |

---

## 2. What you build

A document-processing POC: staff users manage entities/cases; customers complete a token-link wizard; AI classifies and extracts documents; TypeScript rules decide outcomes. This guide hosts that stack on one Azure VM.

```mermaid
flowchart LR
    subgraph vm["INSIDE THE VM: FIVE CONTAINERS (docapp-stack)"]
        proxy["Proxy<br/>Caddy :8080"] --> app["App<br/>UI + API + upload AI"] --> queue["Queue<br/>Redis jobs"] --> worker["Worker<br/>decisions / backfill"]
        app --> pg[("Postgres 16<br/>database (Compose)")]
        worker --> pg
    end
```

*Figure B: Browser → :8080 Proxy → App; App enqueues work; Worker decides; Postgres stores state.*

| Do (free-trial POC) | Don't yet (burns credit / overkill) |
|---------------------|-------------------------------------|
| 1× Ubuntu Standard_B2s + Docker Compose | Azure Bastion |
| Postgres + Redis inside the VM | PostgreSQL Flexible Server + private VNet |
| OpenAI.com API key (e.g. gpt-4o) | Azure OpenAI + private endpoint |
| NSG: your public IP only on 22 + 8080 | Open 22/8080 to Any / `*` |
| Stop / deallocate when idle + Auto-shutdown | App Gateway + WAF (production later) |
| Prove local Path A first when possible | Skipping local + debugging only on Azure |

---

## 3. Prerequisites

| Item | Why |
|------|-----|
| Windows PC with PowerShell + OpenSSH client | SSH / scp to the VM |
| Azure free trial (or paid) subscription | Create the VM |
| Credit/debit card for Azure identity check | Small temporary hold only on free trial |
| OpenAI API key with vision model access | Document classify/extract |
| Local project folder `docapp-poc` | Source to copy (or `git clone` if available) |
| Docker Desktop working locally (recommended) | Prove Path A before spending Azure credit |
| Prisma packages pinned to 6.19.0 in the repo | Prisma 7 breaks the classic schema `url` and breaks the image build |

---

## 4. Create Azure free trial (summary)

- Open **<https://azure.microsoft.com/free/>** → Start free → Microsoft account → phone OTP → card → Sign up.
- Portal **<https://portal.azure.com>** → Subscriptions = Active → Cost Management shows remaining credit (~USD 200 / 30 days).
- You are not charged unless you upgrade to pay-as-you-go.

---

## 5. Create the Virtual Machine (portal wizard)

Portal: search **Virtual machines** → **Create** → **Azure virtual machine**. Work left → right through the tabs. Use the **Pick for this POC** column.

```mermaid
flowchart LR
    t1["Basics"] --> t2["Disks"] --> t3["Networking"] --> t4["Management"] --> t5["Monitoring"] --> t6["Advanced"] --> t7["Tags"] --> t8["Review"]
```

*Figure C: Portal tab order.*

### 5.1 Basics

| Option | Meaning | Pick for this POC |
|--------|---------|-------------------|
| Subscription | Who is billed | Free Trial |
| Resource group | Folder for related resources | Create new: `rg-docapp-poc` |
| Virtual machine name | Name of the computer | `vm-docapp-poc` |
| Region | Data-centre location | Central India (or nearest with B2s) |
| Availability options | Extra redundancy across zones/sets | No infrastructure redundancy required |
| Security type | Trusted Launch vs Standard | Trusted launch (default OK) |
| Image | Operating system | Ubuntu Server 22.04 LTS - x64 |
| Azure Spot | Cheaper VM that can be evicted | Unchecked |
| Size | CPU / RAM / cost | **Standard_B2s** (avoid B1s: build OOM) |
| Authentication type | How you log in | SSH public key |
| Username | Linux admin user | `azureuser` |
| SSH key source | Generate or reuse key | Generate new key pair → download `.pem` |
| Public inbound ports | First firewall openings | Allow selected ports → SSH (22) only |

> ⚠️ **Save the `.pem` immediately** when Azure offers the download: you cannot download that private key again.

### 5.2 Disks

| Option | Meaning | Pick for this POC |
|--------|---------|-------------------|
| OS disk size | Boot disk capacity (default often 30 GiB) | **64 GiB** (Docker needs space) |
| OS disk type | Performance / cost of disk | Premium SSD (or Standard SSD to save credit) |
| Delete with VM | Delete disk when VM is deleted | Checked |
| Enable Ultra Disk compatibility | Prepare for Ultra Disks | Unchecked |
| Key management | Who holds encryption keys | Platform-managed key |
| Ephemeral OS disk | OS on local host SSD (volatile) | None / unchecked |
| Data disks | Extra blank disks | **None**: do not Create and attach |

> ⚠️ **Do not** create a 1 TiB Premium SSD v2 data disk. It is unnecessary for this POC and expensive on a free trial. Postgres/Redis/files live in Docker volumes on the OS disk.

### 5.3 Networking

| Option | Meaning | Pick for this POC |
|--------|---------|-------------------|
| Virtual network / Subnet | Private network placement | Create new; defaults OK |
| Public IP | Internet address | Create new · Standard · prefer Static |
| NIC network security group | Firewall attached to NIC | Basic |
| Public inbound ports | Wizard openings | SSH (22); add 8080 after create |
| Delete public IP and NIC with VM | Cleanup on delete | Checked |
| Load balancing | Spread traffic across many VMs | None |

### 5.4 Management / Monitoring / Advanced / Tags

| Tab / option | Meaning | Pick for this POC |
|--------------|---------|-------------------|
| Management → Auto-shutdown | Daily stop to save money | **On** (set local evening time + email) |
| Management → Backup | Azure Backup vault | Off for short POC |
| Management → System-assigned identity | VM identity for Key Vault/Blob | Off for this free-trial path |
| Monitoring → Boot diagnostics | Boot screenshots/logs | Enable with managed storage |
| Monitoring → VM Insights | Deep monitoring workspace | Off |
| Advanced → Extensions / custom data | Post-create agents / cloud-init | None / empty (install Docker via SSH) |
| Tags | Billing labels (`project=...`) | Optional: `project=docapp-poc` |

### 5.5 Review + create

- Validate (green) → **Create** → download `.pem` if prompted → wait for *Deployment succeeded* → **Go to resource**.
- Overview: Status = Running · copy **Public IP** (write it down).

---

## 6. Lock the firewall (NSG) after create

VM → **Networking** / Network settings → inbound rules on the NSG. You need **two rules**. If "My IP address" fails to save, choose Source = **IP Addresses** and paste your public IP (check <https://whatismyip.com>).

| Field | Meaning | SSH rule | App rule |
|-------|---------|----------|----------|
| Source | Who may connect | IP Addresses (your IP) | IP Addresses (your IP) |
| Source port ranges | Port on your PC | `*` | `*` |
| Destination | Target in Azure | Any | Any |
| Service | Preset | SSH | Custom |
| Destination port ranges | Port on the VM | **22** | **8080** |
| Protocol / Action | — | TCP / Allow | TCP / Allow |
| Priority / Name | Order / label | 300 / SSH | 310 / Allow-8080-MyIP |

> ⚠️ **Common mistake:** putting 8080 in the SSH rule's *Source* port ranges. Source must be `*`. 8080 belongs in a **separate** rule as the Destination port.

---

## 7. Commands: WHERE + WHAT (end-to-end)

> **PC** = Windows PowerShell (`PS C:\...>`). **VM** = after SSH (`azureuser@vm-docapp-poc:~$`). Replace `PUBLIC_IP` and the key path with yours. Quote paths that contain spaces.

### 7.1 PC: key permissions (if SSH says unprotected key)

| Where | Command | What it does |
|-------|---------|--------------|
| PC | `icacls "KEY.pem" /inheritance:r` | Remove inherited open permissions so SSH accepts the key |
| PC | `icacls "KEY.pem" /grant:r "%USERDOMAIN%\%USERNAME%:R"` | Allow only your Windows user to read the private key |

### 7.2 PC: SSH into the VM

```powershell
ssh -i "C:\Users\YOU\Downloads\vm-docapp-poc_key.pem" azureuser@PUBLIC_IP
```

| Part | Meaning |
|------|---------|
| `ssh` | Open encrypted remote shell |
| `-i key.pem` | Authenticate with this private key |
| `azureuser@PUBLIC_IP` | User and VM address |

*First connect: type `yes` for the host fingerprint. Success = Linux prompt on the VM.*

### 7.3 VM: install Docker

| Where | Command | What it does |
|-------|---------|--------------|
| VM | `sudo apt-get update` | Refresh Ubuntu package indexes |
| VM | `sudo apt-get install -y ca-certificates curl git` | Install HTTPS certs, curl, git (`-y` = auto-yes) |
| VM | `curl -fsSL https://get.docker.com \| sudo sh` | Official script installs Docker Engine + Compose plugin |
| VM | `sudo usermod -aG docker $USER` | Let azureuser run docker without sudo |
| VM | `exit` | End SSH so group membership applies |

*SSH again from the PC, then on the VM: `docker version` and `docker compose version` (both must show Server/plugin).*

### 7.4 PC: package and upload the project

```powershell
cd C:\projects
tar -czf docapp-poc.tgz --exclude=docapp-poc/node_modules --exclude=docapp-poc/.next docapp-poc
scp -i "C:\Users\YOU\Downloads\vm-docapp-poc_key.pem" docapp-poc.tgz azureuser@PUBLIC_IP:~
```

| Where | Command | What it does |
|-------|---------|--------------|
| PC | `cd ...` | Go to the folder that contains `docapp-poc` |
| PC | `tar -czf ...` | Compress the project; skip `node_modules`/`.next` (rebuilt in Docker) |
| PC | `scp -i ... tgz azureuser@IP:~` | Copy the archive into azureuser's home on the VM |

*Harmless on extract: `tar: Ignoring unknown extended header keyword 'SCHILY.fflags'` (Windows tar metadata).*

### 7.5 VM: unpack, env, start stack

```bash
tar -xzf docapp-poc.tgz
cd docapp-poc
cp .env.stack.example .env.stack
nano .env.stack
```

In nano set (Ctrl+O Enter to save, Ctrl+X to exit):

```bash
OPENAI_API_KEY=sk-your-real-key
OPENAI_MODEL=gpt-4o
APP_URL=http://PUBLIC_IP:8080
PROXY_PORT=8080
REDIS_PASSWORD=change-me-strong-redis-password
TOKEN_SIGNING_SECRET=long-random-string-one
SESSION_SECRET=long-random-string-two
```

```bash
docker compose -f docker-compose.stack.yml --env-file .env.stack up -d --build
docker compose -f docker-compose.stack.yml --env-file .env.stack ps
curl http://127.0.0.1:8080/api/health
docker compose -f docker-compose.stack.yml --env-file .env.stack exec app npx prisma db seed
```

| Where | Command | What it does |
|-------|---------|--------------|
| VM | `tar` / `cd` / `cp` / `nano` | Extract project, create `.env.stack`, set secrets + `APP_URL` |
| VM | `compose up -d --build` | Build image; start proxy + app + worker + queue + postgres (15–30+ min the first time) |
| VM | `compose ps` | Show container health/status |
| VM | `curl .../api/health` | Confirm proxy → app responds (expect `ok:true`) |
| VM | `exec ... prisma db seed` | Load demo users/entities into Postgres |

### 7b. Smoke test (PC browser)

| Step | Detail |
|------|--------|
| URL | `http://PUBLIC_IP:8080/staff/login` |
| Login | `<DEMO_ADMIN_EMAIL>` / `<DEMO_PASSWORD>` (from the app's seed data; never publish real or demo credentials) |
| Check | Entities → Generate customer link: it must start with `http://PUBLIC_IP:8080/link/...` |
| Copy link on HTTP IP | The browser may block the clipboard API: select the URL manually (expected on `http://IP`) |
| Upload | Customer wizard Documents step: wait up to ~90 s for the AI |
| Submit | Status processes via the Worker: outcome PASS / info / review |

---

## 8. Architecture diagram → our Docker + VM (verified)

Source diagram: **the target deployment architecture** (Azure UAT target, 19 Nov 2026). Below, every box is mapped to what actually runs in `npm run stack:up` / `docker-compose.stack.yml` on the free-trial VM. Status was verified against the project files (compose, Dockerfile, Caddyfile, storage, model factory).

```mermaid
flowchart LR
    subgraph vm["INSIDE THE VM: FIVE CONTAINERS (docapp-stack)"]
        proxy["Proxy<br/>Caddy :8080"] --> app["App<br/>UI + API + upload AI"] --> queue["Queue<br/>Redis jobs"] --> worker["Worker<br/>decisions / backfill"]
        app --> pg[("Postgres 16<br/>database (Compose)")]
        worker --> pg
    end
```

*Figure D: Runtime roles already matching the UAT container split (proxy · app · queue · worker · postgres).*

### 8.1 Users and entry (diagram top)

| Diagram element | What it does | Our implementation today | Where / how | Status |
|-----------------|--------------|--------------------------|-------------|--------|
| Staff users (browser) | Officers use the staff portal | Next.js routes under `/staff/*` | App container; browser → :8080 | Done |
| Customers (customer link) | Token wizard `/link/[token]` | HMAC customer links; no customer login portal | App; `APP_URL` in `.env.stack` | Done |
| Ops / Entra ID portal | Admin via Azure portal + Bastion | SSH with `.pem` to the public IP (no Bastion) | Port 22 NSG → your IP | Partial: Bastion pending |
| Public IP + DNS + TLS :443 | Internet front door with certificate | Public IP on VM; HTTP :8080; no custom DNS/TLS yet | Azure NIC public IP; Caddy :8080 | Partial: TLS/DNS pending |

### 8.2 VM Docker Compose services (diagram centre)

| Diagram box | Role | Our service / files | Communication | Status |
|-------------|------|---------------------|---------------|--------|
| Reverse proxy :443 (>90 s timeout) | TLS termination; only published port; long upload wait | `proxy` = `caddy:2-alpine`; `deploy/caddy/Caddyfile`; host `PROXY_PORT:8080→8080`; read/write timeout 120 s | Internet → proxy:8080 → app:3000 (Docker DNS name `app`) | Done (HTTP, not TLS) |
| App container | Staff + customer UI, APIs, upload AI (classify/extract/second read), mocks | `docapp-stack-app`; image `docapp:local`; CMD `start:migrate`; `app/`, `lib/agents/*`, `lib/rules/*` | App → postgres:5432; App → queue:6379; App → OpenAI HTTPS; App ↔ volume storage | Done |
| AI agent worker | Submission decisions, backfill, reminders; no listening port | `docapp-stack-worker`; same image; `npx tsx scripts/worker.ts` → `lib/queue/worker.ts` | Worker ← Redis BullMQ; Worker → Postgres; Worker → storage volume | Done |
| Queue orchestrator | Job queues; password; no host port | `docapp-stack-queue`; `redis:7-alpine --requirepass`; `lib/queue/redis.ts` + `jobs.ts` | Internal network only; `REDIS_URL` from compose | Done |
| Docker Compose on Ubuntu VM | Host for all containers + managed identity (UAT) | `docker-compose.stack.yml` on the VM; no managed identity yet | Bridge network `docapp` | Partial: MI pending |

### 8.3 Data, AI, secrets (diagram right / private endpoints)

| Diagram box | UAT intent | Our POC today | Location / config | Status |
|-------------|-----------|---------------|-------------------|--------|
| PostgreSQL Flexible Server 16 (private) | PaaS DB; TLS; 5432 from `snet-app` only | Compose `postgres:16-alpine`; user/db `app`/`docapp`; volume `docapp_stack_pg_data` | Service `postgres`; `DATABASE_URL` in compose env (not Flexible Server) | Emulated: Flexible Server pending |
| Azure Blob (PE) | Document bytes encrypted at rest | Docker volume `docapp_stack_storage` → `/app/storage` (or R2 if `R2_*` set) | `lib/storage/index.ts`: LocalStorage or R2Storage; no Azure Blob adapter | Emulated: Blob PE pending |
| Azure OpenAI gpt-5-mini (PE) | Private vision OCR | Public OpenAI via `OPENAI_API_KEY`; default gpt-4o | `lib/agents/model.ts` (swap point); `.env.stack` | Emulated: Azure OpenAI PE pending |
| Azure Key Vault (PE) | DB/queue/session/token secrets | Secrets in `.env.stack` on the VM disk | `TOKEN_SIGNING_SECRET`, `SESSION_SECRET`, `REDIS_PASSWORD`, `OPENAI_API_KEY` | Pending |
| Private DNS + VNet subnets | Private name resolution | Single Docker bridge; wizard-default VNet on the free-trial VM | Azure default VNet for the POC VM | Pending (full UAT layout) |
| NSG outbound lockdown | Only 443 out for updates/pulls | Not locked down on the free-trial VM (open for Docker/OpenAI) | NSG inbound 22 + 8080 restricted; outbound default allow | Partial |
| Azure Monitor / Log Analytics | NSG flow + container logs | `docker compose logs`; portal VM metrics | `npm run stack:logs` / `docker compose logs` | Partial: Log Analytics pending |

### 8.4 How traffic flows in our setup (step by step)

1. Browser hits `http://PUBLIC_IP:8080` → Azure NSG allows your IP → host port mapped to the **proxy** container.
2. Caddy reverse-proxies to **app:3000** with 120 s timeouts (upload AI can take ~90 s).
3. **Upload:** App stores the file (volume/R2) → classifier/extractor call OpenAI → rules accept/reject → response to the customer.
4. **Submit:** App writes a Job in Postgres, enqueues BullMQ on the **queue**, returns 202; the customer polls `/api/jobs/:id`.
5. **Worker** consumes the job → decisioner (TypeScript, not LLM) → updates case/entity; may write back/promote documents.
6. Staff UI reads the same Postgres via App APIs: all users share one database (multi-user).

> **Already matching UAT topology:** Proxy · App · Worker · Queue · shared DB/storage roles. **Still pending for the full diagram:** TLS :443, Bastion (no public SSH), Flexible Server, Blob/OpenAI/Key Vault private endpoints, managed identity, office IP allow-lists on 443, Monitor. The free-trial VM proves the app split first.

---

## 9. Cost, security, performance and sharing (practical)

For each item: why it matters, whether it is already in our compose/VM setup (verified), where to configure it, example commands, and impact. Do not treat "pending" items as done.

### 9.1 Cost optimisation and VM lifecycle

| Measure | Why | In our setup? | Where / how | Impact |
|---------|-----|---------------|-------------|--------|
| Use B2s (not larger) for POC | CPU/RAM drive most VM cost | Recommended; avoid B1s (OOM on build) | Create VM → Size | Lower hourly burn |
| Stop / deallocate when idle | A stopped (deallocated) VM stops compute charges | Manual / Auto-shutdown: you must enable it | Portal VM → Stop; or Management → Auto-shutdown | Largest free-trial saver |
| Static public IP if stopping often | A dynamic IP changes, breaking `APP_URL` + bookmarks | Prefer Static at create | Networking → Public IP assignment | Avoids rework; small IP fee |
| 64 GiB OS disk; no extra data disk | Large Premium SSD v2 data disks burn credit | Guided: no data disk; Postgres in a volume | Disks tab; volumes in compose | Avoids surprise disk cost |
| Skip Bastion / Flexible Server / PE on trial | PaaS + Bastion dominate spend | Not provisioned in the free-trial path | Stay on compose Postgres + SSH | Keeps the demo affordable |
| Watch Cost Management daily | Credit ends in 30 days | Portal process, not automated in the app | Azure Cost Management | No surprise disable |
| One VM only | A second VM doubles compute | Single `vm-docapp-poc` | Resource group `rg-docapp-poc` | Cost control |

```powershell
# PC PowerShell (Azure CLI) - stop/start compute
az vm deallocate -g rg-docapp-poc -n vm-docapp-poc
az vm start -g rg-docapp-poc -n vm-docapp-poc
```

### 9.2 Docker optimisation

| Measure | Why | In our setup? | Where / how | Impact |
|---------|-----|---------------|-------------|--------|
| Multi-stage Dockerfile | Smaller/faster runtime image | Yes: deps/builder/runner stages | Dockerfile | Faster deploys; less disk |
| Exclude `node_modules`/`.next` on scp | Huge upload otherwise | Documented `tar --exclude` | PC tar command in §7 | Bandwidth/time |
| Healthchecks on postgres/queue/app | Compose waits for healthy dependencies | Yes, in `docker-compose.stack.yml` | healthcheck blocks | Fewer race failures |
| Container CPU/memory limits | Prevent one container starving others | Not set today | Add `deploy.resources` / `mem_limit` in compose | Pending: stability |
| Prune unused images | Disk fills after many rebuilds | Manual ops | `docker system prune -f` (careful) | Frees disk on the VM |
| Shared storage volume App + Worker | Both must see the same files | Yes: `docapp_stack_storage` → `/app/storage` | compose volumes | Correct submit/upload |
| Single image for App + Worker | One build, two commands | Yes: `docapp:local` | Dockerfile + worker command override | Simpler ops |

```bash
# On VM - see disk use; prune dangling build cache (destructive to unused images)
docker system df
docker image prune -f
```

### 9.3 Security

| Measure | Why | In our setup? | Where / how | Impact |
|---------|-----|---------------|-------------|--------|
| NSG: 22 + 8080 only from your IP | Stop internet scanners | Required after create (IP Addresses + your IP) | VM → Networking inbound rules | Critical for POC |
| Source port = `*`; Dest 22 / 8080 | Correct firewall semantics | Documented; common mistake was 8080 as source | NSG rule fields | SSH/app reachability |
| SSH key + locked `.pem` ACLs | Password SSH is weaker; open pem fails | SSH public key; icacls on Windows | Basics + icacls | Auth hardening |
| Redis password; no host Redis port | Queue not on the internet | Yes: `--requirepass`; no `ports:` on queue | compose queue service | Done |
| Postgres not published to host | DB not on the internet | Yes: only on the Docker network | compose postgres | Done |
| Secrets in `.env.stack` (not git) | Avoid leaking keys | File on the VM; Key Vault not used | `.env.stack`; `.gitignore` should exclude it | Partial: Key Vault pending |
| TLS / HTTPS | Secure cookies + clipboard + trust | HTTP :8080 only (Caddyfile) | `deploy/caddy/Caddyfile` | Pending: causes Secure-cookie & copy limits |
| Session cookie Secure only on https `APP_URL` | HTTP IP demos must work | Fixed in `lib/auth/session.ts` | `APP_URL=http://PUBLIC_IP:8080` | Done for HTTP POC |
| Bastion / no public SSH | UAT diagram | Public SSH for free trial | NSG 22 | Pending for UAT |
| Least-privilege staff roles | ADMIN vs STAFF | Yes, in app RBAC | `lib/auth` + Settings | Done in app |

### 9.4 Performance

| Measure | Why | In our setup? | Where / how | Impact |
|---------|-----|---------------|-------------|--------|
| Proxy timeout 120 s | Upload AI ≤ ~90 s | Yes: Caddy read/write 120 s | `deploy/caddy/Caddyfile` | Done |
| `DOC_AI_TIMEOUT_MS` (~90 s) | Bound classify + extract | Supported via env | `.env.stack` (optional) | Tunable |
| `connection_limit` on `DATABASE_URL` | Avoid Postgres pool exhaustion (web + worker) | Yes: `connection_limit=5` in compose | app/worker environment | Done |
| App healthcheck `/api/health` | Orchestrate start order | Yes | compose app healthcheck | Done |
| B2s+ RAM for the Next.js build | Build OOMs on B1s | Guided B2s / 64 GiB disk | VM size | Done (guidance) |
| Azure Monitor / APM | Production visibility | Not wired | Future Log Analytics | Pending |
| CDN / App Gateway | Edge performance & WAF | Not in POC | Production note on the diagram | Pending |

### 9.5 Data protection

| Measure | Why | In our setup? | Where / how | Impact |
|---------|-----|---------------|-------------|--------|
| Named Docker volume for Postgres | Survives container re-create | `docapp_stack_pg_data` | compose volumes | Done |
| Storage volume for uploads | Files survive app re-create | `docapp_stack_storage` → `/app/storage` | compose + `lib/storage` | Done |
| Delete OS disk with VM | Avoid orphan disk billing | Recommended at create | Disks tab checkbox | Cost hygiene |
| Automated DB backups | Recover from wipe/corruption | Not configured on the free-trial path | `pg_dump` cron or Flexible Server backup | Pending |
| Off-VM backup of `.env.stack` | Secrets recovery | Manual: keep a local copy | PC secure store | Recommended |
| Volume backup example | Snapshot before risky ops | Manual | See commands below | Ops practice |

```bash
# On VM - logical DB backup (example)
docker compose -f docker-compose.stack.yml --env-file .env.stack exec -T postgres \
  pg_dump -U app docapp > ~/docapp_$(date +%F).sql
```

### 9.6 Real-time sharing (multiple users)

| Topic | How it works in our POC | Already true? | Notes |
|-------|-------------------------|---------------|-------|
| Simultaneous staff users | Each browser session hits the same App → same Postgres | Yes | Demo logins are listed in the app's own demo documentation |
| Customer + officer together | Customer uses `/link/<token>`; officer uses `/staff`; shared DB | Yes | Officer sees the case after submit/processing |
| Data sync | No special real-time bus: UI refreshes via fetch/navigation; job status polled | Yes | `GET /api/jobs/:id` after submit |
| App updates for everyone | Rebuild/re-create the app container; all users get the new UI on next load | Yes | `docker compose up -d --build app` |
| File visibility App ↔ Worker | Shared Docker volume (or shared R2 bucket) | Yes | Required for the submit pipeline |
| Horizontal scale-out | Multiple app replicas behind a load balancer | No | Single-VM compose; future App Gateway |

### 9.7 Priority backlog before production / full UAT

- **P0:** Keep the NSG locked; deallocate when idle; `APP_URL` correct; worker always running.
- **P1:** TLS on the proxy (:443) + DNS; stop relying on the HTTP IP (fixes clipboard + Secure cookies properly).
- **P2:** Move secrets to Key Vault; rotate demo passwords; remove public SSH (Bastion).
- **P3:** Flexible Server + Blob + Azure OpenAI private endpoints; Monitor; automated backups.
- **P4:** App Gateway + WAF; office IP allow-lists on 443; ExpressRoute/VPN for live back-end systems.

---

## 10. Sync local code changes to the VM

The VM does **not** auto-pull your laptop. After you fix code locally, copy the files up and **rebuild/re-create** the affected containers. Paths below match this POC (adjust `PUBLIC_IP` / key path).

> **PC** = Windows PowerShell. **VM** = SSH session. Quote paths with spaces. Prefer `azureuser@PUBLIC_IP` explicitly in scp/ssh.

### 10.1 Choose a sync method

| Situation | Method | Rebuild needed? |
|-----------|--------|-----------------|
| One or a few files (bug fix in `lib/` or `app/`) | scp those files onto the VM project tree | Yes: rebuild **app** (and **worker** if a shared lib changed) |
| Many files / unsure what changed | tar + scp the whole project (exclude `node_modules`/`.next`) | Yes: rebuild app (+ worker) |
| Only `.env.stack` (`APP_URL`, keys) | Edit on the VM with nano; no code copy | Re-create app/worker: `up -d --force-recreate app worker` (no full `--build` if code unchanged) |
| Only Caddyfile | scp `deploy/caddy/Caddyfile` | Re-create **proxy** only |
| DB schema / Prisma migrations added | Copy `prisma/` + rebuild app (migrate runs on `start:migrate`) | Rebuild/re-create **app**; worker if needed |

### 10.2 Method A: sync the whole project (safest when many edits)

On **PC**:

```powershell
cd C:\projects
tar -czf docapp-poc.tgz --exclude=docapp-poc/node_modules --exclude=docapp-poc/.next docapp-poc
scp -i "C:\Users\YOU\Downloads\vm-docapp-poc_key.pem" docapp-poc.tgz azureuser@PUBLIC_IP:~
```

On **VM** (SSH in first):

```bash
# Back up the current env (do not overwrite secrets by mistake)
cp ~/docapp-poc/.env.stack ~/env.stack.backup 2>/dev/null || true

# Replace project code (keeps Docker volumes / DB data)
rm -rf ~/docapp-poc
tar -xzf ~/docapp-poc.tgz
cd ~/docapp-poc

# Restore env if needed
cp ~/env.stack.backup .env.stack
# Confirm APP_URL is still http://PUBLIC_IP:8080
grep APP_URL .env.stack

# Rebuild and restart app + worker (same image)
docker compose -f docker-compose.stack.yml --env-file .env.stack up -d --build app worker
docker compose -f docker-compose.stack.yml --env-file .env.stack ps
curl -s http://127.0.0.1:8080/api/health
```

*Postgres data stays in volume `docapp_stack_pg_data`: replacing the project folder does **not** wipe the DB. The first build after big changes can take 15–30+ minutes on B2s.*

### 10.3 Method B: sync one file (fast for small fixes)

Example: you fixed `lib/auth/session.ts` locally. On **PC**:

```powershell
scp -i "C:\Users\YOU\Downloads\vm-docapp-poc_key.pem" `
  "C:\projects\docapp-poc\lib\auth\session.ts" `
  azureuser@PUBLIC_IP:~/docapp-poc/lib/auth/session.ts
```

On **VM**:

```bash
cd ~/docapp-poc
docker compose -f docker-compose.stack.yml --env-file .env.stack up -d --build app
# If the worker also imports the changed module:
docker compose -f docker-compose.stack.yml --env-file .env.stack up -d --build worker
```

> **Why rebuild?** The production image bakes the compiled Next.js output (`.next`) in at build time. Copying a `.ts` file into the container alone is not enough: `docker compose ... --build` re-runs the Dockerfile build.

### 10.4 What to rebuild when

| You changed... | Re-create / rebuild |
|----------------|--------------------|
| `app/` UI or API, `lib/` used by web, `proxy.ts` | app (`--build`) |
| `lib/` used by submit/backfill/reminders, `scripts/worker.ts` | worker (`--build`): usually rebuild both app + worker |
| `deploy/caddy/Caddyfile` | proxy (no app build): `up -d --force-recreate proxy` |
| `.env.stack` only | `up -d --force-recreate app worker` (no `--build`) |
| `prisma/migrations` | app `--build` (`start:migrate` applies on boot) |
| `package.json` dependencies | Full `--build app worker` (`npm ci` in the image) |

### 10.5 Verify after deploy

```bash
# On VM
docker compose -f docker-compose.stack.yml --env-file .env.stack ps
curl -s http://127.0.0.1:8080/api/health
docker compose -f docker-compose.stack.yml --env-file .env.stack logs app --tail 30

# On PC browser (hard refresh)
# http://PUBLIC_IP:8080/staff/login
```

---

## 11. VM management: stop when idle?

**Yes: stop (deallocate) the VM when you are not demoing.** You do **not** need it running 24/7 for a free-trial POC. Keeping it Running burns credit every hour.

### 11.1 States you will see

| State | Meaning | Compute billing | Your app |
|-------|---------|-----------------|----------|
| Running | VM on; Docker can run | Yes: paying | `http://PUBLIC_IP:8080` works (if the stack is up) |
| Stopped (deallocated) | CPU/RAM released | No compute (disk + static IP may still cost) | Site unreachable until Start + stack up |
| Stopped (not deallocated) / Hibernated | Rare / special | May still bill | Avoid: use the deallocating Stop in the portal |

### 11.2 How to stop and start

**Portal:** VM → **Stop** (confirm deallocate) → later **Start**.

**CLI (PC):**

```powershell
az vm deallocate -g rg-docapp-poc -n vm-docapp-poc
az vm start -g rg-docapp-poc -n vm-docapp-poc
az vm get-instance-view -g rg-docapp-poc -n vm-docapp-poc --query instanceView.statuses -o table
```

**Also enable Auto-shutdown** (Management tab / VM Operations) so overnight forgetfulness does not drain credit.

### 11.3 What survives stop vs what you must redo

| Item | Survives deallocate? | What you do after Start |
|------|----------------------|-------------------------|
| OS disk + project files under `/home/azureuser` | Yes | SSH in again |
| Docker images already built | Yes (on disk) | Usually no full rebuild |
| Docker volumes (Postgres, Redis, uploads) | Yes | Data still there |
| `.env.stack` secrets | Yes | Confirm `APP_URL` |
| Containers running | No: stopped with the VM | Start the stack again (below) |
| Public IP (Dynamic) | May CHANGE | Update NSG habits; set `APP_URL`; re-create app |
| Public IP (Static) | Same | `APP_URL` unchanged |
| Your home public IP (laptop) | May change (ISP) | Update NSG Source IP if SSH/8080 fail |

### 11.4 After every Start: bring the stack back

```powershell
# PC - SSH (quote key path)
ssh -i "C:\Users\YOU\Downloads\vm-docapp-poc_key.pem" azureuser@PUBLIC_IP
```

```bash
# VM - start containers (images already present → fast)
cd ~/docapp-poc
# If the public IP changed:
# nano .env.stack     # APP_URL=http://NEW_IP:8080
docker compose -f docker-compose.stack.yml --env-file .env.stack up -d
docker compose -f docker-compose.stack.yml --env-file .env.stack ps
curl -s http://127.0.0.1:8080/api/health
```

*If `up -d` fails because Docker was not running yet, wait 30 s after SSH and retry. You normally do **not** need `--build` after a simple stop/start.*

### 11.5 Impact summary

- **Stop when idle:** saves most of the free-trial credit; the demo site goes offline.
- **Start when needed:** a few minutes: Start VM → SSH → `compose up -d` → browse.
- **Data:** entities, cases and uploads remain (Docker volumes on the OS disk).
- **Risk:** a dynamic IP change breaks bookmarks and `APP_URL`: prefer a static IP, or update `APP_URL` after Start.
- **Do not** leave the VM Running overnight without Auto-shutdown unless you are actively testing.

---

## 12. Troubleshooting

| Symptom | Fix |
|---------|-----|
| UNPROTECTED PRIVATE KEY / bad permissions | `icacls` `/inheritance:r` + grant only your user `:R` |
| Permission denied (publickey) | Wrong `.pem` / username; key ACL; regenerate the login if the key is lost |
| SSH timeout | NSG 22 Source = your **current** public IP; VM Running |
| NSG save: `SourceAddressPrefix` missing | Use Source = IP Addresses + paste the IP (not an empty "My IP") |
| Cannot open :8080 in browser | NSG 8080 rule; `compose ps`; `curl` health on the VM |
| Login page OK but stays logged out | HTTP + Secure cookie issue: `APP_URL` must be `http://...` and `session.ts` uses `APP_URL` (not `NODE_ENV` alone); rebuild app |
| Copy link fails on `http://IP` | Expected: select the URL manually, or add HTTPS later |
| Compose build OOM / killed | Use B2s+; retry; ensure a 64 GiB OS disk |
| Prisma P1012 `url` in schema | Pin `prisma` / `@prisma/client` to 6.19.0 |
| Case stuck PROCESSING | The worker container must be up; the Redis password must match |
| Customer link shows `localhost` | `APP_URL=http://PUBLIC_IP:8080`; re-create app |

---

## 13. End-to-end checklist

- [ ] Free trial active; credit visible
- [ ] Local Path A proven (recommended)
- [ ] VM Ubuntu 22.04 B2s Running; `.pem` saved; public IP noted
- [ ] Disks: 64 GiB · no data disk · Delete with VM
- [ ] NSG: 22 + 8080 from your IP only; Source port `*`
- [ ] SSH works; Docker Engine + Compose OK on the VM
- [ ] Project uploaded; `.env.stack` has `OPENAI_API_KEY` + `APP_URL=http://PUBLIC_IP:8080`
- [ ] `compose up` healthy; seed done; browser login works
- [ ] Upload + submit smoke test; worker processed the job
- [ ] Know how to sync code (§10) and stop/start the VM (§11)
- [ ] Auto-shutdown and/or deallocate when idle
- [ ] Understood the §8 diagram map + §9 pending UAT items

> **One-line summary:** the free-trial VM runs the same Proxy · App · Worker · Queue · Postgres split as the UAT architecture diagram. After local fixes: scp/tar → rebuild app/worker (§10). When idle: deallocate the VM; after Start: `compose up -d` (§11). Map: §8 · ops: §9.

*Companion documents of the original project (not in this repository): Azure free-trial setup, local stack setup, deployment architecture, processing workflow, how-it-works.*

---

## 14. How this guide relates to POC-1

POC-1 generalises this guide so that it works for any application, and updates a few choices. Use POC-1 for new work; use this guide to see how a real Node.js app was hosted.

| Topic | This guide (as originally done) | POC-1 (maintained) | POC-1 doc |
|-------|---------------------------------|--------------------|-----------|
| Application | One specific Next.js + AI app | Swappable sample app (Flask) + [bring-your-own-app](../bring-your-own-app.md) contract | [architecture](../architecture.md) |
| Provisioning | Portal wizard only | Portal wizard **and** repeatable `az` scripts | [03](../03-vm-provisioning-and-sizing.md) |
| Ubuntu | 22.04 LTS | 24.04 LTS (22.04 also works) | [03](../03-vm-provisioning-and-sizing.md) |
| SSH key | Portal-generated `.pem` | Your own Ed25519 key (`ssh-keygen`) | [04](../04-os-and-ssh.md) |
| Docker install | `curl get.docker.com \| sh` via SSH | Docker apt repo via cloud-init on first boot, with log rotation | [05](../05-docker-on-the-vm.md) |
| OS disk | Premium SSD | Standard SSD (cheaper for a lab) | [03](../03-vm-provisioning-and-sizing.md) |
| Network / NSG | Wizard defaults, NIC NSG | Planned VNet + subnets, subnet NSG, scripted rules, `update-my-ip.sh` | [02](../02-networking.md) |
| Public IP | "Prefer static"; dynamic may change | Standard SKU, always static (Basic/dynamic IPs are retired) | [02](../02-networking.md) |
| HTTPS | Pending | Built in: `PROXY_MODE=https` with Let's Encrypt on the free DNS label | [07](../07-domain-and-https.md) |
| Container limits | Pending | Memory limits on every service | [05](../05-docker-on-the-vm.md) |
| Network isolation | One bridge network | `edge` + `internal` backend network | [08](../08-container-networking.md) |
| Backups | Pending (manual `pg_dump` example) | `backup.sh` / `restore.sh` with retention and tested drill, disk snapshots | [11](../11-backup-recovery-storage.md) |
| Monitoring | `docker compose logs`, portal metrics | + readiness/heartbeat checks, JSON logs, CPU alert script | [10](../10-monitoring-logging-health.md) |
| Code sync | Manual tar/scp commands | `sync.ps1` + `install-release.sh` (keeps `.env`, fixes CRLF) | [06](../06-deployment-and-reverse-proxy.md) |
| Teardown | Not covered | `99-teardown.sh` + verification | [15](../15-cleanup-and-decommission.md) |
