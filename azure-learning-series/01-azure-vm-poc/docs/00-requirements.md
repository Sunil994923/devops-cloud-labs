# 00 · Requirements and prerequisites

## Accounts

| Need | Why | Cost |
|------|-----|------|
| Azure subscription (free trial or pay-as-you-go) | Create the VM and network | Free trial credit; read [cost guardrails](../../docs/conventions/cost-guardrails.md) first |
| Credit/debit card | Azure identity check at sign-up | A small temporary hold on a free trial |
| GitHub account (optional) | Clone this repo on the VM instead of uploading | Free |

## Tools on your PC (Windows)

| Tool | Check | Install |
|------|-------|---------|
| PowerShell 5.1+ | `$PSVersionTable.PSVersion` | Built in |
| OpenSSH client (`ssh`, `scp`, `ssh-keygen`) | `ssh -V` | Settings → Apps → Optional features → OpenSSH Client |
| Docker Desktop | `docker version`, `docker compose version` | docker.com (prove the stack locally first) |
| Git for Windows (Git Bash) | `git --version` | git-scm.com (gives you Bash for the `infra/` scripts) |
| Azure CLI 2.60+ | `az version` | `winget install Microsoft.AzureCLI`, **or** skip it and use Azure Cloud Shell |
| `tar` | `tar --version` | Built into Windows 10/11 |

## Knowledge

- Docker basics: images, containers, volumes, networks, Compose ([devops-learning-series POC-1](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series)).
- Basic Linux shell: `cd`, `ls`, `cat`, `nano`, `sudo`, `systemctl`.
- Basic networking: IP address, port, CIDR (`10.10.1.0/24` = 256 addresses), DNS.

## VM requirements (what the sample stack needs)

| Resource | Minimum | Recommended | Notes |
|----------|---------|-------------|-------|
| vCPU | 1 | 2 | Builds are faster with 2 |
| RAM | 1 GiB + 2 GiB swap | 4 GiB | Stack uses ~400–600 MiB at idle; the build needs more |
| OS disk | 30 GiB | 64 GiB | Images + build cache + volumes + logs |
| OS | Ubuntu Server 22.04 or 24.04 LTS, x64 | 24.04 LTS | ARM64 sizes also work: every image used is multi-arch |
| Ports | 22, 8080 | + 80/443 for HTTPS | Inbound from your IP only (80 open for certificate issuance) |

## Prove it locally first (Path A)

Before spending any credit, run the exact stack on Docker Desktop (POC [README quick start](../README.md#quick-start-local-free)) and pass the smoke test:

```bash
# Git Bash, in 01-azure-vm-poc
./ops/smoke-test.sh http://localhost:8080
```

```text
Smoke test against http://localhost:8080
  PASS GET /health
  PASS GET /ready (database + queue)
  PASS POST /api/jobs -> 202, job 3f9c...
  PASS worker processed job (status=done)
All checks passed.
```

Everything that fails locally will also fail on Azure, and local debugging costs nothing.
