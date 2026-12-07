# Hardware, Software & Cost Requirements

Read this **before installing anything**.

## Hardware
| Resource | Minimum | Recommended | Notes |
|---|---|---|---|
| CPU | 2 cores, 64-bit, virtualization enabled in BIOS | 4 cores | Check: Task Manager → Performance → CPU → "Virtualization: Enabled" |
| RAM | 8 GB | 16 GB | Docker Desktop's VM uses ~2–4 GB |
| Free disk | 15 GB | 30 GB | Images used in this repo: ~2.5 GB total (the Lab 02 "basic" image alone is ~1.6 GB) |

## Software (all free)
| Tool | Version | Purpose | Install |
|---|---|---|---|
| Docker Desktop **or** Docker Engine | 24+ (Compose v2 included) | Runs containers | Windows/macOS: https://docs.docker.com/desktop/ · Linux: https://docs.docker.com/engine/install/ |
| WSL 2 (Windows only) | latest | Linux kernel for Docker Desktop | `wsl --install` (admin PowerShell) |
| Git (+ Git Bash on Windows) | 2.40+ | Clone repo, run `.sh` scripts | https://git-scm.com |
| Python | 3.11+ | Optional – run unit tests outside Docker | https://www.python.org |
| curl | any | Call the app's endpoints | Built into Windows 10+ as `curl.exe` |
| VS Code + Docker extension | optional | Editor | https://code.visualstudio.com |

Verify:
```bash
docker version && docker compose version && git --version
```

## Cost & licensing
| Item | Cost | Notes |
|---|---|---|
| Docker Engine (Linux), Docker CLI, Compose | Free, open source | – |
| **Docker Desktop** | Free for personal use, education, non-commercial open source and small businesses (<250 employees **and** <$10M revenue) | ⚠️ On a **company-owned laptop** of a larger organization, Docker Desktop requires a paid subscription. Free alternatives: **Rancher Desktop**, **Podman Desktop**, or Docker Engine installed inside WSL 2 Ubuntu. All commands in this repo work the same. |
| Docker Hub account (Lab 07, optional) | Free plan | Pull-rate limits apply; no payment details needed |
| Cloud resources | **None used** | Everything runs on your machine |

## Storage used by this repo (approximate)
| Item | Size |
|---|---|
| `python:3.12` (Lab 02 basic) | ~1.6 GB |
| `python:3.12-slim` + built images | ~300 MB |
| redis, nginx, alpine, registry, curl images | ~150 MB |

Reclaim everything afterwards: `docker system prune -a --volumes` (⚠️ deletes **all** unused images, containers and volumes on your machine).
