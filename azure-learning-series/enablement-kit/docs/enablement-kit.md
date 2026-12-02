# DevOps Enablement Kit — summary

[Repository home](../../README.md) › [Enablement kit](../README.md) › **docs**

Source: `DevOps Enablement Kit.pdf` (internal training material; the PDF and the recordings are not included in this repository). Real-world, scenario-based use cases for each topic, meant to give hands-on experience with enterprise-level problems (security, compliance, cost optimization, reliability) within free-tier limits.

## Recorded sessions
| # | Session | Recording |
|---|---|---|
| 1 | Azure Networking Fundamentals | Recorded (internal, not linked) |
| 2 | Azure Kubernetes Service (AKS) setup and management | Recorded (internal, not linked) |
| 3 | AWS networking fundamentals and hands-on demo | Recorded (internal, not linked) |
| 4 | Docker best practices, networking, and Docker Compose | — |
| 5 | Azure Monitoring and Azure Storage | — |
| 6 | Serverless Deployment Architecture | — |
| 7 | Serverless deployment: real-world use cases, platform comparisons, best practices, live demos | — |

> Recordings are internal and are deliberately not linked from this repository.

## Scenario map
| Topic | Folder | Scenarios |
|---|---|---|
| Azure Networking | `01-azure-networking` | PCI 3-tier isolation · Hub & spoke peering · Bastion/jump box · AZ failover · Private DNS |
| AWS Networking | `02-aws-networking` | Public web app + IGW · Isolated private subnet · ALB · NACL IP block · SG source restriction |
| AKS | `03-aks` | Rolling update · PVC + Azure Disk · Ingress path routing · HPA · Namespaces + quotas |
| Docker | `04-docker` | Bridge DNS · Compose stack · Swarm routing mesh · ELK logging · Encrypted overlay |
| Azure Monitoring & Storage | `05-azure-monitoring-storage` | Blob lifecycle · Static website · CPU alert · SAS token · Disk IOPS |
| Serverless | `06-serverless` | Lambda image resizer · Function timer cleanup · Logic App approval · Fargate task · GCP Cloud Function |

## Points to watch (not in the PDF)
- **Azure free tier**: `B1s` VMs get 750 hrs/month for 12 months, shared across all B1s VMs. Two or three running at once use it up faster.
- **AKS**: the control plane is free, but `Standard_B2s` nodes are **not** free. Stop the cluster (`az aks stop`) or delete it when you're done.
- **Azure Bastion (managed service)** is expensive. Scenario 1.3 uses a plain VM as the jump box on purpose.
- **AWS NAT Gateway** is not free tier. Scenario 2.2 deliberately avoids it.
- **AWS ALB**: 750 hrs/month is only for free-tier-eligible accounts (first 12 months).
- **Azure Functions timer**: uses 6-field NCRONTAB (`0 0 0 * * *` for midnight), not the 5-field `0 0 * * *` shown in the kit.
- **Archive tier** blobs have early-deletion and rehydration costs; keep test files tiny.
