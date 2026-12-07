# Documentation hub

Everything in this series is Markdown, readable on GitHub. Cross-POC material lives here in `docs/`. Each POC's topic documents live in that POC's own `docs/` folder, so a POC can be copied out and used on its own.

The [enablement kit](../enablement-kit/README.md) (Track 2) keeps its own material inside `enablement-kit/`: PDF guides, runbooks and interview Q&A per section ([§4](#4-enablement-kit-six-sections)). The glossary and conventions below apply to both tracks.

## 1. Start here

| Document | What it is for |
|----------|----------------|
| [00-Start-Here.md](00-Start-Here.md) | How the series is organised and how to study it |
| [00-Azure-Glossary.md](00-Azure-Glossary.md) | Azure and Docker terms in plain language |
| [conventions/naming-and-tagging.md](conventions/naming-and-tagging.md) | Resource names, tags and resource-group-per-POC |
| [conventions/cost-guardrails.md](conventions/cost-guardrails.md) | Budgets, auto-shutdown, what bills when stopped, teardown |

## 2. Guides and runbooks

| POC | Guide (understand) | Runbook (do) |
|-----|--------------------|--------------|
| 1 Azure VM end to end | [guides/POC-1-Guide-Azure-VM.md](guides/POC-1-Guide-Azure-VM.md) | [runbooks/POC-1-Runbook-Azure-VM.md](runbooks/POC-1-Runbook-Azure-VM.md) |

## 3. POC-1 topic documents

One document per lifecycle topic, in the order you meet them. Each follows the same template: **What · Why · How it works · Real world · Hands-on · Expected output · Common errors**.

| # | Topic | Document |
|---|-------|----------|
| 0 | Requirements and prerequisites | [00-requirements.md](../01-azure-vm-poc/docs/00-requirements.md) |
| 1 | Subscription and resource group | [01-subscription-and-resource-group.md](../01-azure-vm-poc/docs/01-subscription-and-resource-group.md) |
| 2 | VNet, subnets, NSG, public/private IP | [02-networking.md](../01-azure-vm-poc/docs/02-networking.md) |
| 3 | VM creation and sizing | [03-vm-provisioning-and-sizing.md](../01-azure-vm-poc/docs/03-vm-provisioning-and-sizing.md) |
| 4 | OS configuration and SSH | [04-os-and-ssh.md](../01-azure-vm-poc/docs/04-os-and-ssh.md) |
| 5 | Docker on the VM | [05-docker-on-the-vm.md](../01-azure-vm-poc/docs/05-docker-on-the-vm.md) |
| 6 | Deployment and reverse proxy | [06-deployment-and-reverse-proxy.md](../01-azure-vm-poc/docs/06-deployment-and-reverse-proxy.md) |
| 7 | Domain name and HTTPS/TLS | [07-domain-and-https.md](../01-azure-vm-poc/docs/07-domain-and-https.md) |
| 8 | Container networking | [08-container-networking.md](../01-azure-vm-poc/docs/08-container-networking.md) |
| 9 | Multi-user access and sharing | [09-multi-user-access.md](../01-azure-vm-poc/docs/09-multi-user-access.md) |
| 10 | Monitoring, logging, health checks | [10-monitoring-logging-health.md](../01-azure-vm-poc/docs/10-monitoring-logging-health.md) |
| 11 | Backup, recovery, persistent storage | [11-backup-recovery-storage.md](../01-azure-vm-poc/docs/11-backup-recovery-storage.md) |
| 12 | Security best practices | [12-security-best-practices.md](../01-azure-vm-poc/docs/12-security-best-practices.md) |
| 13 | Cost and VM lifecycle | [13-cost-and-vm-lifecycle.md](../01-azure-vm-poc/docs/13-cost-and-vm-lifecycle.md) |
| 14 | Troubleshooting and performance | [14-troubleshooting-and-performance.md](../01-azure-vm-poc/docs/14-troubleshooting-and-performance.md) |
| 15 | Cleanup and decommissioning | [15-cleanup-and-decommission.md](../01-azure-vm-poc/docs/15-cleanup-and-decommission.md) |

### POC-1 reference documents

| Document | Contents |
|----------|----------|
| [architecture.md](../01-azure-vm-poc/docs/architecture.md) | Diagrams, the four layers, traffic flow, VM-hosted vs managed-PaaS target |
| [case-study-multi-container-app.md](../01-azure-vm-poc/docs/case-study-multi-container-app.md) | Lessons from hosting a real 5-container business app this way |
| [bring-your-own-app.md](../01-azure-vm-poc/docs/bring-your-own-app.md) | What an application must provide to replace the sample app |
| [interview-questions.md](../01-azure-vm-poc/docs/interview-questions.md) | Questions and model answers on everything in POC-1 |
| [reference/azure-vm-beginner-guide.md](../01-azure-vm-poc/docs/reference/azure-vm-beginner-guide.md) | **Real-world reference:** complete beginner guide from an actual 5-container app deployment on an Azure VM (anonymised): wizard, NSG, commands, architecture mapping, cost/security tables, sync, stop/start, checklist |

## 4. Enablement kit (six sections)

| Document | What it is for |
|----------|----------------|
| [enablement-kit/README.md](../enablement-kit/README.md) | Section index and progress table (30 labs) |
| [DevOps-Learning-Map.pdf](../enablement-kit/docs/DevOps-Learning-Map.pdf) | How the six sections connect: architecture, request journey, learning path |
| [enablement-kit/docs/enablement-kit.md](../enablement-kit/docs/enablement-kit.md) | Kit summary, session list, scenario map, points to watch |
| [enablement-kit/docs/setup.md](../enablement-kit/docs/setup.md) | Tools and cloud-account checklist for all six sections |

| # | Section | Focus | Study guide | Interview Q&A |
|---|---------|-------|-------------|---------------|
| 1 | [Azure Networking](../enablement-kit/01-azure-networking/README.md) | VNets, NSGs, peering, Bastion/jump box, availability zones, private DNS | [PDF](../enablement-kit/01-azure-networking/Azure-Networking-Fundamentals-Guide.pdf) | [PDF](../enablement-kit/01-azure-networking/Interview-QA-Azure-Networking.pdf) |
| 2 | [AWS Networking](../enablement-kit/02-aws-networking/README.md) | VPC, IGW, private subnets, ALB, NACLs, security groups | [PDF](../enablement-kit/02-aws-networking/AWS-Networking-Fundamentals-Guide.pdf) | [PDF](../enablement-kit/02-aws-networking/Interview-QA-AWS-Networking.pdf) |
| 3 | [AKS](../enablement-kit/03-aks/README.md) | Rolling updates, PVCs, ingress, HPA, namespaces and quotas | [PDF](../enablement-kit/03-aks/AKS-Fundamentals-Guide.pdf) | [PDF](../enablement-kit/03-aks/Interview-QA-AKS.pdf) |
| 4 | [Docker, Compose & Swarm](../enablement-kit/04-docker/README.md) | Bridge DNS, Compose, Swarm routing mesh, ELK, encrypted overlay | [PDF](../enablement-kit/04-docker/Docker-Networking-Compose-Swarm-Guide.pdf) | [PDF](../enablement-kit/04-docker/Interview-QA-Docker-Compose-Swarm.pdf) |
| 5 | [Azure Monitoring & Storage](../enablement-kit/05-azure-monitoring-storage/README.md) | Blob lifecycle, static website, CPU alert, SAS, disk IOPS | [PDF](../enablement-kit/05-azure-monitoring-storage/Azure-Monitoring-Storage-Guide.pdf) | [PDF](../enablement-kit/05-azure-monitoring-storage/Interview-QA-Azure-Monitoring-Storage.pdf) |
| 6 | [Serverless (AWS · Azure · GCP)](../enablement-kit/06-serverless/README.md) | Lambda, Azure Functions, Logic Apps, Fargate, Cloud Run functions | [PDF](../enablement-kit/06-serverless/Serverless-Architecture-Guide.pdf) | [PDF](../enablement-kit/06-serverless/Interview-QA-Serverless.pdf) |

Every scenario folder has a README and a step-by-step runbook PDF; each section README links all five.

## 5. Where do I find...?

| Question | Go to |
|----------|-------|
| What does this Azure word mean? | [Glossary](00-Azure-Glossary.md) |
| Which command, and where do I run it? | [Runbook](runbooks/POC-1-Runbook-Azure-VM.md): every block is labelled **PC**, **Cloud Shell/Git Bash** or **VM** |
| It doesn't work | [14-troubleshooting-and-performance.md](../01-azure-vm-poc/docs/14-troubleshooting-and-performance.md) |
| How much will this cost / how do I stop paying? | [Cost guardrails](conventions/cost-guardrails.md), [13](../01-azure-vm-poc/docs/13-cost-and-vm-lifecycle.md), [15](../01-azure-vm-poc/docs/15-cleanup-and-decommission.md) |
| I changed code: how do I update the VM? | [06 §Updating a running deployment](../01-azure-vm-poc/docs/06-deployment-and-reverse-proxy.md#updating-a-running-deployment) |
| How was a real app deployed this way? | [Azure VM beginner guide](../01-azure-vm-poc/docs/reference/azure-vm-beginner-guide.md) |
| Can I host my own app instead? | [bring-your-own-app.md](../01-azure-vm-poc/docs/bring-your-own-app.md) |
| Labs on AWS, AKS, Docker, Monitoring or Serverless | [Enablement kit](../enablement-kit/README.md) |
| Interview preparation | POC-1: [interview-questions.md](../01-azure-vm-poc/docs/interview-questions.md) · Enablement kit: one Q&A PDF per section ([§4](#4-enablement-kit-six-sections)) |
| Where am I in the labs? | [Enablement kit progress table](../enablement-kit/README.md#progress) |
