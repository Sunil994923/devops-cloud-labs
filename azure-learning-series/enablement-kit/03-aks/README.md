# Section 3 · AKS (Azure Kubernetes Service)

[Repository home](../../README.md) › [Enablement kit](../README.md) › **AKS**

📘 **Study guide (theory + all 5 POCs):** [AKS-Fundamentals-Guide.pdf](AKS-Fundamentals-Guide.pdf)

🎯 **Interview Q&A (beginner → advanced, scenarios, troubleshooting):** [Interview-QA-AKS.pdf](Interview-QA-AKS.pdf)

🛠️ **Hands-on runbooks** (one per POC, shared lab cluster, portal + kubectl, validation, troubleshooting):
- [Runbook-AKS-POC1-Zero-Downtime-Release.pdf](01-rolling-update/Runbook-AKS-POC1-Zero-Downtime-Release.pdf)
- [Runbook-AKS-POC2-Database-Persistence.pdf](02-pvc-azure-disk/Runbook-AKS-POC2-Database-Persistence.pdf)
- [Runbook-AKS-POC3-Microservices-Routing.pdf](03-ingress-path-routing/Runbook-AKS-POC3-Microservices-Routing.pdf)
- [Runbook-AKS-POC4-Autoscaling.pdf](04-hpa-autoscaling/Runbook-AKS-POC4-Autoscaling.pdf)
- [Runbook-AKS-POC5-Developer-Isolation.pdf](05-namespaces-resource-quotas/Runbook-AKS-POC5-Developer-Isolation.pdf)

> Source: *DevOps Enablement Kit* — Session 2: AKS setup and management (recorded session)

## Scenarios

| # | Scenario | Use case | Status |
|---|---|---|---|
| 1 | [The "Blue-Green" Zero Downtime Release](01-rolling-update/README.md) | Kubernetes Rolling Updates. | ⬜ |
| 2 | [The "Customer Database" Persistence](02-pvc-azure-disk/README.md) | Persistent Volumes (PVC) & Azure Disk. | ⬜ |
| 3 | [The "Microservices" Routing](03-ingress-path-routing/README.md) | Ingress Controller. | ⬜ |
| 4 | [The "Sudden Traffic Spike" Auto-Scaling](04-hpa-autoscaling/README.md) | Horizontal Pod Autoscaler (HPA). | ⬜ |
| 5 | [The "Developer" Isolation](05-namespaces-resource-quotas/README.md) | Namespaces & Resource Quotas. | ⬜ |

## Topic notes
📝 Study notes for this topic: [notes/03-aks.md](../notes/03-aks.md). Concepts from the session recording can go there or here.
