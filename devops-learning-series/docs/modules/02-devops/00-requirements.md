# Hardware, Software & Cost Requirements

Read this **before installing anything**.

## Hardware
| Resource | Minimum | Recommended | Why |
|---|---|---|---|
| CPU | 4 cores, virtualization enabled | 6+ cores | Three app environments + Prometheus + Grafana + Kubernetes |
| RAM | 8 GB | 16 GB | Docker Desktop VM ~4 GB; Kubernetes adds ~1–2 GB |
| Free disk | 20 GB | 40 GB | Images, Kubernetes system images, metrics data |

## Software
| Tool | Required for | Free? | Install |
|---|---|---|---|
| Docker Desktop / Docker Engine + Compose v2 | Modules 03–08 | ✅ (see licensing note) | https://docs.docker.com/get-docker/ |
| Git + Git Bash (Windows) | All modules, `.sh` scripts | ✅ | https://git-scm.com |
| Python 3.11+ | Running tests outside Docker | ✅ | https://www.python.org |
| GitHub account | Module 02–03 (PRs, Actions) | ✅ Free plan | https://github.com |
| kubectl | Module 08 | ✅ (bundled with Docker Desktop) | https://kubernetes.io/docs/tasks/tools/ |
| Local Kubernetes: Docker Desktop K8s **or** kind **or** minikube | Module 08 | ✅ | see Module 08, Step 0 |
| Terraform CLI | Module 05 (optional) | ✅ | `winget install Hashicorp.Terraform` |
| jq | Module 06 (optional) | ✅ | `winget install jqlang.jq` |

Verify:
```bash
docker version && docker compose version && git --version && python --version && kubectl version --client
```

## Container images pulled (approx. disk)
| Image | Size |
|---|---|
| python:3.12-slim (+ built app images) | ~250 MB |
| prom/prometheus | ~300 MB |
| grafana/grafana-oss | ~450 MB |
| Kubernetes system images (Docker Desktop) | ~1 GB |

## Cost summary
| Item | Cost | Notes |
|---|---|---|
| All tools above | Free / open source | – |
| GitHub Actions (private repo) | Free up to **2,000 min/month** | CI here uses ~2 min per push. Default spending limit is $0 → no charges, workflows just stop if exceeded |
| Branch protection for **private** repos | Paid plan only | Optional; not required for any lab |
| Docker Desktop | Free for personal/education/small business | ⚠️ Large-company laptops need a paid subscription – use Rancher Desktop, Podman Desktop or Docker Engine in WSL 2 instead |
| Cloud resources | **None** | Kubernetes runs locally |
