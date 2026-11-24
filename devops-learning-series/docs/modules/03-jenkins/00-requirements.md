# Hardware, Software & Cost Requirements

## Hardware
| Resource | Minimum | Recommended | Notes |
|---|---|---|---|
| CPU | 2 cores | 4 cores | Builds run on the same machine |
| RAM | 8 GB | 16 GB | Jenkins controller ~1 GB (`-Xmx1g`), agent ~300 MB, Docker Desktop VM |
| Free disk | 10 GB | 20 GB | Jenkins image ~1 GB, `jenkins_home` grows with build history (capped by `buildDiscarder`) |

## Software
| Tool | Purpose | Free? |
|---|---|---|
| Docker Desktop / Engine + Compose v2 | Runs Jenkins, agent, built apps | ✅ (see Docker Desktop licensing note in Repo 1) |
| Git + Git Bash | Push code that triggers builds | ✅ |
| A browser | Jenkins UI at http://localhost:8080 | ✅ |
| GitHub account | Hosts this repo, sends webhooks | ✅ Free plan |
| Python 3.11+ (optional) | Run tests locally before pushing | ✅ |

Everything else (Java, Jenkins, plugins, Python for builds, Docker CLI, kubectl) is **inside the Jenkins image** built from [`jenkins/Dockerfile`](../../../03-jenkins-poc/jenkins/Dockerfile).

## External services
| Service | Required? | Cost | Why |
|---|---|---|---|
| GitHub | Yes | Free | Source repository, webhooks, PR status checks |
| **smee.io** | Optional (docs/05) | Free, no account | GitHub cannot reach `localhost`; smee relays webhooks to your local Jenkins. Alternative with no external service: SCM polling |
| ngrok / Cloudflare Tunnel | Not used | Free tiers exist | Alternatives to smee if you prefer |

## Ports used
| Port | Service |
|---|---|
| 8080 | Jenkins UI, webhooks endpoint `/github-webhook/`, WebSocket agent connections |
| 5001 | Sample app deployed by the pipeline |

## Cost summary
**€0 / $0.** Jenkins is open source and runs locally. No cloud resources, no paid plugins.
