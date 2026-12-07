# POC-1 Runbook · Azure VM end to end

Step-by-step execution. Each phase ends with a **checkpoint**: don't continue until your output matches. Concepts: [guide](../guides/POC-1-Guide-Azure-VM.md). Problems: [troubleshooting](../../01-azure-vm-poc/docs/14-troubleshooting-and-performance.md).

| Label | Where | Shell |
|-------|-------|-------|
| **PC** | Your Windows computer | PowerShell |
| **CLI** | Azure Cloud Shell **or** Git Bash/WSL on your PC with the Azure CLI | Bash |
| **VM** | Inside the VM after `ssh` | Bash |

Placeholders: `<PUBLIC_IP>`, `<LABEL>` (your DNS label), `<you@example.com>`. Time: about 2–3 hours for phases A–J the first time.

| Phase | What | Topic docs | Billing starts? |
|-------|------|------------|-----------------|
| A | Prove the stack locally | 00 | No |
| B | Azure account, budget, CLI, preflight | 01 | No |
| C | Resource group, network, NSG | 01, 02 | Public IP only |
| D | VM, auto-shutdown | 03, 13 | **Yes** |
| E | SSH, OS hardening, Docker | 04, 05 | |
| F | Deploy the stack over HTTP | 06, 08 | |
| G | HTTPS with a DNS name | 07 | |
| H | Multi-user, monitoring, alerts | 09, 10 | |
| I | Backup and restore drill | 11 | |
| J | Security audit, day-2 update, stop/start | 12, 13, 06 | |
| K | Teardown | 15 | **Stops** |

---

## Phase A · Prove the stack locally (free)

**PC**

```powershell
git clone https://github.com/Sunil994923/devops-cloud-labs.git
cd devops-cloud-labs\azure-learning-series\01-azure-vm-poc
Copy-Item .env.example .env
notepad .env        # set POSTGRES_PASSWORD and REDIS_PASSWORD to long random hex values
                    # (e.g. run in Git Bash: openssl rand -hex 24)
.\ops\compose.ps1 up -d --build --wait
.\ops\compose.ps1 ps
```

Browser: `http://localhost:8080`: submit some text, watch it go `queued → processing → done`.

**Git Bash** (same folder): `./ops/smoke-test.sh http://localhost:8080`

✅ **Checkpoint A:** all five containers are up (four `healthy`), and the smoke test prints `All checks passed.` Then `.\ops\compose.ps1 down` (keep the volumes).

---

## Phase B · Azure account, budget, CLI, preflight

1. Create the account: <https://azure.microsoft.com/free/> (doc [01](../../01-azure-vm-poc/docs/01-subscription-and-resource-group.md)).
2. Portal → **Cost Management → Budgets → + Add**: monthly amount, alerts at 50/80/100 % to your email.
3. **CLI** (choose one):
   - **Cloud Shell:** portal top bar → `>_` → Bash. Then `git clone` this repo (private: use a fine-grained read-only token) or upload the `01-azure-vm-poc` and `shared` folders.
   - **Git Bash on PC:** `az login`.
4. SSH key (**PC**):

   ```powershell
   ssh-keygen -t ed25519 -f "$HOME\.ssh\azlab_ed25519" -C "azlab"
   ```

   (Cloud Shell: upload `azlab_ed25519.pub` and point `SSH_PUBLIC_KEY_PATH` at it.)

5. **CLI**:

   ```bash
   cd 01-azure-vm-poc/infra/azure-cli
   cp vars.env.example vars.env
   nano vars.env     # OWNER, DNS_LABEL (e.g. azlab-<initials>-01), SSH_PUBLIC_KEY_PATH, SHUTDOWN_EMAIL, ALERT_EMAIL
   ../../../shared/scripts/az-preflight.sh centralindia Standard_B2s
   ```

✅ **Checkpoint B:** `Preflight passed.` and a budget exists. If the size is restricted, change `LOCATION`/`REGION_CODE` or `VM_SIZE` in `vars.env` and re-run.

---

## Phase C · Resource group, network, NSG

**CLI**

```bash
./01-resource-group.sh
./02-network.sh
./03-nsg.sh
```

*Portal alternative:* create the same resources by hand using docs [01](../../01-azure-vm-poc/docs/01-subscription-and-resource-group.md) and [02](../../01-azure-vm-poc/docs/02-networking.md). Or skip straight to the VM wizard in doc [03](../../01-azure-vm-poc/docs/03-vm-provisioning-and-sizing.md), which can create the VNet and IP for you; then lock down the NSG as in doc 02.

