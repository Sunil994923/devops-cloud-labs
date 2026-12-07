# Module 01 – Jenkins Installation & Initial Configuration

**Level:** Beginner · **Time:** ~30 min

## Learning objectives
- Run Jenkins in Docker with persistent storage and pre-installed plugins.
- Complete the setup wizard and secure the instance.
- Know where Jenkins keeps its data and how to back it up.

---

## 1. What is Jenkins?
An open-source **automation server** (Java) that runs **jobs** – most commonly CI/CD pipelines that build, test and deploy code whenever it changes. Its strength is its ecosystem of ~2,000 plugins (Git, GitHub, Docker, Kubernetes, Slack…).

## 2. Why run it in Docker?
| Bare-metal install | Docker (this repo) |
|---|---|
| Install Java, Jenkins, Python, Docker CLI manually | One `docker compose up` |
| Plugins clicked in the UI – hard to reproduce | Plugins listed in [`jenkins/plugins.txt`](../../../03-jenkins-poc/jenkins/plugins.txt), baked into the image |
| Upgrades are risky | Change the image tag, keep the `jenkins_home` volume |

## 3. How it works – what the setup contains
```mermaid
flowchart LR
    B["Browser :8080"] --> J["jenkins container<br/>(controller)<br/>Java 21 + Jenkins LTS<br/>Python · Docker CLI · kubectl"]
    J --- V[("volume jenkins_home<br/>jobs, builds, plugins,<br/>credentials, config")]
    J -- "/var/run/docker.sock" --> D["Host Docker daemon<br/>builds & runs app images"]
```
- **`jenkins_home` volume** – everything Jenkins knows lives here. Delete the container → nothing lost. Delete the volume → fresh Jenkins.
- **Docker socket mount ("Docker-outside-of-Docker")** – the `docker` CLI inside Jenkins talks to your host daemon, so images built by pipelines appear in your normal `docker images`. ⚠️ Anyone who can run a pipeline effectively has root on the host → acceptable for a personal lab, not for shared Jenkins (use dedicated agents, Kaniko/BuildKit, or Docker-in-Docker there).
- **`group_add: DOCKER_GID`** lets the unprivileged `jenkins` user use the socket without running Jenkins as root.

---

## 4. Hands-on

### Step 1 – Configure and start
```bash
git clone https://github.com/Sunil994923/devops-cloud-labs.git
cp -r devops-cloud-labs/devops-learning-series/03-jenkins-poc /c/Sunil/devops-labs/
cd /c/Sunil/devops-labs/03-jenkins-poc
cp .env.example .env              # Linux hosts: set DOCKER_GID=$(stat -c %g /var/run/docker.sock)
docker compose up -d --build      # first build ~3-5 min (downloads Jenkins + plugins)
docker compose logs -f jenkins    # wait for "Jenkins is fully up and running" (Ctrl+C)
```

### Step 2 – Unlock Jenkins
```bash
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```
Open http://localhost:8080 and paste the password.

### Step 3 – Setup wizard
1. **Customize Jenkins** → choose **"Select plugins to install"** → click **None** → **Install** (the plugins we need are already baked into the image).
   *(Choosing "Install suggested plugins" also works; it just adds more plugins.)*
2. **Create First Admin User** – e.g. `admin` + a strong password (stored hashed in `jenkins_home`).
3. **Instance Configuration** – Jenkins URL: `http://localhost:8080/` → **Save and Finish** → **Start using Jenkins**.

### Step 4 – Verify the installation
- **Manage Jenkins → Plugins → Installed plugins**: `Git`, `GitHub`, `GitHub Branch Source`, `Pipeline`, `JUnit`, `Credentials Binding` are present.
- **Manage Jenkins → System Information**: Java 21.
- Tools inside the controller:
```bash
docker compose exec jenkins sh -c "python3 --version && docker version --format '{{.Server.Version}}' && kubectl version --client"
```
**Expected:** Python 3.x, the host's Docker server version (proves the socket works), and kubectl's client version.

### Step 5 – Basic security settings (Manage Jenkins → Security)
| Setting | Recommended for this lab |
|---|---|
| Security Realm | Jenkins' own user database (set by the wizard) |
| Authorization | "Logged-in users can do anything" (default) – or **Matrix-based** (plugin installed) to practise roles |
| Agents → TCP port for inbound agents | **Disable** (our agent uses WebSocket over port 8080) |
| CSRF protection | Enabled (default) |

**Built-in node executors:** Manage Jenkins → Nodes → Built-In Node → Configure → *Number of executors* = 2. (Production best practice is 0 executors on the controller and all builds on agents – see Module 03.)

### Step 6 – Backup & restore (know this for interviews)
```bash
# backup
docker run --rm -v jenkins-lab_jenkins_home:/data -v "$PWD:/backup" alpine \
  tar czf /backup/jenkins-backup.tar.gz -C /data .
# restore into a fresh volume
docker compose down
docker volume rm jenkins-lab_jenkins_home
docker volume create jenkins-lab_jenkins_home
docker run --rm -v jenkins-lab_jenkins_home:/data -v "$PWD:/backup" alpine \
  tar xzf /backup/jenkins-backup.tar.gz -C /data
docker compose up -d
```
(`*.tar.gz` is git-ignored – backups contain encrypted credentials and must never be committed.)

### Stop / start / reset
```bash
docker compose stop            # stop, keep everything
docker compose start
docker compose down            # remove container, keep jenkins_home
docker compose down -v         # ⚠️ wipe Jenkins completely
```

## 5. Common errors
| Problem | Fix |
|---|---|
| Page shows "Please wait while Jenkins is getting ready" for minutes | First start unpacks plugins; check `docker compose logs jenkins` |
| `Bind for 0.0.0.0:8080 failed` | Set `JENKINS_PORT=8090` in `.env`, open http://localhost:8090 |
| `permission denied while trying to connect to the Docker daemon socket` in builds | Wrong `DOCKER_GID`; Linux: `stat -c %g /var/run/docker.sock` → put into `.env` → `docker compose up -d` |
| Forgot the admin password | `docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword` only works before the wizard; otherwise reset via `docker compose down -v` (lab) |
| Plugin install fails during image build | Network/proxy issue or a plugin requires a newer Jenkins – rebuild later, or pin `jenkins/jenkins:<version>-lts-jdk21` |

➡️ Next: [Module 02 – Architecture & Components](02-architecture-and-components.md)
