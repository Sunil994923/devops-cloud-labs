# Module 07 – Monitoring: The Last Step of the Journey

**Level:** Intermediate · **Time:** ~15 min

Deployment isn't the finish line – you need to see how the release behaves over time.

## 1. What's already in place
| Signal | Source |
|---|---|
| Is it up? | `/health`, Docker `HEALTHCHECK` (`docker ps` shows `healthy`), Kubernetes liveness probe |
| Can it take traffic? | `/ready`, Kubernetes readiness probe |
| Requests by endpoint & status | `/metrics` → `inventory_requests_total{endpoint,status}` |
| Which version is running? | `GET /` → `version`, `git_commit`, `build` |
| Deployment history | Jenkins build history (description = tag → target), `kubectl rollout history` |

## 2. Hands-on – scrape the deployed app with Prometheus
```bash
docker compose -f monitoring/docker-compose.monitoring.yml up -d
```
Open http://localhost:9091 → **Status → Targets**: `host.docker.internal:8000` is **UP** after a docker deployment (the Kubernetes target is UP when you deployed to k8s).

Query in **Graph**:
```promql
sum by (endpoint, status) (rate(inventory_requests_total[1m]))
up{job="cicd-demo-app"}
```
Generate traffic: `for i in $(seq 50); do curl -s localhost:8000/api/items >/dev/null; done`

Run Demo B from Module 06 and watch `up` and the `/health` 500s appear, then recover after the rollback.

## 3. Going further
Use the full stack from **devops-hands-on-poc** (Prometheus + Grafana dashboard + alert rules): add `host.docker.internal:8000` as a target in its `monitoring/prometheus/prometheus.yml`. In production, a pipeline can also *query* metrics after deployment (automated canary analysis) and roll back if error rates rise.

```bash
docker compose -f monitoring/docker-compose.monitoring.yml down
```
