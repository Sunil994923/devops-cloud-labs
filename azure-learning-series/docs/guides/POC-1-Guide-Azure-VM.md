# POC-1 Guide · Azure VM end to end

**Read this to understand POC-1; use the [runbook](../runbooks/POC-1-Runbook-Azure-VM.md) to do it.** Topic depth lives in the [16 topic documents](../README.md#3-poc-1-topic-documents).

## 1. Goal and outcome

**Goal:** learn the full lifecycle of hosting an application on an Azure VM: provision, secure, deploy, expose over HTTPS, operate, recover, optimise cost, and decommission.

**Outcome:** one Ubuntu VM in its own resource group, running a 5-container stack behind Caddy, reachable by you and invited teammates at `http://<PUBLIC_IP>:8080` or `https://<label>.<region>.cloudapp.azure.com`, with auto-shutdown, a CPU alert, tested backups, and a one-command teardown.

**Not in scope (later POCs):** load balancers and gateways, managed databases, private endpoints, Bastion, Key Vault, Log Analytics, Azure Backup, scale sets, Terraform/Bicep, CI/CD to Azure. [architecture.md §5](../../01-azure-vm-poc/docs/architecture.md#5-this-vm-vs-a-production-managed-services-target) maps each one to its POC.

## 2. The big picture

```mermaid
flowchart TB
    subgraph L1["Layer 1 · Azure (infra/)"]
        rg[Resource group] --> net[VNet + subnets] --> nsg[NSG] --> pip[Static public IP + DNS] --> vm[VM + auto-shutdown + alert]
    end
    subgraph L2["Layer 2 · VM host (host/, cloud-init)"]
        docker[Docker + log rotation] --- ssh[SSH hardening] --- upd[OS updates + swap]
    end
    subgraph L3["Layer 3 · Platform (platform/)"]
        caddy["Caddy: http :8080 or https :80/:443<br/>timeouts · body limit · headers · access log"]
    end
    subgraph L4["Layer 4 · Application (sample-app/)"]
        web[web] --- worker[worker] --- queue[(queue)] --- db[(db)]
    end
    L1 --> L2 --> L3 --> L4
    ops["ops/: sync · deploy · smoke test · status · backup · restore"] -.-> L3
    ops -.-> L4
```

## 3. Concepts in the order you meet them

| Phase | Concepts | Topic doc |
|-------|----------|-----------|
| Plan | subscription, RG, region, quotas, providers, tags, budgets | [01](../../01-azure-vm-poc/docs/01-subscription-and-resource-group.md) |
| Network | VNet/CIDR, subnets, NSG priority & statefulness, source vs destination port, Standard static IP, DNS label | [02](../../01-azure-vm-poc/docs/02-networking.md) |
| Compute | size families, burstable credits, image, Trusted launch, OS disk types, cloud-init | [03](../../01-azure-vm-poc/docs/03-vm-provisioning-and-sizing.md) |
| Access | SSH keys, host keys, sshd drop-in order, shared responsibility, recovery tools | [04](../../01-azure-vm-poc/docs/04-os-and-ssh.md) |
| Runtime | Docker apt repo, docker group, log rotation, restart policies, limits | [05](../../01-azure-vm-poc/docs/05-docker-on-the-vm.md) |
| Deploy | compose layering, reverse proxy, timeouts, health-gated deploy, smoke test, update matrix | [06](../../01-azure-vm-poc/docs/06-deployment-and-reverse-proxy.md) |
| Expose | DNS, TLS, ACME HTTP-01, port-80 trade-off, HSTS, secure context | [07](../../01-azure-vm-poc/docs/07-domain-and-https.md) |
| Isolate | user-defined networks, service DNS, `internal` networks, `expose` vs `ports` | [08](../../01-azure-vm-poc/docs/08-container-networking.md) |
| Share | stateless web tier, polling vs push, 202 + worker, connection pools | [09](../../01-azure-vm-poc/docs/09-multi-user-access.md) |
| Observe | liveness vs readiness, heartbeats, JSON logs, host metrics, alert rules | [10](../../01-azure-vm-poc/docs/10-monitoring-logging-health.md) |
| Protect data | named volumes, pg_dump vs snapshot, 3-2-1, RPO/RTO, restore drills | [11](../../01-azure-vm-poc/docs/11-backup-recovery-storage.md) |
| Secure | defence in depth per layer, secrets handling, leak response | [12](../../01-azure-vm-poc/docs/12-security-best-practices.md) |
| Pay less | VM states, what bills when, levers | [13](../../01-azure-vm-poc/docs/13-cost-and-vm-lifecycle.md) |
| Fix | outside-in method, timeout vs refused, symptom table, tuning | [14](../../01-azure-vm-poc/docs/14-troubleshooting-and-performance.md) |
| Finish | RG deletion, orphans, verification | [15](../../01-azure-vm-poc/docs/15-cleanup-and-decommission.md) |

## 4. Every file explained

### Layer 1 · `infra/`

| File | What it does | Key details |
|------|--------------|-------------|
| `azure-cli/vars.env.example` | All names and settings for the scripts | Copy to `vars.env` (git-ignored). Names follow [naming-and-tagging](../conventions/naming-and-tagging.md) |
| `azure-cli/_common.sh` | Sourced by every script | Loads `vars.env`, checks `az login`, sets subscription, `MSYS_NO_PATHCONV` for Git Bash, helpers `require`, `my_public_ip`, `native_path` |
| `azure-cli/01-resource-group.sh` | Preflight + RG with tags | Calls `shared/scripts/az-preflight.sh` |
| `azure-cli/02-network.sh` | VNet, `snet-app`, reserved `snet-data`, static Standard public IP + DNS label | Public IP created separately so it outlives the VM if you want |
| `azure-cli/03-nsg.sh` | NSG + rules + attach to subnet | Sources are your `/32`; `ENABLE_HTTPS` adds 80 (Internet) + 443 |
| `azure-cli/04-vm.sh` | The VM | Ubuntu 24.04, SSH key, `--nsg ""`, 64 GiB Standard SSD, delete disk/NIC with VM, cloud-init, boot diagnostics |
| `azure-cli/05-auto-shutdown.sh` | Daily deallocation | Time in **UTC** |
| `azure-cli/06-monitoring-alerts.sh` | Action group (email) + CPU metric alert | Host metrics only, no agent |
| `azure-cli/07-lifecycle.sh` | `status` / `start` / `stop` (deallocate) / `ip` | Day-2 |
| `azure-cli/08-snapshot.sh` | Incremental OS-disk snapshots | `create` / `list` / `delete` |
| `azure-cli/update-my-ip.sh` | Re-points admin NSG rules to your current IP | For when your ISP changes your IP |
| `azure-cli/99-teardown.sh` | Billing check, then RG deletion with typed confirmation | Uses `shared/scripts/` |
| `cloud-init/docker-host.yaml` | First-boot Docker host setup | Docker apt repo, `daemon.json` log rotation, docker group for UID 1000 |

### Layer 2 · `host/` (run on the VM)

| File | What it does |
|------|--------------|
| `install-docker.sh` | Same as cloud-init, for VMs created without it; idempotent |
| `harden-ssh.sh` | Key-only, no root, `AllowUsers`, `MaxAuthTries 3`; validates with `sshd -t` before reload |
| `os-updates.sh` | Enables unattended security upgrades, reports pending reboot |
| `swap.sh` | Swap file (default 2 GiB) + `vm.swappiness=10` |

### Layer 3 · `platform/`

| File | What it does |
|------|--------------|
| `compose.proxy.yaml` | Caddy service; mounts `caddy/` read-only; `caddy_data` volume for certificates; joins `edge` |
| `compose.http.yaml` / `compose.https.yaml` | Port mappings: `HTTP_PORT:8080`, or `80` + `443`. Chosen by `PROXY_MODE` |
| `caddy/common.caddy` | Shared directives: gzip, body limit, `reverse_proxy {$UPSTREAM}` with 130 s timeouts, security headers, JSON access log |
| `caddy/http.Caddyfile` | `:8080`, no TLS, admin API off |
| `caddy/https.Caddyfile` | `{$SITE_DOMAIN}` with automatic certificates, HSTS |

### Layer 4 · `sample-app/` (the swappable part)

| File | What it does |
|------|--------------|
| `compose.app.yaml` | `db` (Postgres 16), `queue` (Redis 7, password, AOF), `web` (build, healthcheck `/ready`), `worker` (same image, heartbeat healthcheck); `backend` internal network; volumes; memory limits |
| `Dockerfile` | Multi-stage: wheels built in one stage, slim runtime, non-root UID 10001, `/data/uploads` owned by the app user |
| `gunicorn.conf.py` | 2 processes × 4 threads (gthread), bind `0.0.0.0:8000` |
| `sampleapp/config.py` | All settings from environment variables, validated |
| `sampleapp/web.py` | Flask routes: UI, `/health`, `/ready`, `/api/jobs` (202), `/api/info`, `/api/slow`; JSON access log; `X-Served-By`; drains oversized bodies before 413 |
| `sampleapp/worker.py` | Queue consumer, idempotent processing, stale-job recovery, heartbeat, graceful SIGTERM |
| `sampleapp/store.py` | `PostgresStore` (connection pool, advisory-lock schema init) and `MemoryStore` (tests) |
| `sampleapp/jobqueue.py` | `RedisQueue` (LPUSH/BRPOP) and `MemoryQueue` |
| `sampleapp/processing.py` | The "work": size, SHA-256, lines, words |
| `sampleapp/templates/index.html` | Shared job board, polling every 3 s, output via `textContent` |
| `tests/test_app.py` | 15 unit tests on the in-memory backend |

### `ops/`

| File | Runs on | What it does |
|------|---------|--------------|
| `compose.sh` / `compose.ps1` | VM / PC | `docker compose` with the platform + app layers merged; validates `PROXY_MODE` |
| `deploy.sh` | VM (and CI) | Secret check → build → `up --wait` → smoke test → deployment log |
| `smoke-test.sh` | VM / PC / CI | Health → ready → submit → worker done, through the proxy |
| `status.sh` | VM | Host, containers, resources, disk, recent errors |
| `backup.sh` / `restore.sh` | VM (and CI) | `pg_dump` + uploads tarball with retention / safe restore |
| `install-release.sh` | VM | Replaces the release folder, keeps `.env`, fixes CRLF + exec bits |
| `package.ps1` / `sync.ps1` | PC | Pack (excluding secrets) → `scp` → install → optional deploy |

### Repository level

| File | What it does |
|------|--------------|
| `shared/scripts/az-preflight.sh` | Login, subscription state, providers, size availability, quotas |
| `shared/scripts/billing-check.sh` | Lists resources that bill even when VMs are stopped |
| `shared/scripts/cleanup-rg.sh` | Typed-confirmation RG delete + verification |
| `.github/workflows/ci.yml` | shellcheck, link check, gitleaks, unit tests, Caddy/compose validation, full-stack deploy + smoke + backup/restore |
| `.gitignore` / `.gitattributes` / `.editorconfig` / `.gitleaks.toml` | Secrets never committed, LF for scripts, CRLF for `.ps1`, placeholder allowlist |
| `tools/link_check_md.py` | Fails CI on broken relative links in Markdown |

## 5. Reused from earlier work

| From | Reused as |
|------|-----------|
| [devops-learning-series](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series) | Doc template (what/why/how/hands-on/expected/errors), repo layout (guides, runbooks, per-POC docs), path-filtered CI, link checker, smoke-test/health-check script style, multi-stage Dockerfile, non-root containers |
| A previous real-world VM deployment ([anonymised guide](../../01-azure-vm-poc/docs/reference/azure-vm-beginner-guide.md)) | The 5-container split, proxy-timeout, shared-storage, base-URL, Secure-cookie, NSG and stop/start lessons, generalised in the [case study](../../01-azure-vm-poc/docs/case-study-multi-container-app.md). No code or configuration was copied |

## 6. Self-check

You have understood POC-1 when you can answer, without notes:

1. Why does the database have no `ports:` mapping, and how would you prove it isn't reachable from the internet?
2. What exactly keeps billing after `07-lifecycle.sh stop`, and what brings the cost to zero?
3. Why must port 80 be open to the internet in HTTPS mode while 443 is not?
4. A job stays `queued`. List the three checks you would run, in order.
5. What changes, file by file, to host a different application?

More: [interview-questions.md](../../01-azure-vm-poc/docs/interview-questions.md).
