# Enablement kit: six-section DevOps labs

[Repository home](../README.md) › **Enablement kit**

Hands-on labs built from the **DevOps Enablement Kit** (an internal DevOps knowledge-sharing series; the kit itself is not in this repository).
Each topic has 5 real-world scenarios covering security, compliance, cost and reliability, all meant to run within free-tier limits.

> **How this fits the repository.** This folder is one of the repository's two learning tracks. The other is the numbered **POC series** at the repository root (`01-azure-vm-poc`, …), which goes deep on one application end to end. The two numberings are independent: section `01-azure-networking` here is not POC `01`. Shared material (glossary, naming and tagging, cost guardrails) lives in the root [docs/](../docs/README.md) hub.

## Layout
```
enablement-kit/
├── README.md                     ← you are here (progress tracker)
├── docs/                         ← kit summary, session list, cloud setup
├── notes/                        ← free-form study notes per session
├── 01-azure-networking/          ← VNets, NSGs, peering, bastion, AZs, private DNS
├── 02-aws-networking/            ← VPC, IGW, private subnets, ALB, NACLs, SGs
├── 03-aks/                       ← rolling updates, PVCs, ingress, HPA, quotas
├── 04-docker/                    ← bridge DNS, compose, swarm, ELK, encrypted overlay
├── 05-azure-monitoring-storage/  ← lifecycle, static site, alerts, SAS, disk IOPS
└── 06-serverless/                ← Lambda, Functions, Logic Apps, Fargate, Cloud Functions
```
Each scenario folder holds a `README.md` (problem → steps → checklist → my implementation → cleanup → learnings), plus a `screenshots/` folder. Put code (CLI scripts, Bicep/Terraform, YAML) next to its README.

## Study guides (theory + hands-on POCs)
🗺️ **Start here:** [DevOps-Learning-Map.pdf](docs/DevOps-Learning-Map.pdf): how the 6 topics connect (architecture, request journey, learning path, capstone).

| Topic | Guide | Interview Q&A |
|---|---|---|
| 1 · Azure Networking | [Azure-Networking-Fundamentals-Guide.pdf](01-azure-networking/Azure-Networking-Fundamentals-Guide.pdf) | [🎯 Q&A](01-azure-networking/Interview-QA-Azure-Networking.pdf) |
| 2 · AWS Networking | [AWS-Networking-Fundamentals-Guide.pdf](02-aws-networking/AWS-Networking-Fundamentals-Guide.pdf) | [🎯 Q&A](02-aws-networking/Interview-QA-AWS-Networking.pdf) |
| 3 · AKS | [AKS-Fundamentals-Guide.pdf](03-aks/AKS-Fundamentals-Guide.pdf) | [🎯 Q&A](03-aks/Interview-QA-AKS.pdf) |
| 4 · Docker, Compose & Swarm | [Docker-Networking-Compose-Swarm-Guide.pdf](04-docker/Docker-Networking-Compose-Swarm-Guide.pdf) | [🎯 Q&A](04-docker/Interview-QA-Docker-Compose-Swarm.pdf) |
| 5 · Azure Monitoring & Storage | [Azure-Monitoring-Storage-Guide.pdf](05-azure-monitoring-storage/Azure-Monitoring-Storage-Guide.pdf) | [🎯 Q&A](05-azure-monitoring-storage/Interview-QA-Azure-Monitoring-Storage.pdf) |
| 6 · Serverless (AWS · Azure · GCP) | [Serverless-Architecture-Guide.pdf](06-serverless/Serverless-Architecture-Guide.pdf) | [🎯 Q&A](06-serverless/Interview-QA-Serverless.pdf) |

## Progress
Legend: ⬜ not started · 🟨 in progress · ✅ done (update **Status** as you complete each lab).
Every scenario has a study guide (topic level) and a step-by-step 🛠️ runbook (portal/console + CLI tracks, validation, troubleshooting, clean-up).

