# 02 · Networking: VNet, subnets, NSG, public and private IP

## 1. What is it?

| Piece | POC-1 value | Role |
|-------|-------------|------|
| VNet | `vnet-azlab-dev-cin`, `10.10.0.0/16` | Your private network in Azure (65,536 addresses) |
| Subnet `snet-app` | `10.10.1.0/24` | Where the VM's NIC lives. The NSG is attached here |
| Subnet `snet-data` | `10.10.2.0/24` | Reserved, empty. Later POCs put private databases/endpoints here |
| Private IP | e.g. `10.10.1.4` | Assigned to the NIC from `snet-app`; how Azure resources talk privately |
| Public IP | `pip-vm-azlab-dev-cin`, Standard, static | How the internet (you) reaches the VM |
| DNS label | `<label>.centralindia.cloudapp.azure.com` | Free DNS name on the public IP; needed for HTTPS |
| NSG | `nsg-azlab-app-dev-cin` | Stateful firewall rules on the subnet |

## 2. Why?

- **Default-deny from the internet.** Without an allow rule, nothing from the internet reaches the VM.
- **Least exposure.** Only the ports you need, only from the addresses that need them. Bots scan every Azure IP for port 22 within minutes of it appearing.
- **Room to grow.** A sensible address plan now (one subnet per tier) means private databases, gateways and Bastion fit in later without renumbering.

## 3. How it works

```mermaid
flowchart LR
    internet["Internet<br/>(your PC 203.0.113.25)"] --> pip["Public IP<br/>20.x.x.x"]
    pip --> nsg{"NSG on snet-app<br/>rules by priority"}
    nsg -- "22, 8080 from 203.0.113.25/32 → Allow" --> nic["NIC 10.10.1.4"]
    nsg -- "anything else → DenyAllInBound (65500)" --> drop["dropped"]
    nic --> vm["VM"]
```

- **Rules are evaluated by priority** (100–4096, lowest first); the first match wins. Azure adds default rules at 65000+: allow inside the VNet, allow the Azure load balancer probe, **deny all other inbound**.
- **Stateful:** if inbound 22 is allowed, the reply traffic is allowed automatically. You do not write outbound rules for replies.
- **Source port is almost always `*`.** Your PC picks a random source port (e.g. 51123) for every connection. The service port (22, 8080) is the **destination** port.
- **Subnet vs NIC NSG:** an NSG can be on the subnet, the NIC, or both. If both, traffic must pass **both**. POC-1 uses only the subnet NSG (`az vm create --nsg ""` stops a second NIC-level NSG being created).
- **Standard public IPs are always static** and **secure by default**: inbound traffic is blocked unless an NSG allows it.
- **Outbound:** the VM reaches the internet (apt, Docker Hub, Let's Encrypt) through its public IP. A VM *without* a public IP in a new VNet may have no outbound access at all (Azure is retiring "default outbound access"); later POCs add a NAT Gateway for that case.

## 4. Real world

Production designs use hub-and-spoke VNets, one subnet per tier (web / app / data / private endpoints / Bastion), NSGs on every subnet, no public IPs on VMs (traffic enters through Application Gateway or a load balancer), and NSG flow logs into Log Analytics.

## 5. Hands-on

### CLI

```bash
# Cloud Shell / Git Bash, 01-azure-vm-poc/infra/azure-cli
./02-network.sh     # VNet + 2 subnets + static public IP (+ DNS label if DNS_LABEL is set)
./03-nsg.sh         # NSG with SSH + 8080 from your current public IP, attached to snet-app
```

Your home IP changed (new Wi-Fi, ISP reconnect) and SSH times out?

```bash
./update-my-ip.sh   # rewrites the source of the admin rules to your current IP
```

Let a teammate reach the app (http mode):

```bash
az network nsg rule update -g rg-azlab-dev-cin --nsg-name nsg-azlab-app-dev-cin \
  -n allow-app-from-admin --source-address-prefixes 203.0.113.25/32 198.51.100.7/32
```

### Portal (if you prefer clicking, or created the VM with the wizard)

VM → **Networking** (Network settings) → **Create port rule → Inbound port rule**:

| Field | SSH rule | App rule |
|-------|----------|----------|
| Source | **IP Addresses** | **IP Addresses** |
| Source IP addresses/CIDR ranges | your public IP (from <https://api.ipify.org>) | same |
| Source port ranges | **`*`** | **`*`** |
| Destination | Any | Any |
| Service | SSH | Custom |
| Destination port ranges | **22** | **8080** |
| Protocol / Action | TCP / Allow | TCP / Allow |
| Priority / Name | 300 / allow-ssh-from-admin | 310 / allow-app-from-admin |

> **Most common mistake:** putting `8080` in **Source port ranges** of the SSH rule. Source port stays `*`; 8080 goes in **Destination** port ranges of a **separate** rule.

## 6. Expected output

```text
Ip            Fqdn                                         Sku       Allocation
------------  -------------------------------------------  --------  ----------
20.193.x.x    azlab-sk-01.centralindia.cloudapp.azure.com  Standard  Static

Name                      Prio    Port    Source
------------------------  ------  ------  -----------------
allow-ssh-from-admin      300     22      203.0.113.25/32
allow-app-from-admin      310     8080    203.0.113.25/32
```

Verify from your PC (PowerShell) once the VM exists:

```powershell
Test-NetConnection <PUBLIC_IP> -Port 22     # TcpTestSucceeded : True
```

## 7. Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| SSH / browser **times out** (no "refused") | NSG does not allow your **current** IP, or the VM is stopped | `./update-my-ip.sh`; `./07-lifecycle.sh status` |
| Portal: `SourceAddressPrefix ... missing` on save | "My IP address" option failed to fill | Choose **IP Addresses** and paste your IP |
| Works from home, not from office | Office has a different public IP (or blocks outbound 8080/22) | Add the office IP; use HTTPS on 443 (rarely blocked) |
| `connection refused` (fast failure) | NSG is fine, nothing listening on that port in the VM | `docker compose ps` / `ss -tlnp` on the VM |
| `DnsRecordInUse` / label taken | DNS labels are unique per region | Pick another `DNS_LABEL` |
| Teammate can't connect, you can | Their IP not in the rule | Add their `/32` to the app rule |

## 8. Checklist

- [ ] VNet + `snet-app` + `snet-data`, static Standard public IP (+ DNS label)
- [ ] NSG on `snet-app` with exactly the rules you intended, sources `/32`
- [ ] No rule with source `Any`/`*` on port 22
