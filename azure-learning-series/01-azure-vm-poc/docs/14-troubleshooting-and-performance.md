# 14 · Troubleshooting and performance

## 1. Method: work from the outside in

```mermaid
flowchart LR
    A["1 Azure<br/>VM running? NSG? IP?"] --> B["2 Network<br/>port reachable?"]
    B --> C["3 Host<br/>disk, memory, Docker up?"]
    C --> D["4 Containers<br/>healthy? restarting?"]
    D --> E["5 App<br/>logs, /ready, errors"]
```

**Timeout vs refused tells you the layer:** a *timeout* means traffic is being dropped (NSG, VM off, wrong IP); *connection refused* means you reached the VM but nothing listens on that port (container down, wrong port).

```bash
# 1 Azure (Cloud Shell / Git Bash)
./07-lifecycle.sh status
az network nsg rule list -g rg-azlab-dev-cin --nsg-name nsg-azlab-app-dev-cin -o table
curl -s https://api.ipify.org; echo        # is this still the IP in the rules?

# 2 Network (PC PowerShell)
Test-NetConnection <PUBLIC_IP> -Port 22
Test-NetConnection <PUBLIC_IP> -Port 8080

# 3-5 VM
./ops/status.sh
./ops/compose.sh logs --tail 50 <service>
curl -s localhost:8080/ready
```

Can't SSH at all? Portal → VM → **Help → Boot diagnostics** (screenshot + serial log), **Serial console**, **Run command → RunShellScript** (runs as root without SSH), **Reset password / Reset SSH public key**.

## 2. Symptom → fix

| # | Symptom | Likely cause | Check | Fix |
|---|---------|--------------|-------|-----|
| 1 | SSH: `UNPROTECTED PRIVATE KEY FILE` | Key permissions on Windows | — | `icacls` (doc 04) |
| 2 | SSH: `Permission denied (publickey)` | Wrong key/user | `ssh -v ...` | Correct `-i` and `azureuser`; reset SSH key in portal |
| 3 | SSH or browser **times out** | NSG source IP outdated; VM deallocated | `07-lifecycle.sh status`, your IP | `update-my-ip.sh`; start VM |
| 4 | Portal NSG save error `SourceAddressPrefix` | "My IP address" empty | — | Source = IP Addresses + paste IP |
| 5 | Browser **connection refused** on 8080 | Proxy not running / wrong `HTTP_PORT` | `./ops/compose.sh ps proxy` | `up -d --wait`; align port in `.env` + NSG |
| 6 | **502 Bad Gateway** | web unhealthy/restarting | `./ops/compose.sh ps web`, `logs web` | Fix the web error; wait for healthy after deploy |
| 7 | **504** after 130 s on a slow request | Proxy `read_timeout` reached | proxy log `"status":504` | Move slow work to the worker (202 + poll), or raise the timeout deliberately |
| 8 | **413** on upload | Over `MAX_UPLOAD_MB` (app) or `MAX_BODY_SIZE` (proxy) | Response body says which | Raise **both** limits together, keeping proxy ≥ app |
| 9 | Jobs stuck `queued` | Worker down / can't reach queue | `ps worker`, `logs worker` | `up -d worker`; check `REDIS_PASSWORD` |
| 10 | Jobs stuck `processing` | Worker crashed mid-job | worker logs | Auto: re-queued after `STALE_SECONDS` (300) or on worker restart |
| 11 | Links point to `localhost` | `PUBLIC_BASE_URL` not set | `/api/info` | Set it, `up -d --wait` |
| 12 | db `unhealthy`, auth errors after changing `.env` | Postgres keeps the password it was **initialised** with | `logs db` | Restore the old password, or `ALTER USER` (doc 12) |
| 13 | Build killed / `exit code 137` / VM freezes | Out of memory | `dmesg -T \| grep -i oom`, `free -m` | `host/swap.sh`; bigger size; build elsewhere |
| 14 | `no space left on device` | Images/build cache/logs | `df -h /`, `docker system df` | `docker image prune -f`, `docker builder prune -f`; resize disk |
| 15 | HTTPS: certificate not issued | Port 80 closed / DNS wrong / rate limit | `logs proxy` | Doc 07 |
| 16 | Login loops / copy button broken on `http://IP` | Secure cookies / Clipboard API need HTTPS | browser dev tools | HTTPS (doc 07) |
| 17 | Everything slow, CPU ~20 % flat | B-series out of CPU credits | Metrics: CPU Credits Remaining | Wait/idle, reduce load, or a non-burstable size |
| 18 | `docker: permission denied ... docker.sock` | Not in `docker` group / not re-logged | `id -nG` | Log out and in |
| 19 | `bash: ./ops/x.sh: /usr/bin/env: 'bash\r'` | CRLF line endings | `file ops/x.sh` | `sed -i 's/\r$//' ops/*.sh` (`install-release.sh` does it) |
| 20 | Upload request hangs instead of 413 | App rejected the body without reading it while the proxy was still sending | — | Fixed in `web.py` (`_drain_request_body`): found during local testing of this POC |

## 3. Performance

| Area | What this POC does | How to tune / measure |
|------|-------------------|------------------------|
| Request concurrency | gunicorn `WEB_WORKERS=2` processes × 4 threads (gthread) = 8 concurrent requests | Raise threads for I/O-bound apps; processes ≈ vCPUs for CPU-bound |
| Request duration | Proxy `read_timeout` 130 s is the hard per-request limit. gunicorn's `timeout` (gthread) only restarts **hung worker processes**; it does not cut long requests | Keep requests short; long work → worker |
| Background throughput | 1 worker × 1 job at a time | `--scale worker=N` (doc 09); watch CPU |
| Database connections | Pool of `DB_POOL_SIZE=5` per process | (web processes + workers) × pool < Postgres `max_connections` (100) |
| Memory | Limits: db 384m, web 384m, worker 256m, queue/proxy 128m | `docker stats`; raise the limit if a container is OOM-killed (`docker inspect ... .State.OOMKilled`) |
| Disk | Standard SSD | Premium SSD for DB-heavy apps (doc 03) |
| Compression | Caddy `encode gzip` | — |
| Edge | none | CDN / Front Door (later) |

Quick load test from your PC (Git Bash), using [hey](https://github.com/rakyll/hey) or a plain curl loop:

```bash
hey -n 500 -c 20 http://<PUBLIC_IP>:8080/health            # requests/s, latency percentiles
for i in $(seq 1 100); do curl -s -o /dev/null -w "%{time_total}\n" http://<PUBLIC_IP>:8080/api/jobs; done | sort -n | tail -3
```

Timeout experiment (shows rows 7 and the gthread note above):

```bash
curl -s -o /dev/null -w "%{http_code} in %{time_total}s\n" "http://<PUBLIC_IP>:8080/api/slow?seconds=5"     # 200
curl -s -o /dev/null -w "%{http_code} in %{time_total}s\n" "http://<PUBLIC_IP>:8080/api/slow?seconds=140"   # 504 at 130 s (measured)
```

## 4. Evidence to collect before asking for help

```bash
./ops/status.sh > /tmp/status.txt 2>&1
./ops/compose.sh ps -a >> /tmp/status.txt
./ops/compose.sh logs --since 30m --no-color > /tmp/logs.txt
# Never share .env, vars.env or keys. Check logs.txt for secrets before sending it.
```
