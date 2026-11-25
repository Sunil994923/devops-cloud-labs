# 15 · Cleanup and resource decommissioning

## 1. What is it?

Removing everything the POC created so that **nothing keeps billing** and nothing is left exposed: Azure resources, local secrets, and data you no longer need.

## 2. Why?

A deallocated VM still bills for its disk and static IP (doc 13). Forgotten snapshots, unattached disks and public IPs are the classic surprise costs. An unpatched, forgotten VM is also a security risk.

## 3. How it works

Everything in POC-1 is in **one resource group**, so `az group delete` removes it all in the right dependency order. Two things can fall outside the RG:

| Item | Where | Action |
|------|-------|--------|
| `NetworkWatcherRG` / `NetworkWatcher_<region>` | Created automatically by Azure when you create a VNet | Free (basic); delete if you want an empty subscription |
| Budget, cost alerts | Subscription scope | Keep for the next POC, or delete |
| Resources created by hand in another RG | Anywhere | Find them by tag: `az resource list --tag workload=azlab -o table` |

## 4. Before you delete: decide what to keep

| Keep? | How |
|-------|-----|
| Data | `./ops/backup.sh` on the VM, then `scp` the files to your PC (doc 11) |
| Lessons | Note what broke and how you fixed it in the runbook's first-run log |
| Nothing else | Scripts rebuild the whole environment in about 10 minutes |

## 5. Hands-on

### 5.1 Azure (Cloud Shell / Git Bash)

```bash
cd 01-azure-vm-poc/infra/azure-cli
../../../shared/scripts/billing-check.sh rg-azlab-dev-cin     # what exists now
./99-teardown.sh                                               # shows resources, asks you to TYPE the RG name
```

Portal alternative: **Resource groups → rg-azlab-dev-cin → Delete resource group** → type the name → Delete.

### 5.2 Verify nothing is left

```bash
az group exists -n rg-azlab-dev-cin                                   # false
az resource list --tag workload=azlab -o table                        # empty
az disk list --query "[?diskState=='Unattached'].name" -o table       # empty (or not ours)
az network public-ip list --query "[?ipConfiguration==null].name" -o table
az snapshot list -o table
```

After a day: **Cost Management → Cost analysis**. Costs for the RG should stop growing (charges appear with a delay, so the last day may still show).

### 5.3 Your PC

```powershell
# Remove local secrets you no longer need (keys only if you won't reuse them)
Remove-Item 01-azure-vm-poc\.env, 01-azure-vm-poc\infra\azure-cli\vars.env -ErrorAction SilentlyContinue
ssh-keygen -R <PUBLIC_IP>                       # forget the VM's host key
# Edit ~/.ssh/config and remove the "Host azlab" block
# Delete $HOME\azlab-backups if the data is no longer needed
```

### 5.4 Local Docker (if you ran the stack on Docker Desktop)

```powershell
.\ops\compose.ps1 down -v          # -v deletes the local volumes (data) too
docker image rm azlab-sample-app:0.1.0
```

### 5.5 GitHub

Nothing to remove: no secrets were ever committed (CI gitleaks checks this). If you created a token or deploy key for cloning on the VM, **revoke it**: GitHub → Settings → Developer settings → Personal access tokens, or repo → Settings → Deploy keys.

## 6. Expected output

```text
About to DELETE resource group 'rg-azlab-dev-cin' and ALL resources in it:
Name                         Type
---------------------------  ---------------------------------------
vnet-azlab-dev-cin           Microsoft.Network/virtualNetworks
pip-vm-azlab-dev-cin         Microsoft.Network/publicIPAddresses
nsg-azlab-app-dev-cin        Microsoft.Network/networkSecurityGroups
vm-azlab-dev-cin             Microsoft.Compute/virtualMachines
osdisk-vm-azlab-dev-cin      Microsoft.Compute/disks
vm-azlab-dev-cinVMNic        Microsoft.Network/networkInterfaces
Type the resource group name to confirm: rg-azlab-dev-cin
Deleting rg-azlab-dev-cin (several minutes)...
az group exists -n rg-azlab-dev-cin -> false   (expect: false)
```

## 7. Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| Delete fails: resource locked | A delete lock on the RG/resource | Portal → RG → Locks → remove (then delete) |
| Delete takes > 15 min | Normal for some network resources | Wait; check **Activity log** |
| Costs still appear next day | Billing delay | Check again after 24–48 h |
| `ScopeLocked` / `AuthorizationFailed` | Not Owner/Contributor | Ask the subscription owner |

## 8. Final checklist

- [ ] Backups you want are on your PC
- [ ] `az group exists` → `false`; nothing tagged `workload=azlab`
- [ ] No unattached disks, orphaned public IPs or snapshots
- [ ] Local `.env` / `vars.env` removed or kept deliberately; tokens/deploy keys revoked
- [ ] Cost analysis flat after 48 h
