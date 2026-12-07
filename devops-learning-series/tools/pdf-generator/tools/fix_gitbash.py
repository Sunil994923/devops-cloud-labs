"""Applies the Git Bash fixes found while capturing the runbooks to the four guides."""
import io
import os

os.chdir(os.path.join(os.path.dirname(__file__), ".."))


def sub(p, old, new):
    s = io.open(p, encoding="utf-8").read()
    assert old in s, (p, old[:70])
    io.open(p, "w", encoding="utf-8", newline="\n").write(s.replace(old, new, 1))


MSYS_NOTE = ('WARN("**Git Bash path conversion:** Git Bash rewrites arguments that start with `/` into Windows "\n'
             '         "paths (`/data` becomes `C:/Program Files/Git/data`), which breaks commands such as "\n'
             '         "`docker exec web cat /tmp/x`. Run `export MSYS_NO_PATHCONV=1` in every new Git Bash window "\n'
             '         "(or add that line to `~/.bashrc`), and use `$(pwd -W)` instead of `$PWD` in volume mounts."),')

# ---- POC 1
g1 = "g1_docker.py"
sub(g1, '''    CODE("""mkdir -p /c/Sunil/devops-labs/01-docker-poc
cd /c/Sunil/devops-labs/01-docker-poc
mkdir -p app/tests compose/nginx scripts""", "Git Bash"),''',
    '''    CODE("""export MSYS_NO_PATHCONV=1        # see WATCH OUT below
mkdir -p /c/Sunil/devops-labs/01-docker-poc
cd /c/Sunil/devops-labs/01-docker-poc
mkdir -p app/tests compose/nginx scripts""", "Git Bash"),
    ''' + MSYS_NOTE)
sub(g1, '''    CODE("""REPOSITORY   TAG     SIZE
docker-poc   1.0     191MB
docker-poc   basic   1.63GB""", "expected output (sizes measured while writing this guide)"),''',
    '''    CODE("""IMAGE              ID             DISK USAGE   CONTENT SIZE
docker-poc:1.0     efd540660201        191MB         46.2MB
docker-poc:basic   622dd6a80bd7       1.63GB          420MB""",
         "expected output (Docker 29; older versions show a single SIZE column)"),''')
sub(g1, "docker exec web kill 1               # simulate a crash of PID 1",
    "docker exec web sh -c 'kill 1'      # simulate a crash of PID 1 (kill is a shell built-in)")
sub(g1, '''docker run -d --name web -p 5000:5000 -v "$PWD/app:/app" docker-poc:1.0 \\\\''',
    '''docker run -d --name web -p 5000:5000 -v "$(pwd -W)/app:/app" docker-poc:1.0 \\\\''')
sub(g1, '''docker run --rm -v notes:/data -v "$PWD/lab-data:/backup" alpine:3.20 tar czf /backup/notes.tgz -C /data .''',
    '''docker run --rm -v notes:/data -v "$(pwd -W)/lab-data:/backup" alpine:3.20 tar czf /backup/notes.tgz -C /data .''')
sub(g1, '''    WARN("If Git Bash rewrites `/app` into a Windows path, prefix the command with `MSYS_NO_PATHCONV=1`."),''',
    '''    WARN("If a path inside the container turns into `C:/Program Files/Git/...`, you forgot "
         "`export MSYS_NO_PATHCONV=1` in this Git Bash window (section 3.4)."),''')
sub(g1, '''"Prefix the command with `MSYS_NO_PATHCONV=1`"]],''',
    '''"`export MSYS_NO_PATHCONV=1` (section 3.4)"],
       ["`exec: \\"kill\\": executable file not found`", "Slim images have no `kill` binary",
        "`docker exec web sh -c 'kill 1'`"]],''')

# ---- POC 2
g2 = "g2_devops.py"
sub(g2, '''    CODE("""mkdir -p /c/Sunil/devops-labs/git-server                        # your local "GitHub"''',
    '''    CODE("""export MSYS_NO_PATHCONV=1                                       # see WATCH OUT below
mkdir -p /c/Sunil/devops-labs/git-server                        # your local "GitHub"''')
sub(g2, '''  k8s/base k8s/overlays/dev k8s/overlays/qa k8s/overlays/prod .github/workflows""", "Git Bash"),''',
    '''  k8s/base k8s/overlays/dev k8s/overlays/qa k8s/overlays/prod .github/workflows""", "Git Bash"),
    ''' + MSYS_NOTE)

# ---- POC 3
g3 = "g3_jenkins.py"
sub(g3, '''    CODE("""mkdir -p /c/Sunil/devops-labs/git-server
mkdir -p /c/Sunil/devops-labs/03-jenkins-poc''',
    '''    CODE("""export MSYS_NO_PATHCONV=1           # see WATCH OUT below
mkdir -p /c/Sunil/devops-labs/git-server
mkdir -p /c/Sunil/devops-labs/03-jenkins-poc''')
sub(g3, '''mkdir -p jenkins/agent app/tests pipelines scripts""", "Git Bash"),''',
    '''mkdir -p jenkins/agent app/tests pipelines scripts""", "Git Bash"),
    ''' + MSYS_NOTE)
sub(g3, '''-v "$PWD:/backup" alpine''', '''-v "$(pwd -W):/backup" alpine''')

# ---- POC 4
g4 = "g4_cicd.py"
sub(g4, '''    CODE("""mkdir -p /c/Sunil/devops-labs/04-cicd-poc
cd /c/Sunil/devops-labs/04-cicd-poc''',
    '''    CODE("""export MSYS_NO_PATHCONV=1           # Git Bash: keep /paths unchanged (see POC 1, 3.4)
mkdir -p /c/Sunil/devops-labs/04-cicd-poc
cd /c/Sunil/devops-labs/04-cicd-poc''')
print("fixed")
