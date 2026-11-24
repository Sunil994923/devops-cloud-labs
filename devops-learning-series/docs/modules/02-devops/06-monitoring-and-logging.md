# Module 06 – Monitoring & Logging

**Level:** Intermediate · **Time:** ~50 min · **Files:** [`app/metrics.py`](../../../02-devops-poc/app/metrics.py), [`app/logging_config.py`](../../../02-devops-poc/app/logging_config.py), [`monitoring/`](../../../02-devops-poc/monitoring)

## Learning objectives
- Explain the three pillars of observability: **metrics, logs, traces**.
- Run Prometheus + Grafana locally, read dashboards and see alerts fire.
- Search structured JSON logs and follow one request by its request ID.

---

## 1. What is it?
| Pillar | Answers | Tool here | Production examples |
|---|---|---|---|
| **Metrics** | *How much / how fast / how often?* (numbers over time) | Prometheus + Grafana | Prometheus, Datadog, CloudWatch, Azure Monitor |
| **Logs** | *What exactly happened?* (events with details) | `docker logs` + JSON logs | Loki, ELK/OpenSearch, Splunk |
| **Traces** | *Where did the time go across services?* | (request ID as a first step) | OpenTelemetry, Jaeger, Tempo |

**Monitoring** tells you *that* something is wrong (alerts); **observability** helps you find out *why*.

### What to measure – the RED method (for services)
- **R**ate – requests per second → `http_requests_total`
- **E**rrors – failed requests → `http_requests_total{status=~"5.."}`
- **D**uration – latency → `http_request_duration_seconds` (histogram → p95)

## 2. Why?
You cannot fix what you cannot see. Monitoring detects outages before users report them, shows the impact of each deployment, and provides the data for post-mortems and the DORA metric "time to restore".

## 3. How it works internally
```mermaid
flowchart LR
    subgraph apps["devops-net network"]
        D["app-dev /metrics"]
        Q["app-qa /metrics"]
        P["app-prod /metrics"]
        PR["Prometheus<br/>scrapes every 10s<br/>evaluates alert rules"]
        G["Grafana<br/>dashboards"]
    end
    PR -- "HTTP GET (pull)" --> D & Q & P
    G -- PromQL queries --> PR
    D & Q & P -- "JSON logs to stdout" --> DL[("Docker log files<br/>json-file driver, rotated")]
```
- **Pull model:** Prometheus calls each target's `/metrics` (plain-text format) and stores samples in its time-series database.
- **Counter** only goes up (requests); **Gauge** goes up and down (tasks stored); **Histogram** counts observations in buckets (latency → percentiles via `histogram_quantile`).
- **Logs:** containers write to stdout; Docker's `json-file` driver stores them (rotated at 10 MB × 3 in `docker-compose.yml`). Every request log line includes `request_id`, `method`, `path`, `status`, `duration_ms`.

## 4. Real-world usage
On-call engineers get paged by alerts (Prometheus Alertmanager → Slack/PagerDuty), open a Grafana dashboard to see the impact, then search logs by request ID to find the root cause.

---

## 5. Hands-on

### Step 1 – Start apps and monitoring
```bash
./scripts/build.sh
./scripts/deploy.sh dev
./scripts/deploy.sh qa
cp monitoring/.env.example monitoring/.env        # set your own Grafana password
docker compose -f monitoring/docker-compose.monitoring.yml up -d
```

### Step 2 – Prometheus
Open http://localhost:9090 → **Status → Targets**: `app-dev` and `app-qa` are **UP**; `app-prod` is **DOWN** (not deployed – that's expected and demonstrates the `AppDown` alert).

Try these queries in **Graph**:
```promql
up{job="devops-poc-app"}
sum by (environment) (rate(http_requests_total[1m]))
histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket{environment="dev"}[1m])))
```

### Step 3 – Generate traffic, errors and latency
```bash
./monitoring/generate_traffic.sh http://localhost:8001 120
```

### Step 4 – Grafana
Open http://localhost:3000 → log in → **Dashboards → DevOps POC → DevOps POC - Task Tracker (RED metrics)**. Watch request rate, error rate and p95 latency change while the traffic script runs. Switch the `environment` variable at the top.

### Step 5 – Alerts
Prometheus → **Alerts**: `AppDown` (prod) fires after 30 s; `HighErrorRate` (dev) fires after ~1 min of the traffic script (≈20 % of calls hit `/api/simulate/error`). Rules are in [`monitoring/prometheus/alert-rules.yml`](../../../02-devops-poc/monitoring/prometheus/alert-rules.yml).

### Step 6 – Logs
```bash
docker compose -p devops-dev logs --tail 5 app
docker compose -p devops-dev logs app | grep '"status": 500' | head -3

# follow ONE request end-to-end with a request ID you choose
curl -H "X-Request-ID: trace-me-123" http://localhost:8001/api/simulate/error
docker compose -p devops-dev logs app | grep trace-me-123
```
**Expected:** two lines with the same `request_id`: the `unhandled error` with the full stack trace (`exception` field) and the `request completed` line with `"status": 500`.

With `jq` installed you can filter like a log platform:
```bash
docker logs devops-dev-app-1 2>&1 | jq -c 'select(.level=="ERROR") | {timestamp, request_id, message}'
```

### Step 7 – Clean up
```bash
docker compose -f monitoring/docker-compose.monitoring.yml down      # add -v to delete metrics history
```

---

## 6. Verification
- [ ] Targets page shows dev/qa UP.
- [ ] Grafana dashboard displays request rate, error rate and p95 latency.
- [ ] `AppDown` and `HighErrorRate` alerts fired.
- [ ] You traced one request through the logs by its request ID.

## 7. Common errors
| Problem | Fix |
|---|---|
| Targets `DOWN` with "no such host" | The app isn't deployed in that environment, or not on `devops-net` |
| `network devops-net ... not found` when starting monitoring | `docker network create devops-net` |
| Grafana dashboard "No data" | Wait 20 s for the first scrapes; check the time range; generate traffic |
| Grafana login fails | Password comes from `monitoring/.env` at **first** start; to reset: `docker compose -f monitoring/docker-compose.monitoring.yml down -v` |
| Metrics jump around between requests | Several gunicorn worker processes – this app deliberately uses 1 worker + threads (see `app/Dockerfile`) |

> **Extension (optional):** add Grafana **Loki** + **Promtail** to ship container logs into Grafana, and **Alertmanager** to route alerts to email/Slack.

➡️ Next: [Module 07 – Application Troubleshooting](07-application-troubleshooting.md)
