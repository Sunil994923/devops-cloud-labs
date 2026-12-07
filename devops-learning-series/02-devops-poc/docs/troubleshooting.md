# Troubleshooting (tooling)

Application-level incident drills are in [Module 07](07-application-troubleshooting.md). This page covers problems with the tools themselves.

## Scripts & shell
| Problem | Fix |
|---|---|
| `Permission denied` running `./scripts/*.sh` | `chmod +x scripts/*.sh monitoring/*.sh` or run with `bash scripts/x.sh` |
| `$'\r': command not found` | CRLF line endings. `.gitattributes` forces LF – re-clone, or `git add --renormalize .` |
| `sed -i` fails on macOS | Use `sed -i '' 's/a/b/' file` |
| PowerShell: `./scripts/deploy.sh` opens an editor | Run scripts from **Git Bash** or WSL |

## Docker Compose
| Problem | Fix |
|---|---|
| `network devops-net declared as external, but could not be found` | `docker network create devops-net` |
| Two environments overwrite each other | Always pass `-p devops-<env>` (deploy.sh does) |
| `env file environments/dev.env not found` | Run `./scripts/deploy.sh dev` once (copies the example) |
| Old container still running after config change | `deploy.sh` runs `up -d`, which recreates on change; force with `docker compose -p devops-dev --env-file environments/dev.env up -d --force-recreate` |

## GitHub Actions
| Problem | Fix |
|---|---|
| Workflow doesn't start | Check the `on:` branches; Actions enabled in repo Settings → Actions |
| `smoke_test.sh: Permission denied` in CI | Script committed without exec bit: `git update-index --chmod=+x scripts/*.sh` |
| "You've used 100% of included minutes" | Wait for the monthly reset; run workflows manually only (`workflow_dispatch`) |

## Kubernetes
| Problem | Fix |
|---|---|
| `kubectl` talks to the wrong cluster | `kubectl config get-contexts`, `kubectl config use-context docker-desktop` |
| `ImagePullBackOff` on kind/minikube | `kind load docker-image devops-poc-app:1.0.0 --name devops` / `minikube image load ...` |
| Docker Desktop Kubernetes stuck "Starting" | Settings → Kubernetes → *Reset Kubernetes Cluster* |
| NodePort not reachable | kind: use `kubectl port-forward`; check `kubectl get svc -A` |

## Terraform
| Problem | Fix |
|---|---|
| `Error pinging Docker server` on Windows | `docker_host = "npipe:////./pipe/docker_engine"` in `terraform.tfvars` |
| `Provider produced inconsistent result` after manual Docker changes | `terraform apply -refresh-only`, then `terraform apply` |
| Want a clean slate | `terraform destroy`; delete `terraform.tfstate*` only if no resources remain |

## Monitoring
| Problem | Fix |
|---|---|
| Prometheus config error on start | `docker run --rm -v "$PWD/monitoring/prometheus:/etc/prometheus" --entrypoint promtool prom/prometheus:v2.55.1 check config /etc/prometheus/prometheus.yml` |
| Grafana provisioning errors | `docker compose -f monitoring/docker-compose.monitoring.yml logs grafana` |
