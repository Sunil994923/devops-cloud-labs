# Module 06 – Post-Deployment Health Checks, Failure Handling & Rollback

**Level:** Intermediate→Advanced · **Time:** ~40 min · **The most interview-relevant module of the whole series.**

## 1. Why?
Tests prove the code works **in the build environment**. Only a check **after deployment** proves the release works **where users are**: config, network, dependencies, the image itself. If it doesn't, the fastest fix is to **go back to the last known-good version** – then investigate calmly.

## 2. Layers of protection in this pipeline
| Layer | Mechanism | Where |
|---|---|---|
| Before deploy | tests, coverage, lint, security, Dockerfile & manifest validation | stages 4–5 |
| During deploy (k8s) | readiness probe + `maxUnavailable: 0` + `progressDeadlineSeconds` → bad Pods never receive traffic, old Pods keep serving | `k8s/deployment.yaml` |
| After deploy | `/health` polling, smoke tests, **version verification** | `scripts/health_check.sh` |
| On failure | automatic rollback + re-verification, artifacts with logs, clear build message | `rollback()` in Jenkinsfile |
| Human | manual rollback by tag (`ROLLBACK_TO_TAG`) | parameters |

```mermaid
stateDiagram-v2
    [*] --> Deploying
    Deploying --> Verifying: container / rollout started
    Deploying --> RollingBack: deploy step failed
    Verifying --> Healthy: health + smoke + version OK
    Verifying --> RollingBack: any check failed
    RollingBack --> RolledBack: previous version healthy
    RollingBack --> ManualAction: no previous version / rollback unhealthy
    Healthy --> [*]: build SUCCESS
    RolledBack --> [*]: build FAILURE (users unaffected)
    ManualAction --> [*]: build FAILURE (alert!)
```

---

## 3. Hands-on demos (DEPLOY_TARGET=docker)

### Demo A – Happy path
**Build with Parameters** → defaults. Then:
```bash
curl http://localhost:8000/         # e.g. "version":"1.0.0-2-3fce1da"
```

### Demo B – Bad release → automatic rollback 🎬
**Build with Parameters** → ✅ `SIMULATE_BAD_RELEASE` → Build.
The image builds and passes all tests (the code is fine – the *release* is broken: `APP_BROKEN=true` is baked into the image, like a bad config value). Console (real output from this repo):
```
==> Previous image: localhost:5000/cicd-demo-app:1.0.0-2-3fce1da
==> Health check http://host.docker.internal:8000/health (max 15 attempts)
    attempt 1: HTTP 500
    ...
    attempt 15: HTTP 500
==> FAILED: /health never returned 200
⚠️  Deployment of localhost:5000/cicd-demo-app:1.0.0-3-3fce1da failed - starting automatic rollback (docker)
==> ROLLBACK: restoring localhost:5000/cicd-demo-app:1.0.0-2-3fce1da
==> Health check http://host.docker.internal:8000/health (max 15 attempts)
    attempt 2: 200 OK
    PASS /ready -> 200
    ...
==> HEALTHY
Rollback result: true
❌ Release 1.0.0-3-3fce1da FAILED verification and was ROLLED BACK. The previous version is serving traffic.
```
```bash
curl http://localhost:8000/         # still "version":"1.0.0-2-3fce1da"
```
Open the build → **Build Artifacts** → `.deploy/failed_container.log` (logs of the broken container) – your starting point for the post-mortem. Note that `latest` and `sha-*` were **not** moved to the bad image.

### Demo C – Manual rollback by tag
Deploy a good build, then:
**Build with Parameters** → `ROLLBACK_TO_TAG = 1.0.0-2-3fce1da` (any tag from `curl localhost:5000/v2/cicd-demo-app/tags/list`).
Stages 2–8 show *"skipped due to when conditional"*; the existing image is deployed and verified:
```
==> Previous image: localhost:5000/cicd-demo-app:1.0.0-4-871bf29
==> HEALTHY
✅ Deployed localhost:5000/cicd-demo-app:1.0.0-2-3fce1da to docker and verified it.
```

### Demo D – First deployment fails (nothing to roll back to)
```bash
docker rm -f cicd-demo-app        # simulate an empty server
```
Run with ✅ `SIMULATE_BAD_RELEASE` → `No previous image recorded - first deployment` → the broken container is removed → message *"rollback status is 'nothing-to-restore' - manual action required!"*. Run a normal build to restore service.

## 4. Kubernetes variant
With `DEPLOY_TARGET=kubernetes` and ✅ `SIMULATE_BAD_RELEASE`:
```bash
kubectl get pods -n cicd-demo -w
# new pod: Running 0/1 (readiness fails)   old pods: 1/1 Running  ← users still served
```
`kubectl rollout status` fails at the progress deadline → `rollback_k8s.sh` → `kubectl rollout undo` → the new ReplicaSet scales to 0. `kubectl rollout history deployment/cicd-demo-app -n cicd-demo` shows both revisions with their Jenkins change-cause.

## 5. Rollback strategies in the real world (interview)
| Strategy | How | Trade-off |
|---|---|---|
| Redeploy previous version (**this repo**) | Same pipeline, older immutable tag | Simple; needs immutable tags |
| `kubectl rollout undo` (**this repo**) | ReplicaSet history | Instant; k8s only |
| Blue/green | Two environments, switch traffic | Instant switch back; double resources |
| Canary | Small % of traffic first, watch metrics | Limits blast radius; needs traffic splitting |
| Feature flags | Disable the feature, not the deploy | No redeploy; code complexity |
| Roll forward | Quick fix + new release | When rollback is impossible (e.g. DB migration) |

**Database migrations:** make them backward compatible (expand → migrate → contract) so the previous app version still works after a rollback.

## 6. Verification
- [ ] Demo B: build FAILURE, app still serves the previous version, `failed_container.log` archived.
- [ ] Demo C: manual rollback skipped the build stages.
- [ ] You can explain readiness probes vs post-deploy health checks.

➡️ Next: [Module 07 – Monitoring the Deployment](07-monitoring.md)
