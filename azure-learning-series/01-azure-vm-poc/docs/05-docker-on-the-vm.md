# 05 · Docker on the VM

## 1. What is it?

Docker Engine runs containers on the VM; the Compose plugin (`docker compose`) starts the multi-container stack from YAML files. Both come from **Docker's official apt repository**, installed either by cloud-init on first boot or by `host/install-docker.sh`.

## 2. Why?

- The **same** images and compose files run on your laptop, in CI and on the VM, so what passed locally behaves the same in Azure.
- Packaging the app as containers keeps the VM itself almost empty: OS + Docker. Rebuilding a VM from scratch takes minutes.

## 3. How it works

| Topic | What this POC does | Why |
|-------|--------------------|-----|
| Install source | Docker's apt repo with a pinned GPG key (`/etc/apt/keyrings/docker.asc`) | Signed packages, normal `apt upgrade` updates. The `curl get.docker.com \| sh` convenience script works too, but runs an unreviewed script as root |
| Non-root use | Admin user in the `docker` group | No `sudo` for every command. **Note:** `docker` group membership is root-equivalent on that machine |
| Log rotation | `/etc/docker/daemon.json`: json-file, 10 MB × 3 per container | Without it, container logs grow until the disk is full |
| Restart policy | `restart: unless-stopped` on every service | Containers come back after a VM reboot or a Docker restart |
| Image builds | Built **on the VM** from source (`docker compose build`) | No registry needed for POC-1. POC-9 pushes images to a registry instead |
| Resource limits | `deploy.resources.limits.memory` per service | One runaway container cannot starve the others |

**Docker and host firewalls:** Docker writes its own iptables rules for published ports, which **bypass `ufw`** on the VM. In Azure the NSG is the firewall that matters. Only the proxy publishes ports, and the NSG decides who reaches them.

## 4. Real world

Production hosts pin Docker versions, ship container logs to a central system, pull pre-built, scanned images from a private registry (Azure Container Registry), and often use Kubernetes or Azure Container Apps instead of Compose.

## 5. Hands-on (VM)

```bash
# Created with cloud-init? Just verify:
docker version && docker compose version
# No Docker yet (USE_CLOUD_INIT=false or the portal without custom data):
cd ~/azlab/01-azure-vm-poc && ./host/install-docker.sh
exit            # log out and back in so the docker group applies
```

Everyday commands:

```bash
docker ps                                   # running containers
docker images                               # images on disk
docker system df                            # disk used by images / containers / volumes / build cache
docker volume ls                            # named volumes (azlab_db_data, azlab_uploads, ...)
docker logs --tail 50 azlab-web-1           # one container's logs
docker stats --no-stream                    # CPU / memory per container
docker image prune -f                       # remove dangling images left by rebuilds
docker builder prune -f                     # remove build cache (next build is slower)
cat /etc/docker/daemon.json                 # log rotation in place?
```

> `docker system prune -a --volumes` deletes **everything unused, including data volumes** of stopped stacks. Never run it on a VM with data you care about.

## 6. Expected output

```text
$ docker version --format 'Client {{.Client.Version}} / Server {{.Server.Version}}'
Client 29.x / Server 29.x
$ docker compose version
Docker Compose version v2.x
$ id -nG
azureuser adm ... docker
```

## 7. Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| `permission denied while trying to connect to the Docker daemon socket` | Not in `docker` group yet, or not re-logged in | `exit` and SSH again; `id -nG` must show `docker` |
| `docker: command not found` right after creation | cloud-init still installing | `cloud-init status --wait` |
| `docker compose` unknown, `docker-compose` exists | Old v1 Compose | Install `docker-compose-plugin` (the script does) |
| `no space left on device` | Images + build cache + logs | `docker system df`, prune images/build cache, check log rotation; resize the OS disk (VM must be deallocated) |
| Pull rate limit (`toomanyrequests`) | Anonymous Docker Hub pulls are rate-limited | Wait, or `docker login` with a free Docker Hub account |
