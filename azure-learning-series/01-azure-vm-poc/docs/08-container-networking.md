# 08 · Networking and communication between containers

## 1. What is it?

Compose creates user-defined bridge networks. Containers on the same network reach each other **by service name** through Docker's built-in DNS (`db:5432`, `queue:6379`, `web:8000`). POC-1 uses two networks:

| Network | Type | Members | Can reach the internet? |
|---------|------|---------|-------------------------|
| `azlab_edge` | normal bridge | proxy, web | Yes |
| `azlab_backend` | `internal: true` | web, worker, queue, db | **No** |

`web` is on both: it receives traffic from the proxy and talks to the database and queue.

## 2. Why?

- **Least privilege between tiers.** The proxy cannot open a connection to the database; the database and worker cannot reach the internet. A compromised component reaches less.
- **No hard-coded IPs.** Container IPs change on every re-creation; service names don't.
- **Only one published port.** `expose:` (web 8000) documents a port for other containers but does **not** publish it on the VM. Only the proxy uses `ports:`.

## 3. How it works

```mermaid
flowchart LR
    subgraph vmhost["VM (host network namespace)"]
        p8080(["0.0.0.0:8080"])
    end
    subgraph edge["azlab_edge 172.x.0.0/16"]
        proxy[proxy]
        web[web]
    end
    subgraph backend["azlab_backend (internal)"]
        webb[web]
        worker[worker]
        queue[(queue)]
        db[(db)]
    end
    p8080 -->|"DNAT (iptables)"| proxy
    proxy -->|"web:8000"| web
    webb -->|"db:5432"| db
    webb -->|"queue:6379"| queue
    worker --> db
    worker --> queue
    worker -. "✘ no route" .-> internet((internet))
```

- Docker's embedded DNS server (`127.0.0.11` inside each container) answers service names with container IPs on the **shared** networks only. The proxy can't even resolve `db`.
- Published ports are implemented with iptables DNAT on the host, before `ufw`, which is why the NSG matters (doc 05).
- Connection strings are built from service names and secrets in `.env`: `postgresql://app:<pw>@db:5432/app`, `redis://:<pw>@queue:6379/0`.

## 4. Real world

The same separation appears as subnets + NSGs between VMs (doc 02), Kubernetes NetworkPolicies, or private endpoints for PaaS databases. The rule is identical: each tier can reach only the next one.

## 5. Hands-on (VM or local)

```bash
cd ~/azlab/01-azure-vm-poc
docker network ls | grep azlab
docker network inspect azlab_backend --format '{{.Internal}} {{range .Containers}}{{.Name}} {{end}}'

# DNS by service name
./ops/compose.sh exec web python -c "import socket; print(socket.gethostbyname('db'))"

# The worker has NO internet (internal network)
./ops/compose.sh exec worker python -c "import urllib.request; urllib.request.urlopen('https://example.com', timeout=5)"

# web DOES (via the edge network) - needed by apps that call external APIs
./ops/compose.sh exec web python -c "import urllib.request; print(urllib.request.urlopen('https://example.com', timeout=5).status)"

# The proxy cannot resolve the database at all
./ops/compose.sh exec proxy nslookup db || true

# Nothing but the proxy is published on the VM
sudo ss -tlnp | grep -E ':(8080|8000|5432|6379)\b'
```

## 6. Expected output

```text
true azlab-web-1 azlab-worker-1 azlab-queue-1 azlab-db-1
172.19.0.3
urllib.error.URLError: <urlopen error [Errno -3] Temporary failure in name resolution>
200
*** Can't find db: No answer
LISTEN 0 4096 0.0.0.0:8080 ... users:(("docker-proxy",...))
```

(Exact IPs differ. These results were observed in a local test run of this stack.)

## 7. Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| `could not translate host name "db"` | Service not on a shared network, or wrong name | Check `networks:` of both services |
| Worker needs an external API but times out | It is on `internal` only | Add it to `edge` (or a dedicated egress network); in Azure, consider outbound rules |
| `Connection refused` to `localhost:5432` from a container | `localhost` inside a container is the container itself | Use the service name `db` |
| Port reachable from the internet that shouldn't be | `ports:` used instead of `expose:` | Only the proxy publishes ports |
