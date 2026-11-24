# Module 05 – Infrastructure Management Fundamentals (Infrastructure as Code)

**Level:** Intermediate · **Time:** ~45 min · **Files:** [`infra/terraform/`](../../../02-devops-poc/infra/terraform)
**Optional tool:** Terraform CLI (free) – https://developer.hashicorp.com/terraform/install · Windows: `winget install Hashicorp.Terraform`

## Learning objectives
- Explain infrastructure management: provisioning, configuration, immutable vs mutable infrastructure.
- Use Terraform's workflow: `init → plan → apply → destroy`.
- Understand state, idempotency and drift.

---

## 1. What is infrastructure management?
Everything the application runs **on**: servers/VMs, networks, load balancers, DNS, databases, container platforms. Managing it means **provisioning** (create), **configuring** (install/set up), **scaling**, **updating** and **decommissioning** it.

| Approach | Description | Problems / benefits |
|---|---|---|
| Manual ("ClickOps") | Click in a cloud console, SSH and type commands | Not repeatable, undocumented, "snowflake servers" |
| Scripts | Bash/PowerShell scripts | Better, but not idempotent – running twice may break things |
| **Infrastructure as Code (IaC)** | Declarative files in Git describe the desired infrastructure; a tool makes reality match | Repeatable, reviewable (PRs), versioned, self-documenting |

### Tool landscape
| Category | Tools | Purpose |
|---|---|---|
| Provisioning | **Terraform/OpenTofu**, CloudFormation, Bicep, Pulumi | Create infrastructure |
| Configuration management | Ansible, Chef, Puppet | Configure existing servers |
| Container orchestration | Kubernetes, Docker Compose | Run and scale containers |

**Immutable infrastructure:** instead of patching a running server, build a new image and replace the server/container. Containers make this the default (that's what `deploy.sh` does).

## 2. Why?
Recreate a whole environment in minutes, keep dev/qa/prod identical, review infrastructure changes in pull requests, and recover from disasters by re-applying code.

## 3. How Terraform works internally
```mermaid
flowchart LR
    TF["*.tf files<br/>(desired state)"] --> PLAN["terraform plan"]
    STATE[("terraform.tfstate<br/>(what Terraform created)")] --> PLAN
    REAL["Real infrastructure<br/>(Docker here, cloud APIs normally)"] -- refresh --> PLAN
    PLAN -- "diff: + create  ~ update  - destroy" --> APPLY["terraform apply"]
    APPLY -- "API calls via provider" --> REAL
    APPLY --> STATE
```
- **Provider** – plugin that talks to an API (here `kreuzwerker/docker` → Docker Engine API; in the cloud `hashicorp/aws`, `azurerm`, `google`).
- **Resource** – one managed object (`docker_network`, `docker_container`).
- **State** – JSON file mapping your code to real object IDs. **Contains sensitive data – never commit it** (git-ignored here). Teams store state remotely (S3, Azure Storage, Terraform Cloud) with locking.
- **Plan** – a dry run showing exactly what will change.
- **Idempotency** – applying the same code twice changes nothing the second time.
- **Drift** – reality changed outside Terraform; the next `plan` shows it and `apply` repairs it.

## 4. Real-world usage
The same `init/plan/apply` workflow provisions VPCs, Kubernetes clusters (EKS/AKS/GKE), databases and DNS in the cloud – typically run from a CI/CD pipeline after a PR is approved. This lab uses Docker so it costs nothing.

---

## 5. Hands-on
```bash
./scripts/build.sh                     # makes sure devops-poc-app:1.0.0 exists
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
# Windows Docker Desktop: uncomment docker_host = "npipe:////./pipe/docker_engine"
```

### Step 1 – init: download the provider
```bash
terraform init
```
**Expected:** `Terraform has been successfully initialized!` – a `.terraform/` folder and `.terraform.lock.hcl` (commit the lock file; it pins provider versions).

### Step 2 – fmt & validate
```bash
terraform fmt -check
terraform validate          # Success! The configuration is valid.
```

### Step 3 – plan
```bash
terraform plan
```
**Expected:** `Plan: 4 to add, 0 to change, 0 to destroy.` (1 network, 1 image reference, 2 containers)

### Step 4 – apply
```bash
terraform apply             # type "yes"
terraform output urls       # ["http://localhost:9101", "http://localhost:9102"]
curl http://localhost:9101/
docker ps --filter name=devops-iac
```

### Step 5 – Idempotency and change
```bash
terraform plan                                  # No changes. Your infrastructure matches the configuration.
terraform apply -var replicas=3                 # Plan: 1 to add -> only the new container is created
```

### Step 6 – Drift detection
```bash
docker rm -f devops-iac-dev-1                   # someone "fixes" things manually...
terraform plan                                  # Terraform notices: 1 to add
terraform apply -auto-approve                   # ...and restores the desired state
```

### Step 7 – destroy
```bash
terraform destroy           # removes containers + network (image kept: keep_locally = true)
```

---

## 6. Verification
- [ ] Second `plan` showed **No changes** (idempotency).
- [ ] Terraform recreated a manually deleted container (drift).
- [ ] You can explain why `terraform.tfstate` must not be committed.

## 7. Common errors
| Error | Fix |
|---|---|
| `Error pinging Docker server` / `cannot connect to the Docker daemon` | Docker not running; on Windows set `docker_host = "npipe:////./pipe/docker_engine"` |
| `Unable to find image devops-poc-app:1.0.0` | Run `./scripts/build.sh` first, or set `image_tag` to an existing tag |
| `port is already allocated` | Change `base_port` |
| `Error acquiring the state lock` | Another Terraform run is active; wait, or `terraform force-unlock <id>` if it crashed |
| `Invalid value for variable` (environment) | This lab only allows `dev`/`qa` (see validation block in `variables.tf`) |

➡️ Next: [Module 06 – Monitoring & Logging](06-monitoring-and-logging.md)
