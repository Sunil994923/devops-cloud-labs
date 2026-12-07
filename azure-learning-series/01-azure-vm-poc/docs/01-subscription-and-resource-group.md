# 01 · Subscription and resource group

## 1. What is it?

- A **subscription** is the billing and access boundary: every resource is created in exactly one subscription, and its charges go to that subscription's payment method or credit.
- A **resource group (RG)** is a folder inside a subscription for resources that share a lifecycle. It has a region, but the region only says where the RG's *metadata* is stored; the resources inside can be in other regions.
- A **region** is the physical data-centre location of each resource.

```mermaid
flowchart LR
    tenant["Tenant (Entra ID)<br/>users, groups"] --> sub["Subscription<br/>billing + access boundary"]
    sub --> rg1["rg-azlab-dev-cin<br/>POC-1"]
    sub --> rg2["rg-azlb-dev-cin<br/>POC-2 (later)"]
    rg1 --> r1["vnet, nsg, pip, vm, disk ..."]
```

## 2. Why?

- **Cleanup:** deleting the RG deletes everything in it, which is the only reliable way to be sure nothing keeps billing.
- **Cost visibility:** Cost Management can group and filter by RG and by tag.
- **Access control:** you can give a teammate *Contributor* on one RG without access to the rest of the subscription.

## 3. How it works

- Access is granted with **Azure RBAC** role assignments (`Owner`, `Contributor`, `Reader` ...) at a scope: management group → subscription → resource group → resource. Lower scopes inherit.
- Resource **providers** (`Microsoft.Compute`, `Microsoft.Network`) must be registered on a subscription before you can create their resource types. New subscriptions register common ones on first use; `az-preflight.sh` checks and registers them.
- **Quotas** limit how many vCPUs you can run per region and VM family. Free trials have low quotas. `az vm list-usage -l <region>` shows them.

## 4. Real world

Organisations use one subscription per environment or team (prod / non-prod), and one RG per application per environment (`rg-payments-prod-weu`). Policies (Azure Policy) can force tags, restrict regions and block expensive SKUs.

## 5. Hands-on

### Portal

1. Create the account at <https://azure.microsoft.com/free/>: sign in with a Microsoft account, phone check, card check.
2. Portal <https://portal.azure.com> → **Subscriptions**: state should be **Active**.
3. **Cost Management → Budgets → + Add**: a monthly budget with email alerts at 50 / 80 / 100 % ([cost guardrails](../../docs/conventions/cost-guardrails.md)).
4. **Resource groups → + Create**: subscription = yours, name `rg-azlab-dev-cin`, region **Central India** → Tags tab: `workload=azlab`, `env=dev`, `owner=<you>` → **Review + create**.

### CLI (Cloud Shell or Git Bash)

```bash
az login                                   # Cloud Shell: already logged in
az account list -o table                   # which subscriptions can I see?
az account set --subscription "<name or id>"

cd 01-azure-vm-poc/infra/azure-cli
cp vars.env.example vars.env               # edit: LOCATION, OWNER, DNS_LABEL, SSH key path
./01-resource-group.sh                     # runs the preflight, then creates the RG
```

## 6. Expected output

```text
==> Subscription: Azure subscription 1 00000000-0000-0000-0000-000000000000
==> Resource group: rg-azlab-dev-cin  (location: centralindia)
Preflight for centralindia / Standard_B2s
  OK   Azure CLI 2.93.0
  OK   subscription 'Azure subscription 1' is Enabled
  OK   provider Microsoft.Compute registered
  OK   provider Microsoft.Network registered
  OK   provider Microsoft.Storage registered
  OK   Standard_B2s available in centralindia
       Quota                   Used    Limit
       Total Regional vCPUs    0       4
       Standard BS Family vCPUs 0      4
Preflight passed.
==> Creating resource group rg-azlab-dev-cin
Name              Location      State
rg-azlab-dev-cin  centralindia  Succeeded
```

## 7. Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| `The subscription is not registered to use namespace 'Microsoft.Compute'` | Provider not registered | `az provider register -n Microsoft.Compute` (the preflight does this) |
| `Standard_B2s ... restricted` / `SkuNotAvailable` | Size not offered to your subscription in that region (common on free trials) | Try another region (`southindia`, `westeurope`) or size; re-run preflight |
| `QuotaExceeded ... Total Regional Cores` | vCPU quota too low | Use a smaller size, or request a quota increase (portal → Quotas) |
| `AuthorizationFailed` | Your account has only Reader on the subscription | Ask the owner for Contributor on the RG |
| Wrong subscription used | Several subscriptions, wrong default | `az account show`; set `SUBSCRIPTION_ID` in `vars.env` |

## 8. Checklist

- [ ] Subscription Active, budget with alerts created
- [ ] `vars.env` created from the example (git-ignored)
- [ ] Preflight passed, RG `rg-azlab-dev-cin` exists with tags
