# Jenkins & GitHub Integration – Interview Questions (with answers)

## Jenkins basics & architecture
**1. What is Jenkins?** An open-source, Java-based automation server, mostly used for CI/CD, extended by plugins.

**2. Explain the controller/agent architecture.** The controller hosts the UI and configuration, schedules builds and stores results. Agents connect to it and execute build steps on executors. Labels route work to suitable agents. Best practice is 0 executors on the controller. *(Module 02)*

**3. What is an executor?** A build slot on a node. N executors = N concurrent builds on that node.

**4. How do agents connect?** Inbound (agent connects to controller via WebSocket/TCP with a secret – used here), SSH (controller connects to agent), or cloud agents created on demand (Docker/Kubernetes plugins).

**5. Where does Jenkins store its data? How do you back it up?** In `JENKINS_HOME` (jobs, builds, plugins, credentials, config). Back up the directory/volume (excluding workspaces if desired), protect it because it contains the encrypted secrets and the master key. *(Module 01)*

**6. Freestyle vs Pipeline vs Multibranch?** Freestyle: UI-configured, not versioned. Pipeline: Jenkinsfile, one branch. Multibranch: one job per branch/PR that has a Jenkinsfile. *(Module 03)*

## Pipelines
**7. Declarative vs Scripted pipeline?** Declarative has a fixed structure (`pipeline/agent/stages/steps/post`), validation, `when`, `options`; Scripted is free-form Groovy in `node {}`. *(Module 07)*

**8. What does `post` do, and what conditions exist?** It runs after stages: `always`, `success`, `failure`, `unstable`, `changed`, `fixed`, `regression`, `aborted`, `cleanup`.

**9. How do you run stages in parallel?** A `parallel { stage(...) ... }` block. *(pipelines/04)*

**10. How do you pass files between stages that run on different agents?** `stash`/`unstash` (small files) or `archiveArtifacts` / an artifact repository. *(pipelines/03)*

**11. How do you make a stage conditional?** `when { branch 'main' }`, `when { expression { ... } }`, `when { changeRequest() }`, etc.

**12. Why might a pipeline fail with `NotSerializableException`?** Pipelines are CPS-transformed so they can survive restarts; local variables must be serializable. Use `@NonCPS` methods or shell scripts for such logic.

**13. What's the difference between single and double quotes in `sh` steps?** Double quotes are interpolated by Groovy before execution; single quotes pass the string to the shell. Use single quotes with secrets.

**14. How do you add a manual approval?** The `input` step, wrapped in `timeout`, with `agent none` at that stage so no executor is held. *(pipelines/06)*

## Triggers & GitHub integration
**15. What build triggers exist?** Manual, webhook (`githubPush`), poll SCM, cron, upstream jobs, remote API calls, Multibranch branch indexing. *(Module 03)*

**16. Webhook vs polling?** Webhooks are push-based, instant and cheap, but need Jenkins to be reachable. Polling is pull-based and works behind firewalls, but is delayed and wasteful. *(Module 05)*

**17. Walk me through what happens when a developer pushes code.** Push → GitHub sends a webhook POST to `/github-webhook/` → the GitHub plugin matches the repo URL to jobs → the job is queued → an executor checks out the commit → lint/test/build/deploy → status reported back to GitHub. *(Module 05 sequence diagram)*

**18. How does Jenkins build pull requests?** A Multibranch Pipeline with the GitHub Branch Source discovers PRs, creates `PR-N` jobs, builds the merge result with the target branch and reports a commit status to the PR. *(Module 06)*

**19. How do you prevent PR builds from deploying?** Use conditions such as `when { branch 'main' }` / `!env.CHANGE_ID`, and never expose deploy credentials to PR builds (especially from forks).

**20. How do you secure a webhook?** Configure a shared secret; Jenkins verifies the `X-Hub-Signature-256` HMAC. Restrict network access to GitHub's hook IP ranges.

**21. How is Jenkins notified that a GitHub check should be green/red?** Jenkins calls the GitHub Commit Status/Checks API with a token that has `statuses: write` (or via a GitHub App).

## Credentials & security
**22. How do you manage secrets in Jenkins?** The Credentials plugin stores them encrypted; pipelines refer to them by ID via `credentials()` or `withCredentials`, and values are masked in logs. Use folder-scoped credentials and least-privilege tokens. *(Module 04)*

**23. PAT vs GitHub App for Jenkins?** A PAT is simple but tied to a user. A GitHub App has fine-grained permissions, isn't tied to a person, issues short-lived tokens and gets higher rate limits – preferred for organizations.

**24. What are the risks of mounting the Docker socket into Jenkins?** Anyone who can run a job gets root-equivalent access to the host. Alternatives: Docker-in-Docker, rootless BuildKit, Kaniko, dedicated build agents. *(Module 01)*

**25. How do you harden a Jenkins instance?** Authentication + matrix/role-based authorization, CSRF protection, no builds on the controller, agents with least privilege, updated plugins, credentials scoped to folders, script approval, HTTPS, backups.

## Operations & troubleshooting
**26. A build is stuck "waiting for next available executor". Why?** No online node matches the label, all executors are busy, or the node is offline. *(Module 09)*

**27. How do you limit disk usage?** `buildDiscarder`/`logRotator`, `cleanWs()`, pruning Docker images, external artifact storage.

**28. Jenkins was down while developers pushed. What happens?** Webhooks fail (GitHub shows failed deliveries, which you can redeliver). Multibranch periodic scans or polling catch up on missed changes.

**29. How do you make Jenkins itself reproducible?** Run it as a container with plugins in `plugins.txt` (this repo), configuration as code (the JCasC plugin), and jobs as Jenkinsfiles / Job DSL in Git.

**30. How would you debug a pipeline that works locally but fails in Jenkins?** Compare the environment (tool versions, env variables, working directory, user/permissions, network/proxy, credentials). Reproduce the exact command inside the Jenkins container (`docker compose exec jenkins sh`) and read the first error in the console log.