| Topic | Scenario | Runbook | Status |
|---|---|---|---|
| [Azure Networking](01-azure-networking/README.md) | [The "Financial Data" Isolation (PCI Compliance)](01-azure-networking/01-pci-3tier-isolation/README.md) | [🛠️ PDF](01-azure-networking/01-pci-3tier-isolation/Runbook-POC1-Financial-Data-Isolation.pdf) | ⬜ |
| [Azure Networking](01-azure-networking/README.md) | [The "Departmental Collaboration" Hub & Spoke](01-azure-networking/02-hub-spoke-vnet-peering/README.md) | [🛠️ PDF](01-azure-networking/02-hub-spoke-vnet-peering/Runbook-POC2-Hub-Spoke-Peering.pdf) | ⬜ |
| [Azure Networking](01-azure-networking/README.md) | [The "Secure Remote Access" Bastion Host](01-azure-networking/03-bastion-jump-box/README.md) | [🛠️ PDF](01-azure-networking/03-bastion-jump-box/Runbook-POC3-Secure-Remote-Access-Bastion.pdf) | ⬜ |
| [Azure Networking](01-azure-networking/README.md) | [The "Zero-Downtime" Failover Testing](01-azure-networking/04-availability-zones-failover/README.md) | [🛠️ PDF](01-azure-networking/04-availability-zones-failover/Runbook-POC4-Zero-Downtime-Failover.pdf) | ⬜ |
| [Azure Networking](01-azure-networking/README.md) | [The "Custom Domain" Resolution](01-azure-networking/05-private-dns-zone/README.md) | [🛠️ PDF](01-azure-networking/05-private-dns-zone/Runbook-POC5-Private-DNS-Resolution.pdf) | ⬜ |
| [AWS Networking](02-aws-networking/README.md) | [The "Public-Facing" Web Application](02-aws-networking/01-public-web-app-igw/README.md) | [🛠️ PDF](02-aws-networking/01-public-web-app-igw/Runbook-AWS-POC1-Public-Web-App.pdf) | ⬜ |
| [AWS Networking](02-aws-networking/README.md) | [The "Locked-Down" Data Science Lab](02-aws-networking/02-private-subnet-isolation/README.md) | [🛠️ PDF](02-aws-networking/02-private-subnet-isolation/Runbook-AWS-POC2-Locked-Down-Lab.pdf) | ⬜ |
| [AWS Networking](02-aws-networking/README.md) | [The "Load-Balanced" High Availability App](02-aws-networking/03-alb-load-balancing/README.md) | [🛠️ PDF](02-aws-networking/03-alb-load-balancing/Runbook-AWS-POC3-Load-Balanced-HA-App.pdf) | ⬜ |
| [AWS Networking](02-aws-networking/README.md) | [The "Emergency IP Blocking" (Incident Response)](02-aws-networking/04-nacl-ip-blocking/README.md) | [🛠️ PDF](02-aws-networking/04-nacl-ip-blocking/Runbook-AWS-POC4-Emergency-IP-Blocking.pdf) | ⬜ |
| [AWS Networking](02-aws-networking/README.md) | [The "Secure Admin" Access](02-aws-networking/05-sg-source-restriction/README.md) | [🛠️ PDF](02-aws-networking/05-sg-source-restriction/Runbook-AWS-POC5-Secure-Admin-Access.pdf) | ⬜ |
| [AKS](03-aks/README.md) | [The "Blue-Green" Zero Downtime Release](03-aks/01-rolling-update/README.md) | [🛠️ PDF](03-aks/01-rolling-update/Runbook-AKS-POC1-Zero-Downtime-Release.pdf) | ⬜ |
| [AKS](03-aks/README.md) | [The "Customer Database" Persistence](03-aks/02-pvc-azure-disk/README.md) | [🛠️ PDF](03-aks/02-pvc-azure-disk/Runbook-AKS-POC2-Database-Persistence.pdf) | ⬜ |
| [AKS](03-aks/README.md) | [The "Microservices" Routing](03-aks/03-ingress-path-routing/README.md) | [🛠️ PDF](03-aks/03-ingress-path-routing/Runbook-AKS-POC3-Microservices-Routing.pdf) | ⬜ |
| [AKS](03-aks/README.md) | [The "Sudden Traffic Spike" Auto-Scaling](03-aks/04-hpa-autoscaling/README.md) | [🛠️ PDF](03-aks/04-hpa-autoscaling/Runbook-AKS-POC4-Autoscaling.pdf) | ⬜ |
| [AKS](03-aks/README.md) | [The "Developer" Isolation](03-aks/05-namespaces-resource-quotas/README.md) | [🛠️ PDF](03-aks/05-namespaces-resource-quotas/Runbook-AKS-POC5-Developer-Isolation.pdf) | ⬜ |
| [Docker, Compose & Swarm](04-docker/README.md) | [The "Microservices" Communication](04-docker/01-bridge-network-dns/README.md) | [🛠️ PDF](04-docker/01-bridge-network-dns/Runbook-Docker-POC1-Microservices-Communication.pdf) | ⬜ |
| [Docker, Compose & Swarm](04-docker/README.md) | [The "Local Staging" Environment](04-docker/02-compose-local-staging/README.md) | [🛠️ PDF](04-docker/02-compose-local-staging/Runbook-Docker-POC2-Local-Staging-Compose.pdf) | ⬜ |
| [Docker, Compose & Swarm](04-docker/README.md) | [The "Internal" Load Balancing](04-docker/03-swarm-routing-mesh/README.md) | [🛠️ PDF](04-docker/03-swarm-routing-mesh/Runbook-Docker-POC3-Swarm-Load-Balancing.pdf) | ⬜ |
| [Docker, Compose & Swarm](04-docker/README.md) | [The "Audit" Log Centralization](04-docker/04-elk-log-centralization/README.md) | [🛠️ PDF](04-docker/04-elk-log-centralization/Runbook-Docker-POC4-ELK-Log-Centralisation.pdf) | ⬜ |
| [Docker, Compose & Swarm](04-docker/README.md) | [The "Secure" Overlay Network](04-docker/05-encrypted-overlay-network/README.md) | [🛠️ PDF](04-docker/05-encrypted-overlay-network/Runbook-Docker-POC5-Encrypted-Overlay.pdf) | ⬜ |
| [Azure Monitoring & Storage](05-azure-monitoring-storage/README.md) | [The "Cold Storage" Archival (Cost Saving)](05-azure-monitoring-storage/01-blob-lifecycle-archival/README.md) | [🛠️ PDF](05-azure-monitoring-storage/01-blob-lifecycle-archival/Runbook-Monitoring-Storage-POC1-Cold-Storage-Archival.pdf) | ⬜ |
| [Azure Monitoring & Storage](05-azure-monitoring-storage/README.md) | [The "Serverless" Web Hosting](05-azure-monitoring-storage/02-static-website-hosting/README.md) | [🛠️ PDF](05-azure-monitoring-storage/02-static-website-hosting/Runbook-Monitoring-Storage-POC2-Static-Website.pdf) | ⬜ |
| [Azure Monitoring & Storage](05-azure-monitoring-storage/README.md) | [The "Broken Server" Alert](05-azure-monitoring-storage/03-monitor-cpu-alert/README.md) | [🛠️ PDF](05-azure-monitoring-storage/03-monitor-cpu-alert/Runbook-Monitoring-Storage-POC3-Broken-Server-Alert.pdf) | ⬜ |
| [Azure Monitoring & Storage](05-azure-monitoring-storage/README.md) | [The "Secure Customer File" Drop](05-azure-monitoring-storage/04-sas-token-file-share/README.md) | [🛠️ PDF](05-azure-monitoring-storage/04-sas-token-file-share/Runbook-Monitoring-Storage-POC4-Secure-File-Drop-SAS.pdf) | ⬜ |
| [Azure Monitoring & Storage](05-azure-monitoring-storage/README.md) | [The "Slow Disk" Troubleshooting](05-azure-monitoring-storage/05-disk-iops-troubleshooting/README.md) | [🛠️ PDF](05-azure-monitoring-storage/05-disk-iops-troubleshooting/Runbook-Monitoring-Storage-POC5-Slow-Disk-IOPS.pdf) | ⬜ |
| [Serverless](06-serverless/README.md) | [The "Instant" Image Resizer (AWS)](06-serverless/01-aws-lambda-image-resizer/README.md) | [🛠️ PDF](06-serverless/01-aws-lambda-image-resizer/Runbook-Serverless-POC1-Lambda-Image-Resizer.pdf) | ⬜ |
| [Serverless](06-serverless/README.md) | [The "Automated Cleanup" Job (Azure)](06-serverless/02-azure-function-timer-cleanup/README.md) | [🛠️ PDF](06-serverless/02-azure-function-timer-cleanup/Runbook-Serverless-POC2-Function-Timer-Cleanup.pdf) | ⬜ |
| [Serverless](06-serverless/README.md) | [The "No-Code" Approval Workflow (Azure)](06-serverless/03-logic-app-approval-workflow/README.md) | [🛠️ PDF](06-serverless/03-logic-app-approval-workflow/Runbook-Serverless-POC3-Logic-App-Approval.pdf) | ⬜ |
| [Serverless](06-serverless/README.md) | [The "Scalable" Container Task (AWS)](06-serverless/04-aws-fargate-batch-task/README.md) | [🛠️ PDF](06-serverless/04-aws-fargate-batch-task/Runbook-Serverless-POC4-Fargate-Batch-Task.pdf) | ⬜ |
| [Serverless](06-serverless/README.md) | [The "Serverless API" Backend (GCP)](06-serverless/05-gcp-cloud-function-api/README.md) | [🛠️ PDF](06-serverless/05-gcp-cloud-function-api/Runbook-Serverless-POC5-GCP-Serverless-API.pdf) | ⬜ |

## Golden rules
1. **Tag everything** (`project=learning`, `scenario=<folder>`) and use one resource group per scenario, e.g. `rg-learn-01-01`. Why these names differ from the POC series: [naming and tagging](../docs/conventions/naming-and-tagging.md#enablement-kit-labs).
2. **Clean up after every scenario.** Deleting the resource group is the quickest way.
3. Set a **budget alert** in Azure and AWS before you start (see [docs/setup.md](docs/setup.md)).
4. Never commit secrets, keys, `.tfstate` or kubeconfigs (the repository's root [`.gitignore`](../.gitignore) covers the common ones).
