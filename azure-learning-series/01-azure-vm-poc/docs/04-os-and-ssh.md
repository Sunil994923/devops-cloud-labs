# 04 · OS configuration and SSH access

## 1. What is it?

SSH (Secure Shell) gives you an encrypted terminal on the VM. Key-based login works like this: your **private key** stays on your PC; the matching **public key** was placed in `/home/azureuser/.ssh/authorized_keys` when the VM was created. After login you configure the OS: updates, users, swap.

## 2. Why?

The VM is yours to secure. Azure protects the hypervisor and the network edge; **inside the OS, security is your job** (the shared responsibility model). An internet-facing VM is attacked within minutes of creation, so key-only SSH from a single IP plus automatic security updates is the minimum.

## 3. How it works

```mermaid
sequenceDiagram
    participant PC as Your PC (private key)
    participant VM as VM sshd (authorized_keys)
    PC->>VM: TCP 22 (allowed by NSG for your IP)
    VM-->>PC: host key (first time: "Are you sure...? yes" → saved in known_hosts)
    PC->>VM: "I have key X"
    VM-->>PC: challenge
    PC->>VM: signature made with the private key
    VM-->>PC: verified with the public key → shell
```

- The **host key** fingerprint protects you from talking to an impostor. If it changes unexpectedly, SSH refuses to connect.
- OpenSSH on Windows refuses private keys that other users can read ("UNPROTECTED PRIVATE KEY FILE").
- Ubuntu reads `/etc/ssh/sshd_config.d/*.conf` in name order and **the first value for an option wins**. `host/harden-ssh.sh` writes `10-azlab-hardening.conf` so its settings take priority over the `50-cloud-init.conf` that Azure creates.

## 4. Real world

Production removes public SSH entirely: **Azure Bastion** (browser or native client), Entra ID login for Linux VMs, just-in-time access (Defender for Cloud), and configuration management (Ansible, cloud-init, golden images) instead of manual changes.

## 5. Hands-on

### Fix key permissions (PC, PowerShell; only if SSH complains)

```powershell
$key = "$HOME\.ssh\azlab_ed25519"          # or the .pem the portal gave you
icacls $key /inheritance:r                 # remove inherited permissions
icacls $key /grant:r "${env:USERNAME}:R"   # only you may read it
```

### Connect (PC)

```powershell
ssh -i "$HOME\.ssh\azlab_ed25519" azureuser@<PUBLIC_IP>
# first time: type "yes" to accept the host fingerprint
```

Make it short with `~/.ssh/config` (PC: `C:\Users\<you>\.ssh\config`):

```text
Host azlab
    HostName <PUBLIC_IP or DNS name>
    User azureuser
    IdentityFile ~/.ssh/azlab_ed25519
    ServerAliveInterval 30
```

Now `ssh azlab` and `scp file azlab:~` just work.

### First-login setup (VM)

```bash
cloud-init status --wait            # if created with cloud-init: wait for "status: done"
sudo apt-get update && sudo apt-get -y upgrade
# Get the repo's host scripts onto the VM: either upload the POC (doc 06, sync.ps1) or:
#   git clone https://github.com/Sunil994923/azure-learning-series.git   (private repo: needs a token)
cd ~/azlab/01-azure-vm-poc          # after sync.ps1
./host/os-updates.sh                # unattended security upgrades + reboot-pending check
./host/swap.sh                      # 2 GiB swap (essential on 1 GiB sizes, cheap insurance on B2s)
./host/harden-ssh.sh                # keep this session open, test a NEW ssh session before closing it
```

Useful checks:

```bash
hostnamectl; lsb_release -d          # OS and version
nproc; free -h; df -h /              # CPU, RAM, disk
ip -brief addr                       # private IP (10.10.1.x) - the public IP is NOT on the VM's NIC
curl -s https://api.ipify.org; echo  # the public IP as the internet sees it
sudo journalctl -u ssh --since "1 hour ago" | grep -i "invalid user" | tail   # login attempts
```

> **Why doesn't `ip addr` show the public IP?** Azure translates (NATs) the public IP to the NIC's private IP at the edge. The VM only knows its private address.

## 6. Expected output

```text
$ ./host/harden-ssh.sh
Applied /etc/ssh/sshd_config.d/10-azlab-hardening.conf. Effective settings:
permitrootlogin no
maxauthtries 3
passwordauthentication no
x11forwarding no
allowusers azureuser
```

## 7. Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| `WARNING: UNPROTECTED PRIVATE KEY FILE!` | Key readable by other Windows users | `icacls` commands above |
| `Permission denied (publickey)` | Wrong key, wrong user (`azureuser`), or key not on VM | Check `-i` path and username; portal → VM → **Reset password** → *Reset SSH public key* |
| `Connection timed out` | NSG source IP outdated / VM stopped | `infra/azure-cli/update-my-ip.sh`; start the VM |
| `REMOTE HOST IDENTIFICATION HAS CHANGED` | VM was recreated with the same IP | `ssh-keygen -R <PUBLIC_IP>` (only if you **know** you recreated it) |
| Locked out after hardening | Wrong `AllowUsers` or config | Portal → VM → **Serial console** (needs boot diagnostics) or **Run command** → `sudo rm /etc/ssh/sshd_config.d/10-azlab-hardening.conf && sudo systemctl reload ssh` |
| `sudo: unable to resolve host` | Hostname not in `/etc/hosts` after rename | `echo "127.0.1.1 $(hostname)" \| sudo tee -a /etc/hosts` |

## 8. Checklist

- [ ] `ssh azlab` works with the key; password login disabled
- [ ] Unattended security upgrades enabled; swap active
- [ ] You know the recovery path: Serial console / Run command / Reset SSH key
