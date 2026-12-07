# End-to-End CI/CD – Interview Questions (with answers)

Use the demos in [Module 06](06-health-checks-failure-rollback.md) to back your answers with something you have actually run.

## The pipeline
**1. Walk me through your CI/CD pipeline.** Push → webhook → Jenkins checks out the commit → installs pinned dependencies in a venv → builds an artifact → unit tests with an 80% coverage gate → parallel quality gates (flake8, bandit, hadolint, kubeconform) → Docker build with build metadata → tags `<semver>-<build>-<sha>`, `sha-*`, `latest` → push to the registry → deploy (Docker or a Kubernetes rolling update) → health, smoke and version checks → automatic rollback on failure. PRs stop after the image build.

**2. CI vs CD?** CI = integrate, build and test every change automatically. CD = continuously deliver/deploy the verified artifact. Here, stages 1–6 are CI and 7–12 are CD.

**3. Why build the image once and promote it?** So the exact artifact that passed the tests is what runs. Rebuilding per environment can pull different dependency versions.

**4. How do you make builds traceable?** Immutable tags with the build number and git SHA, OCI labels, build args exposed at `GET /`, the Jenkins build description, and Kubernetes `change-cause` annotations.

**5. Why not deploy `latest`?** It's mutable and ambiguous – you can't tell what's running or roll back reliably. This pipeline deploys the immutable tag and never moves `latest` to a known-bad image.

## Quality & security
**6. Which quality gates do you use and why parallel?** Tests + coverage, lint, SAST (bandit), Dockerfile lint, manifest schema validation. Running them in parallel cuts the time to the slowest check.

**7. Give an example of a gate catching a real issue.** Bandit flagged B104 (Flask bound to 0.0.0.0) on the first run; the fix defaults to 127.0.0.1. *(Module 03, stage 5)*

**8. What other checks would you add in a real project?** Dependency vulnerability scanning (pip-audit, Trivy for images), SonarQube, integration/contract tests, image signing (cosign), SBOM generation.

**9. How do you handle credentials in the pipeline?** Jenkins Credentials referenced by ID; `withCredentials` scoped to the steps that need them; `--password-stdin`; a per-build `DOCKER_CONFIG` so logins don't persist; logout in `finally`; GitHub Secrets for Actions. Nothing secret is in Git.

## Deployment
**10. Rolling update vs recreate vs blue/green vs canary?** Recreate: stop old, start new (downtime – the Docker target). Rolling: replace Pods gradually (zero downtime – the k8s target). Blue/green: switch traffic between two full environments. Canary: send a small share of traffic to the new version first.

**11. What do `maxUnavailable: 0` and `maxSurge: 1` do?** The rollout never drops below the desired number of ready Pods and adds at most one extra Pod at a time.

**12. Why do readiness probes matter for safe deployments?** A Pod gets traffic only when it's ready. A bad release never becomes ready, so users stay on the old Pods and the rollout stalls → failure detected → rollback.

**13. What's `progressDeadlineSeconds`?** How long a Deployment may go without progress before it's marked failed; `rollout status` then exits non-zero.

## Failure handling & rollback
**14. How does your pipeline detect a failed deployment?** A deploy step error, a rollout timeout, a `/health` that never returns 200, failed smoke tests, or a running version that doesn't match the deployed tag.

**15. How does rollback work?** Docker: the previous image is recorded before deploying; on failure it's redeployed and re-verified. Kubernetes: `kubectl rollout undo`. Manual: the `ROLLBACK_TO_TAG` parameter redeploys any existing tag without rebuilding.

**16. What if there is nothing to roll back to?** The broken container is removed and the build reports "manual action required" (Demo D).

**17. What makes rollbacks hard in real systems?** Database schema changes, data written by the new version, and coordinated multi-service releases. Mitigations: backward-compatible migrations (expand/contract), feature flags, roll forward.

**18. A deployment failed at 2 AM. What evidence do you have?** The build log, the archived `failed_container.log` / pod descriptions, the Kubernetes rollout history, Prometheus metrics, and the build description with tag and target.

## Platform & tooling
**19. Why is Jenkins running builds against the host Docker daemon, and the risks?** It's simple and fast locally, but the socket is root-equivalent. In production use isolated agents, Kaniko/BuildKit rootless, or ephemeral Kubernetes agents.

**20. Why does the kubeconform stage pipe manifests via stdin?** The Docker CLI in Jenkins talks to the host daemon; the Jenkins workspace path doesn't exist on the host, so bind mounts would be empty. stdin avoids this. (Same for hadolint.)

**21. Jenkins vs GitHub Actions?** Jenkins: self-hosted, plugin ecosystem, full control, you operate it. Actions: managed, YAML in the repo, tight GitHub integration, pay per minute beyond the free tier. *(Module 08)*

**22. How do you scale this pipeline for many microservices?** A shared library for common stages, Multibranch/Organization folders, ephemeral Kubernetes agents, a central registry, GitOps (ArgoCD/Flux) for deployment, and per-service ownership.

**23. What is GitOps and how would this pipeline change?** Git holds the desired cluster state; an operator (ArgoCD/Flux) syncs it. The pipeline would stop running `kubectl` and instead commit the new image tag to a config repo; rollback becomes `git revert`.

**24. How do you measure whether your CI/CD is good?** The DORA metrics: deployment frequency, lead time for changes, change failure rate, time to restore. This pipeline's automatic rollback directly improves time to restore.
