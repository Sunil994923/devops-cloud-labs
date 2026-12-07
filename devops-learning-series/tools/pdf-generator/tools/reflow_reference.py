"""One-off: shorten long lines / remove emoji in the reference solution so code fits the PDF."""
import io
import os

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "reference-solution")


def sub(rel, old, new):
    p = os.path.join(ROOT, rel)
    s = io.open(p, encoding="utf-8").read()
    if old not in s:
        print("SKIP (already applied?)", rel, old.strip()[:50])
        return
    io.open(p, "w", encoding="utf-8", newline="\n").write(s.replace(old, new, 1))


HC5 = """  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5000/health').status==200 else 1)\""""
HC5N = """  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:5000/health', timeout=2)\""""
for p in ["01-docker-poc/app/Dockerfile", "01-docker-poc/app/Dockerfile.multistage",
          "02-devops-poc/app/Dockerfile", "03-jenkins-poc/app/Dockerfile"]:
    sub(p, HC5, HC5N)

sub("04-cicd-poc/app/Dockerfile",
    """  CMD ["python", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health').status==200 else 1)"]""",
    """  CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/health', timeout=2)"]""")

sub("02-devops-poc/infra/terraform/main.tf",
    """    test     = ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health')"]""",
    """    test = ["CMD", "python", "-c",
    "import urllib.request as u; u.urlopen('http://127.0.0.1:5000/health', timeout=2)"]""")

sub("03-jenkins-poc/docker-compose.yml",
    """    command: ["npx", "--yes", "smee-client@2", "--url", "${SMEE_URL:-}", "--target", "http://jenkins:8080/github-webhook/"]""",
    """    command:
      - npx
      - --yes
      - smee-client@2
      - --url
      - ${SMEE_URL:-}
      - --target
      - http://jenkins:8080/github-webhook/""")

sub("03-jenkins-poc/jenkins/Dockerfile",
    """ && curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc \\
 && chmod a+r /etc/apt/keyrings/docker.asc \\
 && echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \\
      > /etc/apt/sources.list.d/docker.list \\""",
    """ && DOCKER_APT=https://download.docker.com/linux/debian \\
 && curl -fsSL "${DOCKER_APT}/gpg" -o /etc/apt/keyrings/docker.asc \\
 && chmod a+r /etc/apt/keyrings/docker.asc \\
 && ARCH="$(dpkg --print-architecture)" \\
 && CODENAME="$(. /etc/os-release && echo "$VERSION_CODENAME")" \\
 && echo "deb [arch=${ARCH} signed-by=/etc/apt/keyrings/docker.asc] ${DOCKER_APT} ${CODENAME} stable" \\
      > /etc/apt/sources.list.d/docker.list \\""")

sub("03-jenkins-poc/Jenkinsfile",
    """            echo "✅ ${currentBranch()} build #${env.BUILD_NUMBER} succeeded (image ${APP_NAME}:${env.IMAGE_TAG})\"""",
    """            echo "[SUCCESS] ${currentBranch()} build #${env.BUILD_NUMBER} (image ${APP_NAME}:${env.IMAGE_TAG})\"""")
sub("03-jenkins-poc/Jenkinsfile",
    """            echo "❌ ${currentBranch()} build #${env.BUILD_NUMBER} failed - open 'Console Output' and find the first red stage\"""",
    """            echo "[FAILED] ${currentBranch()} build #${env.BUILD_NUMBER} - find the first red stage in the log\"""")

sub("03-jenkins-poc/pipelines/05-credentials.groovy",
    """                sh 'curl -s -o /dev/null -w "GitHub API: HTTP %{http_code}\\\\n" -H "Authorization: Bearer $GITHUB_PSW" https://api.github.com/user'""",
    """                sh '''
                    curl -s -o /dev/null -w "GitHub API: HTTP %{http_code}\\\\n" \\\\
                      -H "Authorization: Bearer $GITHUB_PSW" https://api.github.com/user
                '''""")

sub("03-jenkins-poc/pipelines/06-manual-approval.groovy",
    """                          parameters: [string(name: 'REASON', defaultValue: 'Release 1.0', description: 'Change reason')]""",
    """                          parameters: [string(name: 'REASON', defaultValue: 'Release 1.0',
                                              description: 'Change reason')]""")

sub("04-cicd-poc/.github/workflows/publish-dockerhub.yml",
    """            echo "::error::Add DOCKERHUB_USERNAME and DOCKERHUB_TOKEN under Settings -> Secrets and variables -> Actions\"""",
    """            echo "::error::Add the DOCKERHUB_USERNAME and DOCKERHUB_TOKEN repository secrets\"""")

