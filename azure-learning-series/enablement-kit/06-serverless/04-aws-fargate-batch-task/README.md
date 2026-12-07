# Scenario 4: The "Scalable" Container Task (AWS)

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Serverless](../README.md) › **Scenario 4**

🛠️ **Hands-on runbook (step by step):** [Runbook-Serverless-POC4-Fargate-Batch-Task.pdf](Runbook-Serverless-POC4-Fargate-Batch-Task.pdf)

**Topic:** [Serverless](../README.md) · **Cloud:** Multi-cloud

## Real-world problem
You have a batch processing script (e.g., calculating end-of-month reports) written in a container. Running it 24/7 is a waste of money; it only needs to run for 10 minutes.

## Use case
AWS Fargate (Serverless Containers).

## Free-tier implementation (from the kit)
1. Create an ECS Cluster using "Fargate" (launch type).
2. **Task:** Define a Task Definition for your container. Run the task manually. Observe that you pay only for the seconds the task runs, without managing any EC2 instances.

## Verification checklist
- [ ] Task definition registered
- [ ] Task runs to STOPPED with exit code 0
- [ ] Logs visible in CloudWatch
- [ ] No EC2 instances exist

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
