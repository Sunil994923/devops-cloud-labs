# Start here

## What this series is

A set of Azure POCs that you **build, break and tear down yourself**. Each one runs a real, multi-container application on Azure infrastructure that you create step by step. You learn the infrastructure, not the application: the bundled sample app is deliberately small, so every problem you hit is an infrastructure problem.

## Two tracks

- **POC series** (`01-azure-vm-poc`, …): the rest of this page describes it.
- **Enablement kit** ([`enablement-kit/`](../enablement-kit/README.md)): six sections of shorter scenario labs across Azure, AWS, AKS, Docker, monitoring/storage and serverless. Each section has a PDF study guide, a runbook PDF per scenario and an interview Q&A PDF. Start with its [learning map](../enablement-kit/docs/DevOps-Learning-Map.pdf) and [setup checklist](../enablement-kit/docs/setup.md).

## How each POC is organised: four layers

POC-1 introduces a layer model that later POCs reuse. Only the top layer knows anything about the application.

| Layer | Folder (POC-1) | Knows about the app? | Examples |
|-------|----------------|----------------------|----------|
| 1. Azure infrastructure | `infra/` | No | Resource group, VNet, NSG, public IP, VM, alerts, snapshots |
| 2. VM host | `host/` + `infra/cloud-init/` | No | Docker Engine, SSH hardening, swap, OS updates |
| 3. Platform | `platform/` | Only `UPSTREAM=host:port` | Caddy reverse proxy, HTTP/HTTPS mode, timeouts, security headers |
| 4. Application | `sample-app/` | Yes, it **is** the app | web + worker + queue + database containers |

Operations scripts (`ops/`) sit across the layers: deploy, smoke test, backup/restore, status, sync from your PC.

**Why this matters:** to host a different application you replace layer 4 and change one variable (`UPSTREAM`). Layers 1–3 and the runbook stay the same. See [bring-your-own-app.md](../01-azure-vm-poc/docs/bring-your-own-app.md).

## How to study a POC

1. **Read the guide** for the concepts and a tour of every file.
2. **Prove it locally** (Docker Desktop). If it fails locally it will fail on Azure, and debugging locally is free.
3. **Follow the runbook** phase by phase. Each phase ends with a checkpoint (the expected output). Don't move on until it matches.
4. **Break it on purpose.** The topic documents include "common errors". Reproduce a few: that is how you learn to diagnose.
5. **Tear down.** Do it at the end of every session in which you won't come back within a day or two. Recreating with the scripts takes about 10 minutes.

## Where commands run

Every command block in the runbook is labelled:

| Label | Where | Shell |
|-------|-------|-------|
| **PC** | Your Windows computer | PowerShell |
| **Cloud Shell / Git Bash** | Azure Cloud Shell (browser, nothing to install) **or** Git Bash / WSL on your PC with the Azure CLI | Bash |
| **VM** | Inside the VM after `ssh` | Bash |

The `infra/azure-cli/*.sh` scripts are Bash. On Windows run them from **Git Bash** (Azure CLI installed on Windows works there) or from **Azure Cloud Shell** (`git clone` the repo there, or upload the folder).

## Prerequisites

- The [devops-learning-series](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series) Docker POC, or equivalent knowledge of images, containers, volumes, networks and Compose.
- An Azure subscription (free trial or pay-as-you-go): see [cost guardrails](conventions/cost-guardrails.md) **before** creating it.
- Full list: [POC-1 requirements](../01-azure-vm-poc/docs/00-requirements.md).
