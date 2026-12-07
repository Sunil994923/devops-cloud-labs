# POC-1 interview questions

Short model answers. Practise explaining each with an example from your own deployment.

## Azure fundamentals

1. **Subscription vs resource group?** A subscription is the billing and access boundary; a resource group is a lifecycle container inside it. I put one POC per resource group so it can be costed and deleted as a unit.
2. **Does the resource group's region matter?** It stores the group's metadata. Resources inside can be in other regions, but keeping them together is simpler.
3. **How do you control who can do what?** Azure RBAC role assignments at a scope (management group / subscription / RG / resource), inherited downwards. Least privilege: Contributor on one RG rather than Owner on the subscription.
4. **What is a resource provider and why might creation fail?** The service behind a resource type (`Microsoft.Compute`). It must be registered on the subscription; unregistered → `MissingSubscriptionRegistration`.
5. **What are quotas?** Per-region limits, e.g. vCPUs per VM family. Free trials have low ones; `az vm list-usage` shows usage.

## Networking

6. **Explain NSG rule evaluation.** Rules are processed by priority (lowest number first); the first match wins. Default rules at 65000+ allow VNet and load-balancer traffic and deny other inbound. NSGs are stateful, so replies are allowed automatically.
7. **Subnet NSG vs NIC NSG?** Both can apply; inbound traffic must pass the subnet NSG and then the NIC NSG. I use only a subnet NSG so there is one place to look.
8. **Source port vs destination port?** The source port is the client's ephemeral port (almost always `*`); the destination port is the service (22, 443). Putting the service port in the source field is a classic mistake.
9. **Why doesn't `ip addr` on the VM show the public IP?** Azure NATs the public IP to the NIC's private IP at the edge; the OS sees only the private address.
10. **Static vs dynamic public IP?** Standard SKU IPs are always static and survive deallocation. Dynamic (Basic, now retired) could change on stop/start and break URLs.
11. **Timeout vs connection refused when diagnosing?** A timeout means the packet was dropped (NSG, VM off, wrong IP); refused means the host was reached but nothing listens on that port.
12. **Why reserve a second subnet that is empty?** Address planning: private databases, endpoints or Bastion can be added later without renumbering.

## Compute and OS

13. **How did you choose the VM size?** By the build's memory need (the build is heavier than the runtime), with burstable B-series for an idle-most-of-the-time lab. I watch CPU Credits Remaining.
14. **Stopped vs deallocated?** Stopped from inside the OS keeps the hardware reserved and compute keeps billing; deallocated releases it, and only disk and IP bill.
15. **What does cloud-init do here?** First-boot configuration: install Docker from its apt repo, log rotation, add the admin user to the docker group. The VM is usable without manual steps.
16. **How do you recover a VM you can't SSH into?** Boot diagnostics / serial console, Run Command, Reset SSH key in the portal.
17. **Why is SSH hardening written to `10-*.conf`?** sshd uses the first value read for each option, in file-name order; `10-` beats Azure's `50-cloud-init.conf`.

## Containers and deployment

18. **Why a reverse proxy in front of the app?** A single entry point: TLS, timeouts, body limits and headers in one place. Only it publishes ports.
19. **`expose` vs `ports`?** `expose` documents a port for other containers; `ports` publishes it on the host. Only the proxy uses `ports`.
20. **Why two Docker networks?** Least privilege between tiers: `backend` is `internal` (no internet); the proxy can't reach the database at all.
21. **How do containers find each other?** Docker's embedded DNS resolves service names on shared networks.
22. **Liveness vs readiness?** Liveness asks whether the process is alive (`/health`); readiness asks whether it can serve, with dependencies OK (`/ready`). On a database blip you stop traffic without killing the process.
23. **How does a deploy know it succeeded?** `compose up --wait` waits for healthchecks, then a smoke test exercises health → readiness → write → background processing through the proxy.
24. **Why return 202 for job submission?** It decouples request time from processing time; the client polls. Long synchronous requests force ever-longer proxy timeouts.
25. **What happens if Redis loses the queue?** The database is the source of truth; the worker re-queues jobs stuck in queued/processing on start and periodically. Processing is idempotent.
26. **Why did an oversized upload hang instead of returning 413?** The app answered without reading the body, so the proxy stalled while still streaming it. Fix: drain the body (bounded) before responding, and keep the proxy limit ≥ the app limit.
27. **What does gunicorn's `timeout` mean with gthread workers?** It's a worker-liveness timeout, not a per-request limit. In this stack, the proxy's read timeout is the effective request limit.
28. **Code change not visible after copying a file to the VM: why?** The code is baked into the image at build time; rebuild and recreate the containers.

## Operations

29. **Your backup strategy?** `pg_dump` (transactionally consistent) + uploads tarball, copied off the VM; incremental disk snapshots for whole-machine recovery; restore drills. 3-2-1 rule; RPO/RTO.
30. **Why test restores?** An untested backup is a hope. My restore script even checks the archive before deleting current data.
31. **How do you keep costs down?** Smallest workable size, auto-shutdown, deallocate after sessions, Standard SSD and no data disks, host metrics only, tags + one RG per POC, teardown.
32. **What still bills when the VM is deallocated?** Managed disks, snapshots, the static public IP, alert rules.
33. **How would you make this production-grade?** App Gateway + WAF, TLS certs in Key Vault, Bastion, managed PostgreSQL + Blob via private endpoints with managed identity, Azure Monitor/Log Analytics, Azure Backup, scale sets across zones, Terraform/Bicep, CI/CD with OIDC.
34. **Why HTTPS even for a demo?** Secure cookies, Clipboard API and other browser features need a secure context; credentials shouldn't cross the internet in clear text.
35. **Why must port 80 be open for Let's Encrypt when 443 is allow-listed?** The HTTP-01 challenge is validated from the internet on port 80; only the challenge and a redirect are served there.
