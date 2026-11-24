# Hardware, Software & Cost Requirements

## Hardware
| Resource | Minimum | Recommended | Why |
|---|---|---|---|
| CPU | 4 cores | 6+ cores | Jenkins + builds + registry + app (+ Kubernetes) |
| RAM | 8 GB | 16 GB | Jenkins ~1 GB, Docker Desktop VM, Kubernetes ~1–2 GB |
| Free disk | 15 GB | 30 GB | Jenkins image ~1.2 GB, app images ~200 MB each build (clean up regularly), registry data |

## Software
| Tool | Needed for | Free? |
|---|---|---|
| Docker Desktop / Docker Engine + Compose v2 | Everything | ✅ (Docker Desktop: free for personal/education/small business – see Repo 1 licensing note) |
| Jenkins from **jenkins-github-integration-poc** | Runs the pipeline | ✅ |
| Git + Git Bash | Pushing code | ✅ |
| GitHub account | Private repo, webhooks | ✅ Free plan |
| Local Kubernetes (Docker Desktop Kubernetes or kind) | Only for `DEPLOY_TARGET=kubernetes` | ✅ |
| kubectl | Only for Kubernetes (already inside the Jenkins image) | ✅ |
| Python 3.11–3.13 (optional) | Running tests locally | ✅ (bandit 1.8 doesn't support Python 3.14 yet – the Jenkins image uses 3.13) |

## External services (all optional)
| Service | Used for | Cost | Default |
|---|---|---|---|
| Docker Hub | Alternative registry (`REGISTRY=docker.io/<user>`) | Free plan (pushed repos are **public** unless you make them private; the free plan has a limited number of private repos) | **Not used** – default is the local registry `localhost:5000` |
| smee.io | Webhook relay (Repo 3, Module 05) | Free, no account | Optional |
| GitHub Actions | Optional workflow `publish-dockerhub.yml` | Free plan: 2,000 min/month for private repos | Manual trigger only |
| Cloud Kubernetes / VMs | – | – | **Never used** |

## Ports
| Port | What |
|---|---|
| 8080 | Jenkins (Repo 3) |
| 5000 | Local container registry |
| 8000 | App deployed with `DEPLOY_TARGET=docker` |
| 30090 | App deployed with `DEPLOY_TARGET=kubernetes` (NodePort) |
| 9091 | Prometheus (optional monitoring step) |

## Cost summary
**$0 by default.** Every component runs locally. Nothing in this repo creates cloud resources or needs a paid subscription.
