# Module 07 – Application Troubleshooting (incident drills)

**Level:** Intermediate · **Time:** ~45 min · **Prerequisite:** dev environment running (`./scripts/deploy.sh dev`)

## Learning objectives
- Follow a structured troubleshooting method instead of guessing.
- Diagnose five realistic failures using logs, metrics, health checks and container tools.
- Write a short blameless post-mortem.

---

## 1. What is it / why?
Troubleshooting is the "Operate" phase in practice: restoring service fast (DORA *time to restore*) and finding the root cause so it doesn't happen again. Interviewers love scenario questions like "the app is slow – what do you do?".

## 2. The method
```mermaid
flowchart LR
    A["1. Detect<br/>alert / user report"] --> B["2. Assess impact<br/>which env? how many users?"]
    B --> C["3. Gather data<br/>health · metrics · logs · recent changes"]
    C --> D["4. Hypothesis<br/>most likely cause"]
    D --> E["5. Test / mitigate<br/>rollback · restart · scale"]
    E --> F["6. Fix root cause"]
    F --> G["7. Post-mortem"]
```
**Golden rule:** *What changed?* Most incidents follow a deployment or config change → rollback is often the fastest mitigation.

### Toolbox
| Question | Command |
|---|---|
| Is it running? | `docker ps -a`, `./scripts/status.sh` |
| Is it healthy? | `curl localhost:8001/health` / `/ready`, `docker inspect --format '{{.State.Health.Status}}' devops-dev-app-1` |
| What does it say? | `docker logs --tail 50 devops-dev-app-1` |
| What changed? | `git log --oneline -5`, `docker inspect --format '{{.Config.Image}}'`, `diff` of env files |
| Resources? | `docker stats --no-stream` |
| From inside | `docker exec -it devops-dev-app-1 sh` |
| Metrics | Prometheus/Grafana (Module 06) |

---

## 3. Drills
Each drill: **break it → observe symptoms → diagnose → fix → verify.** Try to diagnose before reading the answer.

### Drill 1 – HTTP 500 errors
```bash
curl -i http://localhost:8001/api/simulate/error
```
**Symptom:** `HTTP/1.1 500`, body contains a `request_id`.
<details><summary>Diagnosis</summary>

```bash
docker logs devops-dev-app-1 2>&1 | grep <request_id>
```
The log line `"message": "unhandled error"` has an `exception` field with the stack trace → `ValueError: Simulated failure` in `simulate_error()`. In a real incident this points to the code line to fix; the request ID links the user's report to the exact log entry.
</details>

### Drill 2 – Slow responses
```bash
time curl -s "http://localhost:8001/api/simulate/slow?seconds=3"
```
<details><summary>Diagnosis</summary>

- Logs: `duration_ms` ≈ 3000 for `/api/simulate/slow`.
- Grafana p95 panel rises; Prometheus `SlowResponses` alert fires if sustained.
- Ask: is it one endpoint (code/query) or all endpoints (CPU/memory/downstream)? Check `docker stats`. Here only one endpoint → code path.
</details>

### Drill 3 – Container won't start (bad configuration)
```bash
sed -i 's/^LOG_LEVEL=.*/LOG_LEVEL=VERBOSE/' environments/dev.env
./scripts/deploy.sh dev
```
**Symptom:** smoke test fails, `docker ps` shows `Restarting`.
<details><summary>Diagnosis & fix</summary>

```bash
docker logs --tail 5 devops-dev-app-1
# config.ConfigError: Invalid configuration: LOG_LEVEL must be one of ('DEBUG', 'INFO', 'WARNING', 'ERROR'), got 'VERBOSE'
sed -i 's/^LOG_LEVEL=.*/LOG_LEVEL=DEBUG/' environments/dev.env
./scripts/deploy.sh dev
```
Fail-fast validation turned a vague future bug into a clear startup error.
</details>

### Drill 4 – Healthy but not ready (traffic stops)
```bash
curl -X POST http://localhost:8001/api/simulate/not-ready
curl -i http://localhost:8001/ready
```
<details><summary>Diagnosis</summary>

`/health` = 200 (process alive) but `/ready` = 503. In Kubernetes (Module 08) the Pod is **removed from the Service** but **not restarted** – exactly the difference between readiness and liveness probes. Toggle back with the same POST.
</details>

### Drill 5 – Port conflict / wrong port
```bash
docker run -d --name squatter -p 8002:80 nginx:alpine
./scripts/deploy.sh qa
```
<details><summary>Diagnosis & fix</summary>

`Bind for 0.0.0.0:8002 failed: port is already allocated`. Find the owner: `docker ps --filter publish=8002` (or `netstat -ano | findstr :8002` on Windows for non-Docker processes). Fix: `docker rm -f squatter`, redeploy.
</details>

### Drill 6 (bonus) – Out of memory
```bash
docker run -d --name oom --memory 20m python:3.12-slim python -c "x = bytearray(100_000_000)"
docker inspect oom --format 'exit={{.State.ExitCode}} oom={{.State.OOMKilled}}'
docker rm -f oom
```
Exit code **137** + `OOMKilled=true` → raise the memory limit or fix the memory usage.

---

## 4. Post-mortem template (blameless)
```markdown
## Incident: <title>            Date: <yyyy-mm-dd>     Severity: <1-4>
**Impact:** who/what was affected, for how long
**Timeline:** detection → mitigation → resolution (with times)
**Root cause:** the technical cause (not a person)
**What went well / what didn't**
**Action items:** owner + due date (e.g. "add config validation for X")
```

## 5. Verification
- [ ] You diagnosed every drill from logs/health/metrics before opening the answer.
- [ ] You can explain liveness vs readiness.
- [ ] You wrote a post-mortem for Drill 3.

➡️ Next: [Module 08 – Kubernetes Fundamentals](08-kubernetes-fundamentals.md)