✅ **Checkpoint C:** the public IP shows `Standard / Static` with your FQDN; the NSG lists `allow-ssh-from-admin 22` and `allow-app-from-admin 8080`, both from `<your IP>/32`.

---

## Phase D · Create the VM

**CLI**

```bash
./04-vm.sh
./05-auto-shutdown.sh
./07-lifecycle.sh status
```

✅ **Checkpoint D:** `VM running`, the public IP is printed, auto-shutdown is set. Portal → VM → Overview shows Running, Standard_B2s, and the expected IP. **Billing for compute has started.**

---

## Phase E · SSH, OS hardening, Docker

**PC**: create `C:\Users\<you>\.ssh\config` (doc [04](../../01-azure-vm-poc/docs/04-os-and-ssh.md)):

```text
Host azlab
    HostName <PUBLIC_IP>
    User azureuser
    IdentityFile ~/.ssh/azlab_ed25519
```

```powershell
ssh azlab                     # type "yes" once for the host fingerprint
```

**VM**

```bash
cloud-init status --wait      # "status: done" (Docker installed by cloud-init)
docker version && docker compose version
exit                          # (only needed if docker said "permission denied")
```

**PC**: upload the POC (this also brings the `host/` scripts):

```powershell
cd devops-cloud-labs\azure-learning-series\01-azure-vm-poc
.\ops\sync.ps1 -VmHost <PUBLIC_IP> -KeyPath "$HOME\.ssh\azlab_ed25519"
```

**VM**

```bash
cd ~/azlab/01-azure-vm-poc
./host/os-updates.sh
./host/swap.sh
./host/harden-ssh.sh          # keep this session open; in a NEW PC terminal: ssh azlab → must still work
```

✅ **Checkpoint E:** `ssh azlab` works in a new terminal; `sudo sshd -T | grep passwordauthentication` → `no`; `docker ps` works without sudo; `free -m` shows swap.

---

## Phase F · Deploy the stack (HTTP)

**VM**

```bash
cd ~/azlab/01-azure-vm-poc
cp .env.example .env
sed -i "s/^POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$(openssl rand -hex 24)/" .env
sed -i "s/^REDIS_PASSWORD=.*/REDIS_PASSWORD=$(openssl rand -hex 24)/" .env
sed -i "s#^PUBLIC_BASE_URL=.*#PUBLIC_BASE_URL=http://$(curl -s https://api.ipify.org):8080#" .env
sed -i "s/^APP_ENV=.*/APP_ENV=azure-dev/" .env
chmod 600 .env
./ops/deploy.sh
```

**PC**: browser `http://<PUBLIC_IP>:8080`. The header shows `environment azure-dev` and the public URL. Submit a file.

**Git Bash on PC**: `./ops/smoke-test.sh http://<PUBLIC_IP>:8080`

**VM**: network isolation check (doc [08](../../01-azure-vm-poc/docs/08-container-networking.md)):

```bash
sudo ss -tlnp | grep -E ':(8080|8000|5432|6379)\b'     # only :8080 (docker-proxy)
./ops/compose.sh exec worker python -c "import urllib.request; urllib.request.urlopen('https://example.com', timeout=5)"   # fails: no internet
```

✅ **Checkpoint F:** the smoke test passes **from the PC** across the internet; only port 8080 listens on the VM's public side; the worker has no internet access.

---

## Phase G · HTTPS with the free DNS name

**CLI**

```bash
nslookup <LABEL>.centralindia.cloudapp.azure.com      # returns <PUBLIC_IP>
sed -i 's/^ENABLE_HTTPS=.*/ENABLE_HTTPS="true"/' vars.env
./03-nsg.sh                                            # adds 80 (Internet) and 443 (your IP)
```

**VM**

```bash
cd ~/azlab/01-azure-vm-poc
sed -i 's/^PROXY_MODE=.*/PROXY_MODE=https/' .env
sed -i 's/^SITE_DOMAIN=.*/SITE_DOMAIN=<LABEL>.centralindia.cloudapp.azure.com/' .env
sed -i 's/^ACME_EMAIL=.*/ACME_EMAIL=<you@example.com>/' .env
sed -i 's#^PUBLIC_BASE_URL=.*#PUBLIC_BASE_URL=https://<LABEL>.centralindia.cloudapp.azure.com#' .env
./ops/deploy.sh
./ops/compose.sh logs proxy | grep -i "certificate obtained"
```

**PC**: browser `https://<LABEL>.centralindia.cloudapp.azure.com` → padlock. Then remove the old 8080 rule:

```bash
# CLI
az network nsg rule delete -g rg-azlab-dev-cin --nsg-name nsg-azlab-app-dev-cin -n allow-app-from-admin
```

