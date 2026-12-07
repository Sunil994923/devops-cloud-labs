# 06 · Application deployment and reverse proxy

## 1. What is it?

Deployment = getting the POC folder onto the VM, giving it a `.env`, and starting the stack with `ops/deploy.sh`. The **reverse proxy** (Caddy) is the single front door: it is the only container with host ports and forwards each request to the application (`UPSTREAM=web:8000`).

## 2. Why a reverse proxy?

| Without proxy (app publishes its own port) | With proxy |
|---------------------------------------------|-----------|
| TLS must be implemented in every app | TLS + certificates handled once (doc 07) |
| Timeouts, body limits, headers differ per app | One place: `platform/caddy/common.caddy` |
| Each service exposes a port to the internet | Only the proxy is exposed; app, worker, queue and db are internal |
| Swapping or adding apps changes firewall rules | Change `UPSTREAM`; firewall unchanged |

## 3. How it works

### Compose layering

`ops/compose.sh` merges three files into one project called `azlab`:

```text
platform/compose.proxy.yaml     proxy service, caddy volumes, "edge" network
platform/compose.<mode>.yaml    ports: 8080 (http)  or  80 + 443 (https)    ← PROXY_MODE in .env
sample-app/compose.app.yaml     web, worker, queue, db, "backend" network, data volumes  ← APP_COMPOSE
```

Paths in all files are relative to the POC root (`--project-directory`). One `.env` file (from `.env.example`) feeds both layers. `ops/compose.ps1` does the same on Windows.

### Proxy settings that matter (`platform/caddy/common.caddy`)

| Setting | Value | Lesson |
|---------|-------|--------|
| `reverse_proxy {$UPSTREAM}` | `web:8000` | Docker DNS resolves the service name |
| `read_timeout` / `write_timeout` | 130 s | The effective per-request limit: a response slower than this is cut off with **504 Gateway Timeout**. It must be longer than the slowest legitimate request (verified: a 125 s request succeeds, a 140 s one gets 504 at 130 s) |
| `request_body max_size` | `MAX_BODY_SIZE` (12 MB) | Rejects huge uploads at the edge. Keep it slightly above the app's `MAX_UPLOAD_MB` (10 MB); multipart encoding adds overhead |
| Security headers | `nosniff`, `X-Frame-Options DENY`, no `Server` header | Cheap hardening for every app behind it |
| `log { format json }` | stdout | `docker compose logs proxy` shows every request with status and duration |
| `admin off` | | No admin API inside the container; config changes = restart the proxy |

### Deploy script (`ops/deploy.sh`)

1. Refuses to run with `change-me` passwords.
2. `build` → `up -d --remove-orphans --wait` (waits until every healthcheck is healthy, up to 300 s).
3. Runs `ops/smoke-test.sh` through the proxy: health → ready → submit job → worker finishes it.
4. Appends a line to `~/.azlab-deployments.log` (a simple deployment history).

## 4. Real world

Images are built once in CI, scanned, pushed to a registry and deployed by tag: "build once, deploy many" (POC-9). Proxies/gateways are managed services (Application Gateway, Front Door) in front of several VMs. The principles (one entry point, explicit timeouts, health-gated rollout, smoke test after every deploy) stay the same.

## 5. Hands-on

### First deployment

```powershell
# PC (PowerShell), repo root
cd 01-azure-vm-poc
.\ops\sync.ps1 -VmHost <PUBLIC_IP> -KeyPath "$HOME\.ssh\azlab_ed25519"
```

```bash
# VM
cd ~/azlab/01-azure-vm-poc
cp .env.example .env
sed -i "s/^POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$(openssl rand -hex 24)/" .env
sed -i "s/^REDIS_PASSWORD=.*/REDIS_PASSWORD=$(openssl rand -hex 24)/" .env
sed -i "s#^PUBLIC_BASE_URL=.*#PUBLIC_BASE_URL=http://$(curl -s https://api.ipify.org):8080#" .env
nano .env                      # review everything once
./ops/deploy.sh                # first build: a few minutes
```

Browser on your PC: `http://<PUBLIC_IP>:8080`.

Alternative to `sync.ps1`: clone on the VM. The repo is private, so use a GitHub fine-grained token with read-only access to this one repo, or a deploy key. Then `cd azure-learning-series/01-azure-vm-poc`. The scripts work from any location.

