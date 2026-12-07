# Docker Interview Questions (with answers)

Practise answering out loud, then demonstrate with the labs.

## Fundamentals
**1. What is the difference between a container and a virtual machine?**
A VM virtualizes hardware and runs a full guest OS on a hypervisor (GBs, minutes to boot). A container virtualizes the OS: it is an isolated process sharing the host kernel, isolated with namespaces and limited with cgroups (MBs, seconds to start). Containers are lighter but provide weaker isolation than VMs.

**2. Explain Docker's architecture.**
Client (CLI) → REST API → daemon (`dockerd`) → `containerd` → `runc` → kernel. The daemon manages images, containers, networks and volumes; registries store images. *(Lab 01)*

**3. Image vs container?**
An image is a read-only template of layers plus metadata. A container is a runtime instance of an image plus a writable layer. One image → many containers.

**4. What are namespaces and cgroups?**
Namespaces isolate what a process can *see* (pid, net, mnt, uts, ipc, user). Cgroups limit what it can *use* (CPU, memory, I/O).

## Dockerfiles & images
**5. What is an image layer and how does the build cache work?**
Each filesystem-changing instruction creates a layer. Docker reuses a cached layer when the instruction and all previous layers are unchanged; the first change invalidates all following layers. Hence: copy `requirements.txt` and install dependencies before copying the source. *(Lab 02, step 5)*

**6. `CMD` vs `ENTRYPOINT`?**
`ENTRYPOINT` defines the executable; `CMD` provides default arguments (or the default command if there is no entrypoint). `docker run image args` replaces `CMD` but not `ENTRYPOINT` (use `--entrypoint`).

**7. `COPY` vs `ADD`?**
`COPY` copies local files. `ADD` also extracts local tar archives and can download URLs. Prefer `COPY` for clarity.

**8. `ARG` vs `ENV`?**
`ARG` exists only at build time (`--build-arg`). `ENV` persists into the running container.

**9. How do you reduce image size?**
Slim/alpine/distroless base, multi-stage builds, `--no-cache-dir`, combine `RUN` steps and clean up in the same layer, `.dockerignore`.

**10. What is a multi-stage build and why use it?**
Multiple `FROM` stages; the final image copies only needed artifacts. Smaller, more secure images, and tests can run as a build gate. *(Lab 08)*

**11. Why should containers not run as root?**
If the app is compromised, root in the container is closer to root on the host (especially with mounts or kernel bugs). Use `USER`.

**12. Exec form vs shell form?**
Exec form (`["gunicorn","app:app"]`) runs the process as PID 1, so it receives signals like SIGTERM for graceful shutdown. Shell form wraps it in `/bin/sh -c`.

## Runtime
**13. What happens on `docker stop`?** SIGTERM, wait 10 s (grace period), then SIGKILL.
**14. What does exit code 137 mean?** Killed by SIGKILL – often out of memory (`OOMKilled: true`).
**15. Explain restart policies.** `no`, `on-failure[:N]`, `always`, `unless-stopped`. *(Lab 03)*
**16. How do you debug a container that keeps crashing?** `docker logs`, `docker inspect` (exit code, OOM), `docker run -it --entrypoint sh image`, `docker events`.

## Storage
**17. Volumes vs bind mounts vs tmpfs?** Volumes are Docker-managed and portable (production data). Bind mounts map a host path (development, config). tmpfs lives in memory. *(Lab 04)*
**18. How do you back up a volume?** Run a temporary container that mounts the volume and a host folder, then `tar` from one to the other. *(Lab 04, step 6)*

## Networking
**19. Default bridge vs user-defined bridge?** User-defined networks provide DNS resolution by container name and better isolation. *(Lab 05)*
**20. What does `-p 8080:80` do?** It publishes container port 80 on host port 8080 using NAT rules. `EXPOSE` alone publishes nothing.
**21. How do containers in Compose find each other?** By service name, via Docker's embedded DNS (127.0.0.11) on the project network.

## Compose & registries
**22. What is Docker Compose used for?** Declarative definition of multi-container apps; local dev and integration-test environments. *(Lab 06)*
**23. Does `depends_on` wait until a service is ready?** Not by default – only until it starts. Use `condition: service_healthy` with a healthcheck.
**24. Tag vs digest?** A tag is a mutable pointer; a digest (`sha256:…`) is an immutable content hash. Pin by digest for full reproducibility.
**25. Why not deploy `latest`?** It is ambiguous and mutable: you can't tell which code runs, and rollback is impossible. Deploy version or git-SHA tags. *(Lab 07)*
**26. How do you handle secrets with Docker?** Never bake them into images or commit them. Use env vars injected at run time from a secret store, Docker/Compose secrets, or Kubernetes Secrets. Log in to registries with access tokens.

## Scenario questions
**27. A container works locally but not on the server. What do you check?** Image tag/digest is the same, CPU architecture, env vars/config, mounted volumes, network/ports/firewall, resource limits, logs.
**28. How would you deploy a new version with minimal downtime and rollback?** Build and tag an immutable version, deploy, health-check, keep the previous tag, and re-deploy it if the check fails. *(Lab 08 `deploy.sh`; Kubernetes rolling updates in the DevOps repo)*
