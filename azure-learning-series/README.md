# Azure Learning Series

Hands-on Microsoft Azure proof-of-concepts, one folder per POC. Each POC is **application-independent**: the Azure infrastructure, VM host and platform layers are reusable, and the sample application can be swapped for any containerised app.

The repository has **two learning tracks**:

| Track | Where | What it is |
|-------|-------|------------|
| **POC series** | numbered folders at the root (`01-azure-vm-poc`, …) | Deep, end-to-end builds of one application on Azure, with runnable scripts, code and CI |
| **Enablement kit** | [`enablement-kit/`](enablement-kit/README.md) | Six sections × five scenario labs (Azure, AWS, AKS, Docker, Monitoring & Storage, Serverless), each with a PDF study guide, step-by-step runbooks and interview Q&A |

The two numberings are independent: POC `01` and enablement-kit section `01` are different things.

| Item | Details |
|------|---------|
| Remote | [github.com/Sunil994923/devops-cloud-labs/tree/main/azure-learning-series](https://github.com/Sunil994923/devops-cloud-labs/tree/main/azure-learning-series) (private) |
| Companion | [devops-learning-series](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series): Docker, DevOps, Jenkins and CI/CD fundamentals used here |
| Cost model | Azure free trial credit or pay-as-you-go. **Azure is not free**: every POC has a cost section, auto-shutdown and a one-command teardown |

> **Status:** everything that can run without Azure has been tested: the stack builds and passes its smoke test, plus the backup/restore drill, unit tests, shellcheck, and Caddy/compose validation (CI repeats these on every push). The Azure steps (`az` scripts, portal wizard, NSG, HTTPS on a real DNS name) are written against Azure CLI 2.93 but have **not yet been run against a live subscription**. The runbook has a checklist to record that first run.

## Start here

1. **Documentation hub:** [docs/README.md](docs/README.md)
2. **New to Azure?** Read [docs/00-Start-Here.md](docs/00-Start-Here.md), then the [glossary](docs/00-Azure-Glossary.md).
3. **Before you create anything:** [cost guardrails](docs/conventions/cost-guardrails.md) and [naming and tagging](docs/conventions/naming-and-tagging.md).
4. Work through POC-1: [guide](docs/guides/POC-1-Guide-Azure-VM.md) (understand) → [runbook](docs/runbooks/POC-1-Runbook-Azure-VM.md) (do).
5. **Real-world reference:** [Azure VM beginner guide](01-azure-vm-poc/docs/reference/azure-vm-beginner-guide.md), the full walkthrough from an actual 5-container app deployment (anonymised), with a comparison to POC-1.
6. **Broader, multi-cloud practice:** the [enablement kit](enablement-kit/README.md): start with its [learning map](enablement-kit/docs/DevOps-Learning-Map.pdf), then pick a section below.

## Learning path

### Track 1 · POC series

| # | POC folder | Focus | Status |
|---|------------|-------|--------|
| 1 | [01-azure-vm-poc](01-azure-vm-poc/README.md) | Azure VM end to end: resource group, VNet/NSG, VM, SSH, Docker, reverse proxy, HTTPS, monitoring, backup, security, cost, teardown | ✅ Built (local-tested) |
| 2 | `02-azure-load-balancer-appgw` | Azure Load Balancer and Application Gateway (+ WAF) in front of several VMs | Planned |
| 3 | `03-azure-storage-disks` | Managed disks, data disks, Blob Storage, snapshots | Planned |
| 4 | `04-azure-private-networking` | Private endpoints, private DNS, Bastion, NAT Gateway, managed PaaS database | Planned |
| 5 | `05-azure-monitor-alerts` | Azure Monitor Agent, Log Analytics, KQL, workbooks, alerting | Planned |
| 6 | `06-azure-backup-dr` | Azure Backup vault, restore drills, cross-region recovery | Planned |
| 7 | `07-azure-vm-scale-sets` | VM Scale Sets, autoscale, rolling upgrades | Planned |
| 8 | `08-azure-iac` | The POC-1 infrastructure as Terraform and Bicep | Planned |
| 9 | `09-azure-cicd` | GitHub Actions deploying to Azure with OIDC (no stored secrets) | Planned |

Planned POCs are created only when started. [Adding a POC](#adding-a-new-poc) explains the layout each one follows.

### Track 2 · Enablement kit (six sections)

Each section has five scenario labs, each with its own runbook PDF, and a progress table in [enablement-kit/README.md](enablement-kit/README.md#progress).

| # | Section | Focus | Study guide | Interview Q&A |
|---|---------|-------|-------------|---------------|
| 1 | [Azure Networking](enablement-kit/01-azure-networking/README.md) | VNets, NSGs, peering, Bastion/jump box, availability zones, private DNS | [PDF](enablement-kit/01-azure-networking/Azure-Networking-Fundamentals-Guide.pdf) | [PDF](enablement-kit/01-azure-networking/Interview-QA-Azure-Networking.pdf) |
| 2 | [AWS Networking](enablement-kit/02-aws-networking/README.md) | VPC, IGW, private subnets, ALB, NACLs, security groups | [PDF](enablement-kit/02-aws-networking/AWS-Networking-Fundamentals-Guide.pdf) | [PDF](enablement-kit/02-aws-networking/Interview-QA-AWS-Networking.pdf) |
| 3 | [AKS](enablement-kit/03-aks/README.md) | Rolling updates, PVCs, ingress, HPA, namespaces and quotas | [PDF](enablement-kit/03-aks/AKS-Fundamentals-Guide.pdf) | [PDF](enablement-kit/03-aks/Interview-QA-AKS.pdf) |
| 4 | [Docker, Compose & Swarm](enablement-kit/04-docker/README.md) | Bridge DNS, Compose, Swarm routing mesh, ELK, encrypted overlay | [PDF](enablement-kit/04-docker/Docker-Networking-Compose-Swarm-Guide.pdf) | [PDF](enablement-kit/04-docker/Interview-QA-Docker-Compose-Swarm.pdf) |
| 5 | [Azure Monitoring & Storage](enablement-kit/05-azure-monitoring-storage/README.md) | Blob lifecycle, static website, CPU alert, SAS, disk IOPS | [PDF](enablement-kit/05-azure-monitoring-storage/Azure-Monitoring-Storage-Guide.pdf) | [PDF](enablement-kit/05-azure-monitoring-storage/Interview-QA-Azure-Monitoring-Storage.pdf) |
| 6 | [Serverless (AWS · Azure · GCP)](enablement-kit/06-serverless/README.md) | Lambda, Azure Functions, Logic Apps, Fargate, Cloud Run functions | [PDF](enablement-kit/06-serverless/Serverless-Architecture-Guide.pdf) | [PDF](enablement-kit/06-serverless/Interview-QA-Serverless.pdf) |

## Quick start (POC-1)

```powershell
git clone https://github.com/Sunil994923/devops-cloud-labs.git
cd devops-cloud-labs\azure-learning-series\01-azure-vm-poc

# 1) Prove the stack locally first (Docker Desktop) - costs nothing
Copy-Item .env.example .env            # then set the two passwords (see the file)
.\ops\compose.ps1 up -d --build --wait
# open http://localhost:8080

# 2) Then follow the runbook to run the same stack on an Azure VM
```

## Repository layout

```text
azure-learning-series/
├── README.md                    ← you are here
├── docs/                        # cross-POC documentation
│   ├── README.md                ← documentation hub
│   ├── 00-Start-Here.md
│   ├── 00-Azure-Glossary.md
│   ├── conventions/             # naming + tagging, cost guardrails (apply to every POC)
│   ├── guides/                  # POC-N-Guide-*.md   (concepts + every file explained)
│   └── runbooks/                # POC-N-Runbook-*.md (step-by-step execution)
├── shared/scripts/              # reused by every POC: preflight, billing check, resource-group cleanup
├── 01-azure-vm-poc/             # POC-1 (self-contained: infra, host, platform, app, ops, docs)
├── enablement-kit/              # Track 2: six sections × 5 labs (guides, runbooks, interview Q&A as PDFs)
│   ├── README.md                ← section index + progress table
│   ├── docs/  notes/            # kit summary, setup checklist, learning map; study notes
│   └── 01-azure-networking/ … 06-serverless/   # README + guide + Q&A, and one folder per scenario
├── tools/                       # repo tooling (Markdown link checker)
└── .github/workflows/ci.yml     # lint, secret scan, tests, full-stack smoke test (no Azure access)
```

## Adding a new POC

1. Create `NN-short-name/` with `README.md` and a `docs/` folder using the same topic template (what / why / how it works / hands-on / expected output / common errors).
2. Reuse `shared/scripts/` and follow [naming and tagging](docs/conventions/naming-and-tagging.md): one resource group per POC, so teardown is one command.
3. Add `docs/guides/POC-N-Guide-*.md` and `docs/runbooks/POC-N-Runbook-*.md`, and link them from [docs/README.md](docs/README.md) and the table above.
4. Add a path filter and jobs for the folder in [.github/workflows/ci.yml](.github/workflows/ci.yml).

## Rules this repository follows

- **No secrets in Git.** Only `*.example` files are committed; `.env`, `vars.env`, keys and backups are git-ignored, and CI runs gitleaks on the full history.
- **No real organisation data.** Examples use the bundled sample app and placeholder values (`203.0.113.x` documentation IPs, `example.com`).
- **Cost first.** Every resource is tagged, every POC lives in its own resource group, and every runbook ends with teardown.
