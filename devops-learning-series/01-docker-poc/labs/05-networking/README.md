# Lab 05 – Docker Networking

**Level:** Intermediate · **Time:** ~40 min

## Learning objectives
- Explain the `bridge`, `host` and `none` network drivers.
- Connect containers by **name** using a user-defined network (built-in DNS).
- Understand port publishing and network isolation.

---

## 1. What is it?
Every container gets its own **network namespace** – its own interfaces, IP address, routing table and ports. Docker networks decide which containers can talk to each other and to the outside world.

| Driver | What it does | When to use |
|---|---|---|
| `bridge` (default) | Private virtual network on the host; containers get internal IPs (172.17.x.x) | Single-host apps – the default |
| **user-defined bridge** | Same, **plus automatic DNS by container name** and isolation from other networks | Always prefer this over the default bridge |
| `host` | Container uses the host's network stack directly (no isolation, no `-p` needed) | Max network performance (Linux only) |
| `none` | No network at all | Batch jobs that must be offline |
| `overlay` | Spans multiple hosts | Docker Swarm (Kubernetes uses its own CNI) |

## 2. Why?
Real applications are several services (web, database, cache). They must find each other **without hard-coded IPs** (IPs change every time a container is recreated) and the database must **not** be exposed to the internet.

## 3. How it works internally
```mermaid
flowchart LR
    Browser -->|"localhost:5000"| NAT["Host port 5000<br/>(iptables NAT / Docker proxy)"]
    subgraph appnet["user-defined bridge: appnet (172.20.0.0/16)"]
        W["web<br/>172.20.0.2:5000"]
        R["redis<br/>172.20.0.3:6379"]
        DNS(("Embedded DNS<br/>127.0.0.11"))
    end
    NAT --> W
    W -- "redis:6379" --> DNS
    DNS -. "resolves to 172.20.0.3" .-> W
    W --> R
```
- Docker creates a Linux **bridge** (virtual switch) and a **veth pair** per container (one end in the container, one on the bridge).
- `-p 5000:5000` adds a **NAT rule**: traffic to host port 5000 is forwarded to container port 5000.
- On user-defined networks, Docker runs an **embedded DNS server at 127.0.0.11** that resolves container names and network aliases.

## 4. Real-world usage
Docker Compose (Lab 06) creates a user-defined network automatically, so services reach each other via `http://<service-name>:<port>` – e.g. `REDIS_HOST=redis`. Kubernetes Services provide the same idea cluster-wide.

---

## 5. Hands-on

### Step 1 – Inspect the default networks
```bash
docker network ls          # bridge, host, none
docker network inspect bridge --format '{{json .IPAM.Config}}'
```

### Step 2 – Default bridge: no DNS by name
```bash
docker run -d --name redis-default redis:7.4-alpine
docker run --rm alpine:3.20 ping -c 1 redis-default       # bad address -> no name resolution
docker rm -f redis-default
```

### Step 3 – User-defined network: DNS works
```bash
docker network create appnet
docker run -d --name redis --network appnet redis:7.4-alpine
docker run -d --name web --network appnet -p 5000:5000 -e REDIS_HOST=redis docker-poc:1.0

curl http://localhost:5000/visits     # {"visits": 1, ...}
curl http://localhost:5000/visits     # {"visits": 2, ...}

docker exec web python -c "import socket; print(socket.gethostbyname('redis'))"   # 172.x.x.x
docker network inspect appnet --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{println}}{{end}}'
```
Notice that **redis has no `-p`** → it is unreachable from your laptop, but `web` reaches it over `appnet`.

### Step 4 – Network isolation
```bash
docker network create othernet
docker run --rm --network othernet alpine:3.20 ping -c 1 -W 2 redis   # fails: different network
docker network connect othernet web      # a container can join several networks
docker network inspect othernet --format '{{range .Containers}}{{.Name}} {{end}}'
docker network disconnect othernet web
```

### Step 5 – Port publishing variants
```bash
docker run -d --name web2 -p 127.0.0.1:5001:5000 docker-poc:1.0   # only reachable from this machine
docker run -d --name web3 -P docker-poc:1.0                         # random host port for EXPOSEd ports
docker port web3                                                    # e.g. 5000/tcp -> 0.0.0.0:55012
docker rm -f web2 web3
```

### Step 6 – Network aliases (simple round-robin)
```bash
docker run -d --name api1 --network appnet --network-alias api docker-poc:1.0
docker run -d --name api2 --network appnet --network-alias api docker-poc:1.0
for i in 1 2 3 4; do docker run --rm --network appnet curlimages/curl:8.10.1 -s http://api:5000/ ; echo; done
# "hostname" alternates between the two containers
```

### Clean up
```bash
docker rm -f web redis api1 api2
docker network rm appnet othernet
```

---

## 6. Verification checklist
- [ ] `web` reached `redis` by name on a user-defined network.
- [ ] Redis was not reachable from the host.
- [ ] You can explain what `-p 127.0.0.1:5001:5000` means.

## 7. Common errors
| Error | Cause | Fix |
|---|---|---|
| `Cannot reach Redis at redis:6379` / `Name or service not known` | Containers on different networks or on the default bridge | Put both on the same user-defined network |
| `Connection refused` from host | Port not published, or app listens on `127.0.0.1` inside the container | Add `-p`; bind the app to `0.0.0.0` |
| `Bind for 0.0.0.0:5000 failed: port is already allocated` | Host port in use | Pick another host port (`-p 5002:5000`) |
| `network appnet has active endpoints` on `network rm` | Containers still attached | Remove/disconnect them first |

➡️ Next: [Lab 06 – Docker Compose & Multi-Container Apps](../06-docker-compose/README.md)