J = "04-cicd-poc/Jenkinsfile"
for old, new in [
    ("""    echo "⚠️  Deployment of ${env.IMAGE_REPO}:${env.IMAGE_TAG} failed - starting automatic rollback (${env.DEPLOY_TARGET})\"""",
     """    echo "[WARNING] Deployment of ${env.IMAGE_REPO}:${env.IMAGE_TAG} failed"
    echo "[WARNING] Starting automatic rollback (${env.DEPLOY_TARGET})\""""),
    ("""               description: 'docker = container on the local Docker host (:8000); kubernetes = local cluster (:30090)')""",
     """               description: 'docker = local Docker host (:8000); kubernetes = local cluster (:30090)')"""),
    ("""               description: 'Manual rollback: redeploy an existing tag from the registry and skip the build (e.g. 1.0.0-7-a1b2c3d)')""",
     """               description: 'Manual rollback: redeploy an existing tag, skip the build (e.g. 1.0.0-7-a1b2c3d)')"""),
    ("""                    currentBuild.description = "${env.IMAGE_TAG} → ${env.DEPLOY_TARGET}" +
                        (params.SIMULATE_BAD_RELEASE ? ' (bad release)' : '') + (isRollbackRun() ? ' (manual rollback)' : '')""",
     """                    currentBuild.description = "${env.IMAGE_TAG} -> ${env.DEPLOY_TARGET}" +
                        (params.SIMULATE_BAD_RELEASE ? ' (bad release)' : '') +
                        (isRollbackRun() ? ' (manual rollback)' : '')"""),
    ("""                echo "Branch ${currentBranch()} | target ${env.DEPLOY_TARGET} | registry ${env.REGISTRY} | tag ${env.IMAGE_TAG}\"""",
     """                echo "Branch ${currentBranch()} | target ${env.DEPLOY_TARGET} | registry ${env.REGISTRY}"
                echo "Image tag ${env.IMAGE_TAG}\""""),
    ("""                            sh '. .venv/bin/activate && mkdir -p reports && flake8 --output-file=reports/flake8.txt --tee .'""",
     """                            sh '''
                                . .venv/bin/activate
                                mkdir -p reports
                                flake8 --output-file=reports/flake8.txt --tee .
                            '''"""),
    ("""                        always { recordIssues(enabledForFailure: true, tools: [flake8(pattern: 'app/reports/flake8.txt')]) }""",
     """                        always {
                            recordIssues(enabledForFailure: true,
                                         tools: [flake8(pattern: 'app/reports/flake8.txt')])
                        }"""),
    ("""                        sh 'for f in k8s/*.yaml; do echo "---"; cat "$f"; done | docker run --rm -i ghcr.io/yannh/kubeconform:v0.6.7 -strict -summary -'""",
     """                        sh '''
                            for f in k8s/*.yaml; do echo "---"; cat "$f"; done \\\\
                              | docker run --rm -i ghcr.io/yannh/kubeconform:v0.6.7 -strict -summary -
                        '''"""),
    ("""                                                              usernameVariable: 'REG_USER', passwordVariable: 'REG_PASS')]) {""",
     """                                                              usernameVariable: 'REG_USER',
                                                              passwordVariable: 'REG_PASS')]) {"""),
    ("""                                    kubectl port-forward -n cicd-demo svc/cicd-demo-app ${K8S_FORWARD_PORT}:80 > port-forward.log 2>&1 &""",
     """                                    kubectl port-forward -n cicd-demo svc/cicd-demo-app \\\\
                                      ${K8S_FORWARD_PORT}:80 > port-forward.log 2>&1 &"""),
    ("""                    echo "✅ Deployed ${env.IMAGE_REPO}:${env.IMAGE_TAG} to ${env.DEPLOY_TARGET} and verified it.\"""",
     """                    echo "[SUCCESS] Deployed ${env.IMAGE_REPO}:${env.IMAGE_TAG} to ${env.DEPLOY_TARGET}, verified.\""""),
    ("""                    echo "✅ ${currentBranch()}: build, tests and quality gates passed (no deployment for this branch/PR).\"""",
     """                    echo "[SUCCESS] ${currentBranch()}: build, tests and quality gates passed (no deployment).\""""),
    ("""                    echo "❌ Release ${env.IMAGE_TAG} FAILED verification and was ROLLED BACK. The previous version is serving traffic.\"""",
     """                    echo "[FAILED] Release ${env.IMAGE_TAG} failed verification and was ROLLED BACK."
                    echo "[FAILED] The previous version is serving traffic.\""""),
    ("""                    echo "❌ Release ${env.IMAGE_TAG} failed and rollback status is '${env.ROLLED_BACK}' - manual action required!\"""",
     """                    echo "[FAILED] Release ${env.IMAGE_TAG} failed; rollback status '${env.ROLLED_BACK}'."
                    echo "[FAILED] Manual action required!\""""),
    ("""                    echo "❌ Pipeline failed before deployment - the running application was NOT changed.\"""",
     """                    echo "[FAILED] Pipeline failed before deployment - the running app was NOT changed.\""""),
]:
    sub(J, old, new)

H = "04-cicd-poc/scripts/health_check.sh"
sub(H, """  if [[ "$code" == "$expected" ]]; then echo "    PASS ${path} -> ${code}"; else echo "    FAIL ${path} -> ${code} (expected ${expected})"; fail=1; fi""",
    """  if [[ "$code" == "$expected" ]]; then
    echo "    PASS ${path} -> ${code}"
  else
    echo "    FAIL ${path} -> ${code} (expected ${expected})"; fail=1
  fi""")
sub(H, """  running="$(curl -s -m 5 "${BASE_URL}/" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("version",""))' 2>/dev/null || true)\"""",
    """  running="$(curl -s -m 5 "${BASE_URL}/" \\
    | python3 -c 'import json,sys; print(json.load(sys.stdin).get("version",""))' 2>/dev/null || true)\"""")
print("done")
