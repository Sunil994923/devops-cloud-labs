# Section 2 · AWS Networking

[Repository home](../../README.md) › [Enablement kit](../README.md) › **AWS Networking**

📘 **Study guide (theory + all 5 POCs):** [AWS-Networking-Fundamentals-Guide.pdf](AWS-Networking-Fundamentals-Guide.pdf)

🎯 **Interview Q&A (beginner → advanced, scenarios, troubleshooting):** [Interview-QA-AWS-Networking.pdf](Interview-QA-AWS-Networking.pdf)

🛠️ **Hands-on runbooks** (one per POC, console + CLI, validation, troubleshooting):
- [Runbook-AWS-POC1-Public-Web-App.pdf](01-public-web-app-igw/Runbook-AWS-POC1-Public-Web-App.pdf)
- [Runbook-AWS-POC2-Locked-Down-Lab.pdf](02-private-subnet-isolation/Runbook-AWS-POC2-Locked-Down-Lab.pdf)
- [Runbook-AWS-POC3-Load-Balanced-HA-App.pdf](03-alb-load-balancing/Runbook-AWS-POC3-Load-Balanced-HA-App.pdf)
- [Runbook-AWS-POC4-Emergency-IP-Blocking.pdf](04-nacl-ip-blocking/Runbook-AWS-POC4-Emergency-IP-Blocking.pdf)
- [Runbook-AWS-POC5-Secure-Admin-Access.pdf](05-sg-source-restriction/Runbook-AWS-POC5-Secure-Admin-Access.pdf)

> Source: *DevOps Enablement Kit* — Session 3: AWS networking fundamentals and hands-on demo (recorded session)

## Scenarios

| # | Scenario | Use case | Status |
|---|---|---|---|
| 1 | [The "Public-Facing" Web Application](01-public-web-app-igw/README.md) | Public Subnet & Internet Gateway. | ⬜ |
| 2 | [The "Locked-Down" Data Science Lab](02-private-subnet-isolation/README.md) | Private Subnet Isolation (without NAT Gateway). | ⬜ |
| 3 | [The "Load-Balanced" High Availability App](03-alb-load-balancing/README.md) | Application Load Balancer (ALB). | ⬜ |
| 4 | [The "Emergency IP Blocking" (Incident Response)](04-nacl-ip-blocking/README.md) | Network Access Control Lists (NACLs). | ⬜ |
| 5 | [The "Secure Admin" Access](05-sg-source-restriction/README.md) | Security Groups (Source Restriction). | ⬜ |

## Topic notes
📝 Study notes for this topic: [notes/02-aws-networking.md](../notes/02-aws-networking.md). Concepts from the session recording can go there or here.
