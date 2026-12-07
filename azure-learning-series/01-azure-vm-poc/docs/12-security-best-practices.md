# 12 · Security best practices

## 1. What is it?

Security is layered ("defence in depth"): if one control fails, the next one still stops the attack. Azure secures the physical data centre and hypervisor. **Everything from the network rules up (OS, Docker, app, secrets, data) is your responsibility** on a VM (the shared responsibility model).

## 2. Why?

A public IP is scanned by bots within minutes. Most real incidents on lab VMs come from: SSH open to the world with a weak password, a database or Redis port published to the internet, secrets committed to Git, and unpatched software.

## 3. How it works: controls in this POC, by layer

| Layer | Control | Where | Status in POC-1 |
|-------|---------|-------|-----------------|
| Identity | Least-privilege RBAC: Contributor on the RG, not Owner on the subscription | Portal → RG → Access control | Recommended |
| Network edge | NSG: only 22 + app port, **from your /32 only**; deny everything else | `03-nsg.sh` | ✅ |
| Network edge | 80 open only in https mode (ACME + redirect), 443 still allow-listed | `03-nsg.sh` | ✅ |
| Admin access | SSH keys only (Ed25519), no passwords, no root, `AllowUsers`, `MaxAuthTries 3` | `host/harden-ssh.sh` | ✅ |
| OS | Unattended security updates, reboot check | `host/os-updates.sh` | ✅ |
| Docker | Log rotation (disk exhaustion is an availability attack), resource limits per container | `daemon.json`, compose `deploy.resources` | ✅ |
| Containers | App runs as **non-root** (UID 10001); slim base image; no compilers in the runtime image (multi-stage) | `sample-app/Dockerfile` | ✅ |
| Container network | Only the proxy publishes ports; db/queue/worker on an `internal` network with no internet | compose networks | ✅ |
| Data services | Postgres and Redis password-protected, never published; Redis password via `REDISCLI_AUTH` in the healthcheck | `compose.app.yaml` | ✅ |
| Transport | HTTPS with automatic certificates, HSTS | `PROXY_MODE=https` | ✅ (optional step) |
| HTTP | `nosniff`, `X-Frame-Options DENY`, `Referrer-Policy`, no `Server` header, body-size limit | `common.caddy` | ✅ |
| App | Upload names sanitised (`secure_filename`), size limit, output rendered with `textContent` (no HTML injection) | `web.py`, `index.html` | ✅ |
| Secrets | Only in `.env` on the VM (mode 600 recommended); `.env`, `vars.env`, keys git-ignored; random hex secrets; deploy refuses `change-me` | `.gitignore`, `deploy.sh` | ✅ |
| Supply chain | Pinned Python dependencies; official images | `requirements.txt` | ✅ (pin image digests in production) |
| Repo | Secret scanning on every push (gitleaks), shellcheck | CI | ✅ |
| Admin access | **Azure Bastion**, no public port 22 | — | ⏳ Target (POC-4). A free Developer tier exists in some regions |
| Secrets | **Key Vault + managed identity**, nothing on disk | — | ⏳ Target (POC-4) |
| Data | PaaS database with private endpoint, encryption + backups managed | — | ⏳ Target (POC-4) |
| Edge | **WAF** (Application Gateway / Front Door) | — | ⏳ Target (POC-2) |
| Detection | Microsoft Defender for Cloud, NSG flow logs, central logs | — | ⏳ Target (POC-5) |

The Redis password is passed as a command-line argument (`--requirepass`), so anyone with Docker access on the VM can see it with `docker inspect`. That's acceptable here because Docker access is already root-equivalent; production uses a config file or a managed cache.

## 4. Real world

Zero public management ports, Entra ID for everything, secrets only in Key Vault, private endpoints for data, policies that **deny** public IPs on VMs, image scanning in CI, and regular patching windows with reboot orchestration.

## 5. Hands-on: audit your own deployment

```bash
# Cloud Shell / Git Bash: what is exposed?
az network nsg rule list -g rg-azlab-dev-cin --nsg-name nsg-azlab-app-dev-cin \
  --query "[].{rule:name, port:destinationPortRange, from:sourceAddressPrefix}" -o table
# FAIL if any row shows port 22 from "*", "Internet" or "0.0.0.0/0"
```

```bash
# VM
sudo sshd -T | grep -E 'passwordauthentication|permitrootlogin'        # no / no
sudo ss -tlnp                                                          # only 22 and the proxy ports listen on 0.0.0.0
chmod 600 ~/azlab/01-azure-vm-poc/.env && ls -l ~/azlab/01-azure-vm-poc/.env
./ops/compose.sh exec web id                                           # uid=10001(app) - not root
sudo grep -c "Failed\|Invalid user" /var/log/auth.log                  # background noise from scanners
apt list --upgradable 2>/dev/null | wc -l                              # pending updates
```

```bash
# PC (Git Bash): prove the database and Redis are NOT reachable from the internet
timeout 5 bash -c "</dev/tcp/<PUBLIC_IP>/5432" && echo "OPEN - FIX THIS" || echo "5432 closed: OK"
timeout 5 bash -c "</dev/tcp/<PUBLIC_IP>/6379" && echo "OPEN - FIX THIS" || echo "6379 closed: OK"
```

**If a secret leaks** (committed, pasted in chat, screenshot): **rotate it first**, then clean up. Deleting the commit does not help, because Git history and forks keep it. For this stack: generate new passwords in `.env`. Postgres keeps the password it was **initialised** with, so also run `./ops/compose.sh exec db psql -U app -c "ALTER USER app PASSWORD '<new>'"`. Then `./ops/compose.sh up -d --wait`.

## 6. Expected output

```text
rule                  port   from
allow-ssh-from-admin  22     203.0.113.25/32
allow-app-from-admin  8080   203.0.113.25/32
5432 closed: OK
6379 closed: OK
uid=10001(app) gid=10001(app) groups=10001(app)
```

## 7. Common mistakes

| Mistake | Consequence | Correct |
|---------|-------------|---------|
| SSH open to `Any` "just for today" | Brute-force attempts within minutes | Your /32, `update-my-ip.sh` when it changes |
| `ports: "5432:5432"` on the db "to debug" | Database on the internet if the NSG is open | `./ops/compose.sh exec db psql -U app` or an SSH tunnel: `ssh -L 5432:...` |
| Real secrets in `.env.example` | Leaked in Git | Placeholders only; CI gitleaks catches many cases |
| Sharing the private key with a teammate | Can't revoke one person | Each person gets their own key in `authorized_keys` |
| Running the app container as root | Container escape = root on the VM | `USER app` in the Dockerfile |
