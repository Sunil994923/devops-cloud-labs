# Scenario 1: The "Public-Facing" Web Application

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [AWS Networking](../README.md) › **Scenario 1**

🛠️ **Hands-on runbook (console + CLI, step by step):** [Runbook-AWS-POC1-Public-Web-App.pdf](Runbook-AWS-POC1-Public-Web-App.pdf)

**Topic:** [AWS Networking](../README.md) · **Cloud:** AWS

## Real-world problem
A marketing team wants to launch a static promotional website that must be accessible to the entire world immediately.

## Use case
Public Subnet & Internet Gateway.

## Free-tier implementation (from the kit)
1. Create a VPC with one Public Subnet.
2. Launch a `t2.micro` EC2 instance (Amazon Linux 2).
3. **Task:** Install Apache Web Server. Configure the Security Group to allow HTTP (Port 80) from `0.0.0.0/0`. Access the public DNS to see the web page.

## Verification checklist
- [ ] IGW attached, route 0.0.0.0/0 → IGW
- [ ] SG allows 80 from 0.0.0.0/0
- [ ] Page loads on public DNS

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
