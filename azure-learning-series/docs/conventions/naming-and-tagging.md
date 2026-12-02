# Naming and tagging convention

Applies to every POC in this repository. It is based on the Microsoft Cloud Adoption Framework (CAF) abbreviations, kept short for a lab.

## Pattern

```text
<resource-type>-<workload>-<environment>-<region-code>[-<instance>]
```

| Part | Values used here | Why |
|------|------------------|-----|
| resource-type | CAF abbreviation (table below) | You can tell what something is from its name in any list |
| workload | `azlab` (POC-1); later POCs use their own (e.g. `azlb`) | Groups everything belonging to one POC |
| environment | `dev`, `test`, `prod` | The same scripts can build a second, isolated copy |
| region-code | `cin` = Central India, `sin` = South India, `weu` = West Europe | Names stay unique when you deploy to two regions |
| instance | `001`, `002` (only when there are several) | Scale-out later without renaming |

Rules: lowercase, hyphens only, no spaces. Some resources have stricter limits: storage accounts allow only 3–24 lowercase letters and digits, no hyphens (`stazlabdevcin001`).

## Abbreviations used in this series

| Resource | Prefix | POC-1 example |
|----------|--------|---------------|
| Resource group | `rg-` | `rg-azlab-dev-cin` |
| Virtual network | `vnet-` | `vnet-azlab-dev-cin` |
| Subnet | `snet-` | `snet-app`, `snet-data` |
| Network security group | `nsg-` | `nsg-azlab-app-dev-cin` |
| Public IP | `pip-` | `pip-vm-azlab-dev-cin` |
| Virtual machine | `vm-` | `vm-azlab-dev-cin` |
| OS disk | `osdisk-` | `osdisk-vm-azlab-dev-cin` |
| Snapshot | `snap-` | `snap-vm-azlab-dev-cin-20261201-1830` |
| Action group | `ag-` | `ag-azlab-dev` |
| Alert rule | `alert-` | `alert-vm-azlab-dev-cin-cpu-high` |
| Load balancer *(POC-2)* | `lbe-` / `lbi-` | `lbe-azlb-dev-cin` |
| Application gateway *(POC-2)* | `agw-` | `agw-azlb-dev-cin` |
| Storage account *(POC-3)* | `st` | `stazstdevcin001` |
| Key Vault *(POC-4)* | `kv-` | `kv-azpriv-dev-cin` |
| Log Analytics workspace *(POC-5)* | `log-` | `log-azmon-dev-cin` |

The names are generated in one place, `infra/azure-cli/vars.env.example`, so changing `WORKLOAD` or `ENV_NAME` renames everything consistently.

## One resource group per POC (and per environment)

- Teardown is a single `az group delete` (see [15-cleanup-and-decommission.md](../../01-azure-vm-poc/docs/15-cleanup-and-decommission.md)).
- Cost analysis can be filtered by resource group.
- POCs cannot break each other.

## Tags

Every resource gets these tags (`TAGS` in `vars.env`):

| Tag | Example | Used for |
|-----|---------|----------|
| `workload` | `azlab` | Cost analysis grouped by POC |
| `env` | `dev` | Separating copies of the same POC |
| `owner` | `your-name` | Who to ask before deleting |
| `managed-by` | `az-cli` / `terraform` / `portal` | Whether manual changes will be overwritten |
| `purpose` | `learning` | Clean-up sweeps: anything tagged `learning` older than a week is fair game |

Find everything tagged for a POC, in any resource group:

```bash
az resource list --tag workload=azlab --query "[].{name:name, type:type, rg:resourceGroup}" -o table
```

Portal: **Cost Management → Cost analysis → Group by: Tag → workload**.

## Enablement kit labs

The [enablement kit](../../enablement-kit/README.md) runbooks (PDFs) use a shorter lab pattern, because each scenario is a throwaway lab rather than an environment:

| Item | Enablement kit pattern | Example |
|------|------------------------|---------|
| Resource group | `rg-learn-<section#>-<scenario#>` | `rg-learn-01-03` (Azure Networking, scenario 3) |
| Shared cluster (Section 3) | one AKS cluster for all five labs | `aks-learn` in `rg-learn-03-aks` |
| Tags | `project=learning`, `scenario=<folder-name>` (+ `owner=<you>`) | `scenario=01-pci-3tier-isolation` |
| AWS | `Name` tag + `project=learning` on every resource | see each AWS runbook |

Both patterns keep one resource group (or one tag set) per unit of work, so teardown and cost analysis work the same way. Use the names printed in each runbook so its commands work unchanged; use the CAF pattern above for anything you build to keep.
