# Case study: hosting a real multi-container business app on one Azure VM

POC-1's design comes from hosting a real application this way. The application itself is not part of this repository and is described only generically here. What carries over are the **infrastructure lessons**, which apply to any similar app.

## The application (generic description)

An internal web application for business users and their customers:

- **web:** UI + API (a Node.js framework). Users upload documents; each upload is analysed by an external AI API **during the request**, which can take up to ~90 seconds.
- **worker:** background decisions, reminders and batch jobs; no HTTP port.
- **queue:** Redis, used as the job broker between web and worker.
- **database:** PostgreSQL, the source of truth.
- **proxy:** Caddy, the only published port.
- One image for web and worker (different start commands), and a shared volume for uploaded files.

The complete step-by-step guide used for that deployment is available, anonymised, as [reference/azure-vm-beginner-guide.md](reference/azure-vm-beginner-guide.md).

It was proven locally with Docker Compose first, then moved unchanged onto one Ubuntu VM (`Standard_B2s`, 64 GiB disk) on an Azure free trial, reachable at `http://<PUBLIC_IP>:8080` for a demo audience. The longer-term target was a "proper" Azure design: TLS on 443, Bastion, PostgreSQL Flexible Server, Blob Storage, Azure OpenAI and Key Vault behind private endpoints, managed identity, and Azure Monitor.

## Problems met (or designed against), and what POC-1 does about it

| # | Problem | Root cause | Lesson | Where POC-1 applies it |
|---|-------------|------------|--------|------------------------|
| 1 | Long uploads at risk of gateway timeouts | The AI call happens inside the upload request (up to ~90 s), longer than typical proxy defaults | Proxy timeouts must exceed the slowest **synchronous** request, and slow work belongs in a worker | `common.caddy` 130 s; sample app returns `202` and processes in the worker |
| 2 | Submitted cases stuck in "processing" forever | The hosting platform started only the web process; the worker wasn't running | The worker is part of the product: deploy and health-check it like the web | Worker has its own healthcheck (heartbeat); smoke test fails if jobs don't finish |
| 3 | Worker must read files that web has just saved | Each container has its own filesystem | web and worker must share one store (volume now, Blob later) | `uploads` volume mounted in both |
| 4 | Links sent to customers pointed at `localhost` | Base URL taken from a default | Every generated link needs an explicit public base URL setting | `PUBLIC_BASE_URL`, tested in unit tests |
| 5 | Login looped on `http://<IP>` | Session cookie marked `Secure`; browsers drop Secure cookies over HTTP | Either serve HTTPS or tie cookie security to the real scheme | Doc 07 (HTTPS mode); doc 09 notes |
| 6 | "Copy link" buttons silently failed | Clipboard API needs a secure context (HTTPS) | Plain-HTTP demos break browser features in surprising ways | Doc 07 explains; HTTPS mode built in |
| 7 | Image build killed on a 1 GiB VM | Framework build needs > 1 GiB RAM | Size for the **build**, not just the runtime, or build elsewhere | Doc 03 sizing; `host/swap.sh`; future: build in CI (POC-9) |
| 8 | Image build broke after a dependency update | A major ORM version changed its configuration format | Pin dependency versions; upgrade deliberately | `requirements.txt` pinned; CI builds on every change |
| 9 | Could not SSH after setting up the firewall | `8080` typed into the SSH rule's **source** port | Source port is `*`; the service port is the destination | Doc 02 rule table + warning |
| 10 | SSH refused the key on Windows | Private key file readable by other users | `icacls` to lock down the key | Doc 04 |
| 11 | Demo URL changed after a restart | Dynamic public IP | Static (Standard) IP, or update the base URL after each start | `02-network.sh` creates a static IP |
| 12 | Credit draining overnight | VM left running | Auto-shutdown + deallocate habit | `05-auto-shutdown.sh`, `07-lifecycle.sh` |
| 13 | Code fix "not deployed" | Copied a source file, but the code is compiled into the image | Rebuild the image after code changes | Doc 06 update table; `SERVICES="web worker" ./ops/deploy.sh` |
| 14 | Unsure whether a redeploy would wipe data | Unclear what lives in the folder vs in volumes | Keep state in named volumes; the release folder is disposable | `install-release.sh` replaces the folder, keeps `.env`, never touches volumes |
| 15 | Harmless `SCHILY.fflags` warnings scared people | Windows `tar` metadata | Document harmless noise; filter it | `install-release.sh` filters it |

## Mapping the target architecture to the VM

The target design and the free-trial VM had the **same container split**; only *where* each part ran was different. That is the main architectural takeaway: split the app into proxy / web / worker / queue / database early, even on a single VM, and moving to managed services later is a configuration change rather than a rewrite.

| Target component | On the VM (demo) | Status |
|------------------|------------------|--------|
| Reverse proxy :443, long timeout | Caddy :8080, 120 s | Same role, HTTP only |
| App + worker containers | Same | Same |
| Queue (internal, password) | Redis container, no host port | Same |
| PostgreSQL Flexible Server, private | Postgres container + volume | Emulated |
| Blob Storage via private endpoint | Docker volume | Emulated |
| Managed AI service via private endpoint | Public AI API with a key | Emulated |
| Key Vault + managed identity | `.env` on the VM disk | Pending |
| Bastion (no public SSH) | SSH from an allow-listed IP | Pending |
| NSG outbound lock-down, Monitor, flow logs | Default outbound; `docker logs` | Pending |

[architecture.md §5](architecture.md#5-this-vm-vs-a-production-managed-services-target) generalises this table for any app and points to the POC that covers each pending item.