### Updating a running deployment

The VM does not watch your laptop. After changing files locally:

| You changed... | Do this (PC) | Then (VM, if not using `-Deploy`) | Rebuild? |
|----------------|--------------|------------------------------------|----------|
| App code (`sample-app/`) | `.\ops\sync.ps1 ... -Deploy` | `SERVICES="web worker" ./ops/deploy.sh` | **Yes**: the code is baked into the image at build time |
| Only `.env` on the VM | — | `./ops/compose.sh up -d --wait` (Compose re-creates the containers whose settings changed) | No |
| Caddyfile | `.\ops\sync.ps1 ...` | `./ops/compose.sh restart proxy` (or `up -d --force-recreate proxy`) | No |
| Python dependencies | `.\ops\sync.ps1 ... -Deploy` | full `./ops/deploy.sh` | Yes |
| Compose files | `.\ops\sync.ps1 ... -Deploy` | `./ops/deploy.sh` | Depends |

`install-release.sh` (run by `sync.ps1`) replaces the folder but **keeps `.env`**, and never touches Docker volumes: the database, uploads and certificates survive every deploy.

Copying one file is also fine for a quick fix:

```powershell
scp -i "$HOME\.ssh\azlab_ed25519" .\sample-app\sampleapp\web.py azureuser@<PUBLIC_IP>:~/azlab/01-azure-vm-poc/sample-app/sampleapp/web.py
```

then `SERVICES=web ./ops/deploy.sh` on the VM.

### Rollback (simple form)

Images are tagged `azlab-sample-app:${APP_VERSION}`. Bump `APP_VERSION` in `.env` for each release; to roll back, set the previous version and run `./ops/compose.sh up -d --wait` (the old image is still on disk unless pruned).

## 6. Expected output

```text
==> Building images
==> Starting containers (waits for healthchecks)
 ✔ Container azlab-db-1      Healthy
 ✔ Container azlab-queue-1   Healthy
 ✔ Container azlab-web-1     Healthy
 ✔ Container azlab-worker-1  Healthy
NAME             SERVICE  STATUS                   PORTS
azlab-db-1       db       Up 40 seconds (healthy)  5432/tcp
azlab-proxy-1    proxy    Up 30 seconds            0.0.0.0:8080->8080/tcp
azlab-queue-1    queue    Up 40 seconds (healthy)  6379/tcp
azlab-web-1      web      Up 30 seconds (healthy)  8000/tcp
azlab-worker-1   worker   Up 20 seconds (healthy)
Smoke test against http://127.0.0.1:8080
  PASS GET /health
  PASS GET /ready (database + queue)
  PASS POST /api/jobs -> 202, job 352148f0b8ca43f89f2fc7b97c68d74d
  PASS worker processed job (status=done)
All checks passed.
```

Only `proxy` shows `0.0.0.0:...->` in PORTS. `5432/tcp` and `6379/tcp` are container-internal ports, **not** published on the VM.

## 7. Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| `Bind for 0.0.0.0:8080 failed: port is already allocated` | Something else uses the port | `sudo ss -tlnp \| grep 8080`; or set `HTTP_PORT` + `PUBLIC_BASE_URL` + the NSG rule to another port |
| `set POSTGRES_PASSWORD in .env` | `.env` missing values | Fill `.env` |
| Browser **502** right after deploy | web not healthy yet (Caddy is up first) | Wait; `./ops/compose.sh ps`; `logs web` |
| Links/`Location` header show `localhost` | `PUBLIC_BASE_URL` not set for the VM | Set it, `./ops/compose.sh up -d --wait` |
| Code change not visible | Container still runs the old image | Rebuild: `SERVICES="web worker" ./ops/deploy.sh`; hard-refresh the browser |
| `tar: Ignoring unknown extended header keyword 'SCHILY.fflags'` | Windows tar metadata | Harmless (filtered by `install-release.sh`) |
| `bash\r: No such file or directory` | Script saved with CRLF | `install-release.sh` strips CRLF; `.gitattributes` keeps `*.sh` LF |
| `dependency failed to start: container azlab-db-1 is unhealthy` | DB failed to init (often wrong password on an **existing** volume) | The password is set only when the volume is first created. Use the original password, or reset: `./ops/compose.sh down -v` (**deletes data**) |
