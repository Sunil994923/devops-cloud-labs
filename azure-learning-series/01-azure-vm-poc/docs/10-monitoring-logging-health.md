# 10 · Monitoring, logging and health checks

## 1. What is it?

Three layers of "is it OK?":

| Layer | Signal | Tool in POC-1 |
|-------|--------|---------------|
| Azure (VM) | CPU %, CPU credits, network, disk IOPS, availability | Azure Monitor **host metrics** (free, automatic) + a CPU alert (`06-monitoring-alerts.sh`) |
| Host (OS + Docker) | memory, disk space, container status, restarts | `ops/status.sh`, `docker stats`, `docker system df` |
| Application | liveness, readiness, request logs, job outcomes | `/health`, `/ready`, worker heartbeat, JSON logs, `ops/smoke-test.sh` |

## 2. Why?

You want to learn about a problem **before your users do**, and when they do report one, you want the evidence: which request, which container, what error, when.

## 3. How it works

### Health checks (Compose)

| Service | Check | Meaning |
|---------|-------|---------|
| db | `pg_isready` | Postgres accepts connections |
| queue | `redis-cli ping` (password via `REDISCLI_AUTH`, not on the command line) | Redis answers |
| web | `GET /ready` | Web can reach **both** db and queue (readiness). `/health` = process alive only (liveness) |
| worker | heartbeat file younger than 30 s (`python -m sampleapp.worker --check`) | The worker loop is running, not stuck |
| proxy | none (Caddy is up or not); verified end-to-end by the smoke test | |

`depends_on: condition: service_healthy` uses these checks for start order; `up --wait` uses them to decide that a deploy succeeded.

**Why separate liveness and readiness?** If the database restarts, `/ready` fails (stop sending traffic) but `/health` passes (don't kill a perfectly good process). Load balancers in POC-2 use exactly this distinction.

### Logs

- Every app container writes **one JSON object per line** to stdout (`sampleapp/logs.py`); Caddy writes JSON access logs. Docker stores them (rotated: 10 MB × 3 per container, doc 05).
- Health probes are excluded from the app's access log to keep the noise down.

### Azure Monitor

- **Platform (host) metrics** are collected for every VM at no cost: Percentage CPU, Network In/Out, Disk Read/Write, **CPU Credits Remaining/Consumed** (B-series), VM Availability.
- **Guest OS metrics and logs** (memory, disk space inside the VM, syslog, container logs) need the Azure Monitor Agent + a Log Analytics workspace, billed per GB ingested. That's POC-5.
- **Alert rule → action group → email.** `06-monitoring-alerts.sh` creates one CPU alert (avg > 80 % for 15 min).

## 4. Real world

Central log store (Log Analytics / ELK / Loki), dashboards (Azure Workbooks / Grafana), alerts on symptoms users feel (error rate, latency, queue age) rather than only on CPU, synthetic checks from outside (Application Insights availability tests), and on-call runbooks linked from each alert.

## 5. Hands-on

```bash
# VM
./ops/status.sh                                     # one-screen summary
./ops/compose.sh ps                                 # health per service
./ops/compose.sh logs -f --tail 20 web worker       # follow app logs
./ops/compose.sh logs proxy | tail -n 5             # access log (JSON)
./ops/compose.sh logs --since 30m | grep '"level": "ERROR"'
docker inspect --format '{{json .State.Health}}' azlab-web-1 | python3 -m json.tool | head -20
curl -s localhost:8080/ready                         # {"checks":{"database":"ok","queue":"ok"},...}
```

From your PC (an external check, the way a user sees it):

```bash
# Git Bash
./ops/smoke-test.sh http://<PUBLIC_IP>:8080
```

Azure:

```bash
# Cloud Shell / Git Bash   (set ALERT_EMAIL in vars.env first)
./06-monitoring-alerts.sh
az monitor metrics list --resource $(az vm show -g rg-azlab-dev-cin -n vm-azlab-dev-cin --query id -o tsv) \
  --metric "Percentage CPU" --interval PT5M -o table | tail -n 5
```

Portal: VM → **Monitoring → Metrics** → add *Percentage CPU* and *CPU Credits Remaining*; **Alerts** shows fired alerts.

**Break it on purpose** (VM) and watch each layer react:

```bash
./ops/compose.sh stop queue        # /ready → 503 "queue": "error...", web turns unhealthy, submits fail fast
./ops/compose.sh start queue       # recovers by itself
./ops/compose.sh stop worker       # jobs stay "queued"; the board shows the queue depth growing
./ops/compose.sh start worker      # backlog drains
```

## 6. Expected output

```text
$ ./ops/status.sh
== Containers ==
SERVICE   STATUS                    PORTS
db        Up 2 hours (healthy)      5432/tcp
proxy     Up 2 hours                0.0.0.0:8080->8080/tcp
queue     Up 2 hours (healthy)      6379/tcp
web       Up 2 hours (healthy)      8000/tcp
worker    Up 2 hours (healthy)
== Recent errors (last 15 min) ==
none
```

App log line:

```json
{"ts": "2026-11-25T10:46:19.990+00:00", "level": "INFO", "logger": "sampleapp.web", "msg": "request", "method": "POST", "path": "/api/jobs", "status": 202, "ms": 7.9, "client": "203.0.113.25"}
```

## 7. Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| A container is `(unhealthy)` | Its check fails | `docker inspect --format '{{json .State.Health}}' <name>`: the last output explains why |
| `Restarting (1)` loop | Crash at start (bad env, dependency down) | `./ops/compose.sh logs <service>` |
| No logs before a crash | Log rotated away, or the container was re-created | Logs belong to a container; `down`/re-create loses them. Ship logs centrally (POC-5) |
| Alert never fires | Threshold not reached, wrong scope, or action group email unconfirmed | Check the action group email; test with `yes > /dev/null &` |
| Memory not in Azure metrics | Host metrics don't see inside the guest | `free -m` / `docker stats`; Azure Monitor Agent in POC-5 |
