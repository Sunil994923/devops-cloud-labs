# DevOps Interview Questions (with answers)

## DevOps fundamentals
**1. What is DevOps?** A culture and set of practices that unify development and operations to deliver software faster and more reliably, through automation, shared ownership, measurement and fast feedback. *(Module 01)*

**2. Describe the DevOps lifecycle.** Plan → Code → Build → Test → Release → Deploy → Operate → Monitor, with monitoring feeding back into planning.

**3. What are the DORA metrics?** Deployment frequency, lead time for changes, change failure rate, time to restore service.

**4. CI vs Continuous Delivery vs Continuous Deployment?** CI: every change is built and tested automatically. Continuous Delivery: every green build is releasable with one action. Continuous Deployment: every green build is released automatically. *(Module 03)*

**5. What does "build once, deploy many" mean?** Build one immutable artifact per commit and promote that same artifact through dev → qa → prod, changing only configuration. It guarantees that what was tested is what gets released.

## Git & branching
**6. `git merge` vs `git rebase`?** Merge preserves history with a merge commit. Rebase rewrites your commits onto a new base for a linear history. Never rebase shared/pushed branches.

**7. `git reset` vs `git revert`?** Reset moves the branch pointer, rewriting history (local use). Revert creates a new commit that undoes a previous one – safe for shared branches.

**8. Compare GitHub Flow, Git Flow and trunk-based development.** *(Module 02, section 4)*

**9. What is a pull request and why is it important?** A request to merge a branch, with code review, discussion and automated CI checks before the change reaches `main`.

**10. You committed a secret. What do you do?** Revoke/rotate it immediately; then remove it from history (git filter-repo/BFG) and force-push if needed. Removing it in a new commit is not enough.

**11. What is semantic versioning?** MAJOR.MINOR.PATCH – breaking change / new feature / bug fix.

## Environments & configuration
**12. Why keep configuration out of the code/image?** So the same image runs in every environment, config can change without a rebuild, and secrets stay out of Git and images (12-factor). *(Module 04)*

**13. ConfigMap vs Secret?** Both inject configuration; Secrets are for sensitive data, have stricter RBAC and can be encrypted at rest, but are only base64-encoded by default.

**14. What is a feature flag?** A runtime switch that enables/disables a feature without redeploying – enables trunk-based development, gradual rollouts and quick disabling.

**15. What does "fail fast" configuration mean?** Validate configuration at startup and refuse to start if it's invalid, so errors are obvious and immediate instead of hidden.

## Infrastructure
**16. What is Infrastructure as Code?** Managing infrastructure through declarative, versioned files applied by a tool (Terraform, CloudFormation), instead of manual changes. *(Module 05)*

**17. What is Terraform state and why protect it?** It maps code to real resource IDs and can contain secrets. Store it remotely with locking and encryption; never commit it.

**18. What is configuration drift?** Real infrastructure differing from the code because of manual changes; `terraform plan` detects it and `apply` corrects it.

**19. Mutable vs immutable infrastructure?** Mutable: patch servers in place. Immutable: replace them with new ones built from images – more predictable, easy rollback.

**20. Terraform vs Ansible?** Terraform provisions infrastructure (declarative, stateful). Ansible configures software on existing machines (procedural, agentless, over SSH). They are often used together.

## Monitoring & logging
**21. Metrics vs logs vs traces?** Metrics are numeric time series (how much/how fast), logs are discrete events (what happened), traces follow a request across services (where the time went). *(Module 06)*

**22. Explain the RED and USE methods.** RED for services: Rate, Errors, Duration. USE for resources: Utilization, Saturation, Errors.

**23. How does Prometheus collect metrics?** It pulls (scrapes) `/metrics` endpoints at an interval and stores samples in its time-series database; alert rules are evaluated with PromQL.

**24. Counter vs gauge vs histogram?** A counter only increases; a gauge goes up and down; a histogram buckets observations so you can compute percentiles.

**25. Why structured (JSON) logs and request IDs?** Machines can filter and aggregate fields; a request ID correlates all log lines of one request across services.

## Troubleshooting
**26. The application is slow – how do you approach it?** Assess scope (one endpoint or all, one env or all), check recent changes, metrics (latency percentiles, CPU/memory), logs (slow requests), dependencies; mitigate (rollback/scale), then fix the root cause. *(Module 07)*

**27. A container keeps restarting. What do you check?** `docker logs`/`kubectl logs --previous`, exit code (137 = OOM), config and secrets, health-probe settings, recent image changes.

**28. What is a blameless post-mortem?** An incident review that focuses on systemic causes and action items, not individuals, so people report problems honestly.

## Kubernetes
**29. Explain the Kubernetes architecture.** Control plane (API server, etcd, scheduler, controller manager) and worker nodes (kubelet, kube-proxy, container runtime). Controllers reconcile desired with actual state. *(Module 08)*

**30. Pod vs Deployment vs ReplicaSet?** A Pod runs containers; a ReplicaSet keeps N Pods running; a Deployment manages ReplicaSets to provide rolling updates and rollbacks.

**31. Liveness vs readiness probe?** A failing liveness probe restarts the container; a failing readiness probe removes the Pod from Service endpoints without restarting it.

**32. ClusterIP vs NodePort vs LoadBalancer?** Internal only / exposed on a port of every node / an external cloud load balancer.

**33. How do you do a zero-downtime deployment and rollback in Kubernetes?** A RollingUpdate strategy with readiness probes and `maxUnavailable: 0`; `kubectl rollout status` to verify; `kubectl rollout undo` to roll back.

**34. What do `CrashLoopBackOff` and `ImagePullBackOff` mean?** The container repeatedly crashes after starting / the image cannot be pulled (wrong name or tag, missing credentials, not loaded into the cluster).

**35. Requests vs limits?** Requests are what the scheduler reserves for placement; limits are hard caps (CPU throttled, memory over the limit → OOMKilled).

**36. What is a namespace?** A virtual partition of a cluster for isolating teams/environments, with its own RBAC and resource quotas.
