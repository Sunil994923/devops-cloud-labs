# Azure and Docker glossary

Read once before you open the Azure portal. Most "what do I click?" confusion is a vocabulary problem.

## Azure building blocks

| Term | Plain-language meaning | In POC-1 |
|------|------------------------|----------|
| **Tenant** | Your organisation's identity directory (Microsoft Entra ID). Users and groups live here. | Created with your account |
| **Subscription** | The billing container. Every resource belongs to exactly one subscription. Free trial and pay-as-you-go are subscription types. | Your free trial / PAYG subscription |
| **Resource group (RG)** | A folder for resources that share a lifecycle. Deleting the RG deletes everything in it. | `rg-azlab-dev-cin` |
| **Region** | The physical data-centre location. It affects latency, price and which VM sizes are offered. | `centralindia` |
| **Resource provider** | The Azure service behind a resource type (`Microsoft.Compute`, `Microsoft.Network`). It must be *registered* on the subscription. | Checked by `az-preflight.sh` |
| **Tag** | A `key=value` label on a resource, used for cost reports and cleanup. | `workload=azlab env=dev owner=...` |
| **Virtual network (VNet)** | Your private network in Azure, with an address range such as `10.10.0.0/16`. | `vnet-azlab-dev-cin` |
| **Subnet** | A slice of the VNet (`10.10.1.0/24`). Resources get private IPs from a subnet. | `snet-app` (VM), `snet-data` (reserved) |
| **Private IP** | Address inside the VNet, reachable only from inside Azure (or over VPN). | `10.10.1.4` (typical) |
| **Public IP** | Internet-reachable address. **Standard** SKU is always static: it survives stop/start. | `pip-vm-azlab-dev-cin` |
| **DNS label** | Free DNS name on a public IP: `<label>.<region>.cloudapp.azure.com`. | Used for HTTPS (docs/07) |
| **NSG (network security group)** | A stateful firewall: an ordered list of allow/deny rules, attached to a subnet or a NIC. | `nsg-azlab-app-dev-cin` on `snet-app` |
| **Inbound rule** | One NSG line: from which **source** to which **destination port**, allow or deny, with a priority (lower number = evaluated first). | SSH 22 and app 8080 from your IP |
| **Source port vs destination port** | The source port is chosen randomly by your PC; it is almost always `*`. The destination port is the service on the VM (22, 8080, 443). | **Never** put 8080 in "source port" |
| **NIC** | The VM's network interface: it connects the VM to a subnet and optionally a public IP. | Created by `az vm create` |
| **Virtual machine (VM)** | A rented computer (vCPU, RAM, disk) running an OS that **you** manage: patching, users, firewall inside the OS. | `vm-azlab-dev-cin` |
| **Image** | The OS template a VM is created from. | Ubuntu Server 24.04 LTS |
| **Size (SKU)** | The VM's hardware profile, e.g. `Standard_B2s` = 2 vCPU / 4 GiB. **The main cost driver.** | `Standard_B2s` |
| **B-series (burstable)** | Cheap sizes that earn CPU credits while idle and spend them under load. Ideal for labs; poor for sustained CPU. | Monitor "CPU Credits Remaining" |
| **OS disk / data disk** | Managed disks. The OS disk holds the OS (and here Docker volumes); data disks are optional extra drives. | 64 GiB Standard SSD, no data disk |
| **Snapshot** | A point-in-time copy of a managed disk. *Incremental* snapshots store only changed blocks. | `infra/azure-cli/08-snapshot.sh` |
| **Trusted launch** | Secure boot + virtual TPM for Gen2 VMs. On by default. | Default |
| **cloud-init / custom data** | A script/config the VM runs on first boot. | Installs Docker (`infra/cloud-init/docker-host.yaml`) |
| **Boot diagnostics** | Serial console output and a screenshot of the VM's console: how you debug a VM you cannot SSH into. | Enabled by `04-vm.sh` |
| **Deallocate** | Stop the VM **and release its hardware**: compute billing stops. "Stop" inside the OS does **not** deallocate. | `07-lifecycle.sh stop` |
| **Auto-shutdown** | Daily scheduled deallocation, with an optional email warning. | `05-auto-shutdown.sh` |
| **Azure Bastion** | Managed jump host: SSH through the portal with no public port 22. | Target state (docs/12) |
| **Managed identity** | An identity Azure gives a VM so it can call other Azure services without stored keys. | Target state (docs/12) |
| **Key Vault** | Managed secret store. | Target state (secrets are in `.env` in POC-1) |
| **Private endpoint** | Gives a PaaS service (database, storage) a private IP inside your VNet. | Target state (POC-4) |
| **Azure Monitor** | Metrics, logs and alerts. VM host metrics (CPU, disk, network) are free and automatic. | `06-monitoring-alerts.sh` |
| **Cloud Shell** | A browser terminal with the Azure CLI already logged in. | Run the infra scripts without installing anything |

## Docker and application terms

| Term | Plain-language meaning | In POC-1 |
|------|------------------------|----------|
| **Image** | Read-only template to start containers from. | `azlab-sample-app:0.1.0`, `caddy:2-alpine`, `postgres:16-alpine`, `redis:7-alpine` |
| **Container** | A running instance of an image: isolated process + filesystem + network namespace. | proxy, web, worker, queue, db |
| **Docker Compose** | One or more YAML files that define a multi-container stack. | `platform/compose.*.yaml` + `sample-app/compose.app.yaml` |
| **Named volume** | Docker-managed storage that survives container re-creation. | `db_data`, `queue_data`, `uploads`, `caddy_data` |
| **User-defined network** | A private Docker network with DNS by service name. `internal: true` = no route out. | `edge` (proxy ↔ web), `backend` (internal) |
| **Reverse proxy** | The single front door: receives browser traffic and forwards it to the app. Terminates TLS. | Caddy |
| **Upstream** | Where the proxy forwards traffic to. | `UPSTREAM=web:8000` |
| **Healthcheck** | A command Docker runs to decide whether a container is healthy; `depends_on: service_healthy` waits for it. | `/ready` (web), heartbeat (worker), `pg_isready`, `redis-cli ping` |
| **Liveness vs readiness** | Liveness: "is the process alive?". Readiness: "can it serve requests right now (dependencies OK)?". | `/health` vs `/ready` |
| **Worker** | A background process that consumes jobs from a queue; it has no HTTP port. | `python -m sampleapp.worker` |
| **Queue** | A list of pending work between web and worker; it decouples request time from processing time. | Redis list `jobs` |
| **202 Accepted** | HTTP status meaning "received, will be processed later; poll for the result". | `POST /api/jobs` |
| **`.env` file** | `KEY=value` settings that Compose reads. Holds secrets: **never committed**. | `01-azure-vm-poc/.env` from `.env.example` |
| **`PUBLIC_BASE_URL`** | The URL users type. The app uses it to build links; if wrong, links point at `localhost`. | `http://<PUBLIC_IP>:8080` |
| **ACME / Let's Encrypt** | Protocol and free certificate authority that issue TLS certificates automatically. | Caddy in `https` mode |
