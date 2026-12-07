# Troubleshooting

## 1. Find the failing stage first
Build page → **Pipeline Overview** (or Stage View) → first red stage → its log. Then use the table for that stage. Reproduce locally with the same command.

| Stage | Symptom | Cause | Fix |
|---|---|---|---|
| Checkout | `Authentication failed` / `Repository not found` | Token lacks access to this repo | Add the repo to the fine-grained PAT (Module 02, Step 2) |
| Install Dependencies | `Could not find a version that satisfies ...` / SSL errors | Network, proxy or SSL inspection | Retry; configure proxy (`PIP_INDEX_URL`, `HTTPS_PROXY`) |
| Unit Tests | `FAIL Required test coverage of 80% not reached` | New code without tests | Add tests (`pytest --cov --cov-report=term-missing` shows missing lines) |
| Lint | `F401 'x' imported but unused` | Code style | Fix the line shown; run `flake8` locally |
| Security | `B104`, `B105` (hard-coded password), `B602` (shell=True) … | Insecure pattern | Fix the code; `# nosec <id>` only with a written justification |
| Dockerfile | `DL3008`, `DL3006` … | Dockerfile best-practice rule | Look up the rule ID in the hadolint wiki |
| K8s manifests | `... is not expected` / `missing properties` | Typo/indentation in YAML | Fix the field; `-strict` rejects unknown fields |
| Docker Build | `permission denied ... docker.sock` | `DOCKER_GID` wrong in Repo 3 `.env` | Set it, `docker compose up -d` |
| Push Image | `connection refused localhost:5000` | Registry down | `docker compose -f infra/docker-compose.registry.yml up -d` |
| Push Image | `denied` / `unauthorized` | Docker Hub credential or username | Module 04 |
| Deploy (docker) | `Bind for 0.0.0.0:8000 failed` | Port in use | Stop the other process / change the port |
| Deploy (k8s) | `Unable to connect to the server` | kubeconfig / cluster / `extra_hosts` | Module 02, Step 6 |
| Deploy (k8s) | `exceeded its progress deadline` | New Pods not READY | `kubectl describe pod -n cicd-demo`, logs; rollback already ran |
| Health Check | `HTTP 000` on every attempt | App not reachable from Jenkins | `docker exec jenkins curl http://host.docker.internal:8000/health`; check `extra_hosts` |
| Health Check | `running version ... != expected` | Old container still running / deployment didn't replace it | `docker ps`; check deploy logs |
| Any | `No such DSL method 'recordCoverage'/'recordIssues'` | Plugin missing | Rebuild the Repo 3 Jenkins image (`plugins.txt`) |
| Any | Build waits forever | Executor busy / `disableConcurrentBuilds` | Wait or abort the older build |

## 2. Diagnostics cheat-sheet
```bash
# Docker target
docker ps -a --filter name=cicd-demo-app
docker logs --tail 50 cicd-demo-app
docker inspect cicd-demo-app --format '{{.Config.Image}} {{.State.Health.Status}}'

# Registry
curl http://localhost:5000/v2/cicd-demo-app/tags/list

# Kubernetes target
kubectl get all -n cicd-demo
kubectl describe pod -n cicd-demo -l app=cicd-demo-app
kubectl logs -n cicd-demo -l app=cicd-demo-app --tail 50 --previous
kubectl rollout history deployment/cicd-demo-app -n cicd-demo

# From inside Jenkins (what the pipeline sees)
docker exec -it jenkins sh
```
Build artifacts on failure: `.deploy/failed_container.log`, `.deploy/previous_image`, `.deploy-k8s-failure.txt`, `port-forward.log`.

## 3. Reset the lab
```bash
docker rm -f cicd-demo-app
kubectl delete namespace cicd-demo --ignore-not-found
docker compose -f infra/docker-compose.registry.yml down -v     # deletes all pushed images
docker image rm $(docker images -q 'localhost:5000/cicd-demo-app') 2>/dev/null
docker image rm $(docker images -q 'cicd-demo-app') 2>/dev/null
```
