# Scenario 4: The "Audit" Log Centralization

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Docker, Compose & Swarm](../README.md) › **Scenario 4**

🛠️ **Hands-on runbook (step by step):** [Runbook-Docker-POC4-ELK-Log-Centralisation.pdf](Runbook-Docker-POC4-ELK-Log-Centralisation.pdf)

**Topic:** [Docker, Compose & Swarm](../README.md) · **Cloud:** Local

## Real-world problem
When a distributed app crashes, checking logs on 5 different containers is slow and painful.

## Use case
ELK Stack (Elasticsearch, Logstash, Kibana) via Docker.

## Free-tier implementation (from the kit)
1. Use Docker Compose to spin up ELK stack.
2. Spin up a dummy application that outputs logs to stdout/stderr.
3. **Task:** Configure a log driver or Filebeat to send logs to Elasticsearch. Open Kibana to search for "Error" across all containers in one dashboard.

## Verification checklist
- [ ] Elasticsearch + Kibana healthy
- [ ] Logs arriving in an index
- [ ] Kibana search for `Error` returns hits from several containers

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