✅ **Checkpoint G:** valid Let's Encrypt certificate; `http://` redirects to `https://`; the smoke test passes (`deploy.sh` runs it over HTTPS).

---

## Phase H · Multi-user, monitoring, alerts

1. Add a teammate's public IP to the 443 (or 8080) rule (doc [02](../../01-azure-vm-poc/docs/02-networking.md)). Both of you submit jobs and watch each other's appear.
2. **Git Bash on PC**: 30 parallel submissions (doc [09](../../01-azure-vm-poc/docs/09-multi-user-access.md) §5). Then on the **VM**: `./ops/compose.sh up -d --scale worker=3 --no-recreate` and watch the queue drain faster. Scale back with `--scale worker=1`.
3. **VM**: `./ops/status.sh`, then break and recover it: `./ops/compose.sh stop queue` → `curl -s localhost:8080/ready` shows 503 → `./ops/compose.sh start queue`. (In HTTPS mode, the proxy no longer listens on 8080: use `curl -s --resolve <LABEL>.centralindia.cloudapp.azure.com:443:127.0.0.1 https://<LABEL>.centralindia.cloudapp.azure.com/ready`.)
4. **CLI**: `./06-monitoring-alerts.sh`. Confirm the action-group email. Optionally load the CPU (`yes > /dev/null &` ×2 on the VM for ~20 min, then `pkill yes`) and receive the alert.

✅ **Checkpoint H:** two users see the same board; `/ready` returned 503 while the queue was down and recovered by itself; the alert rule exists (and fired, if you tested it).

---

## Phase I · Backup and restore drill

**VM**

```bash
./ops/backup.sh
# browser: submit 2 new jobs
./ops/restore.sh ~/backups/azlab-db-<ts>.dump ~/backups/azlab-uploads-<ts>.tgz    # type: restore
./ops/smoke-test.sh https://<LABEL>.centralindia.cloudapp.azure.com   # or http://127.0.0.1:8080 in HTTP mode
```

**PC**: copy the backups off the VM:

```powershell
scp -i "$HOME\.ssh\azlab_ed25519" "azureuser@<PUBLIC_IP>:~/backups/*" "$HOME\azlab-backups\"
```

**CLI**: `./08-snapshot.sh create && ./08-snapshot.sh list`

✅ **Checkpoint I:** the 2 jobs submitted after the backup are gone after the restore; backup files are on your PC; a snapshot exists. (Delete the snapshot when done: `./08-snapshot.sh delete <name>`.)

---

## Phase J · Security audit, day-2 update, stop/start

1. Run the audit in doc [12](../../01-azure-vm-poc/docs/12-security-best-practices.md) §5. Ports 5432 and 6379 must be **closed** from your PC.
2. **Day-2 change (PC):** edit `sample-app/sampleapp/templates/index.html` (e.g. the `<h1>` text), set `APP_VERSION=0.1.1` in the VM's `.env`, then:

   ```powershell
   .\ops\sync.ps1 -VmHost <PUBLIC_IP> -KeyPath "$HOME\.ssh\azlab_ed25519" -Deploy
   ```

   Refresh the browser: new heading, version 0.1.1; data still there.
3. **Stop/start (CLI):** `./07-lifecycle.sh stop`, then `./07-lifecycle.sh start`. **VM:** `./ops/status.sh`: everything is healthy again without redeploying; same IP and URL.

✅ **Checkpoint J:** the audit is clean; the update was deployed without data loss; the stack survived a deallocate/start on its own.

---

## Phase K · Teardown

**VM** (optional): `./ops/backup.sh`, then copy the files off (phase I).

**CLI**

```bash
./99-teardown.sh            # type the RG name
az group exists -n rg-azlab-dev-cin                     # false
az resource list --tag workload=azlab -o table          # empty
```

**PC**: `ssh-keygen -R <PUBLIC_IP>`, remove the `Host azlab` block, revoke any GitHub token you created for Cloud Shell/VM cloning.

✅ **Checkpoint K:** the RG is gone, nothing is tagged `workload=azlab`, and Cost analysis is flat after 48 h (doc [15](../../01-azure-vm-poc/docs/15-cleanup-and-decommission.md)).

---

## First-run log

The Azure parts of this POC were written and checked against Azure CLI 2.93 locally but **not yet executed on a live subscription**. Record the first real run here, and fix the docs where reality differs.

| Date | Phase | Region / size | Result | Notes / deviations |
|------|-------|---------------|--------|--------------------|
| | A | local | | |
| | B–D | | | |
| | E–F | | | |
| | G | | | |
| | H–J | | | |
| | K | | | |
