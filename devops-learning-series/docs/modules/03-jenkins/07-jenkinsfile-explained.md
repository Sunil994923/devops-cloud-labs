# Module 07 – Jenkinsfile Implementation, Line by Line

**Level:** Intermediate · **Time:** ~30 min · **File:** [`Jenkinsfile`](../../../03-jenkins-poc/Jenkinsfile)

## 1. What is a Jenkinsfile and why keep it in Git?
A text file (Groovy DSL) that defines the pipeline, stored **next to the code it builds**. "Pipeline as code" means: versioned, reviewed in PRs, different per branch, recoverable if Jenkins is lost, and identical for everyone.

## 2. Structure of the Declarative Pipeline used here
```mermaid
flowchart LR
    C[Checkout] --> S[Setup Python] --> L[Lint] --> T["Unit Tests<br/>+ junit report"] --> B[Build Image] --> D{"main &<br/>not a PR?"}
    D -- yes --> DEP[Deploy] --> V[Verify]
    D -- no --> END((done))
    V --> END
```

## 3. Line-by-line
| Code | Explanation |
|---|---|
| `def currentBranch() {...}` | Helper outside `pipeline {}`. Multibranch sets `BRANCH_NAME`; a plain Pipeline job has only `GIT_BRANCH` (`origin/main`) |
| `def isDeployable()` | `main` **and** not a pull request (`CHANGE_ID` empty) |
| `agent any` | Run on any free executor. Use `agent { label 'python' }` to pin to an agent |
| `options { skipDefaultCheckout() }` | Declarative normally clones automatically; we do it explicitly to capture git info |
| `timestamps()` | Timestamps in the console log (timestamper plugin) |
| `timeout(time: 20, unit: 'MINUTES')` | Aborts hung builds – protects executors |
| `buildDiscarder(logRotator(numToKeepStr: '20'))` | Keeps disk usage under control |
| `disableConcurrentBuilds()` | Two pushes in a row don't deploy over each other |
| `environment { APP_NAME = ... }` | Variables for every stage (`$APP_NAME` in shell, `${env.APP_NAME}` in Groovy) |
| `def scmVars = checkout scm` | Clones the exact commit that triggered the build (`scm` = job's SCM config); returns `GIT_COMMIT`, `GIT_BRANCH` |
| `env.IMAGE_TAG = "${BUILD_NUMBER}-${GIT_SHORT}"` | Unique, traceable image tag: build #12 of commit a1b2c3d → `12-a1b2c3d` |
| `dir('app') { ... }` | Run steps inside a sub-folder |
| `python3 -m venv .venv` | Isolated dependencies per build (no global `pip install` on the build machine) |
| `sh '''...'''` | Multi-line shell; a non-zero exit code **fails the stage and the build** |
| `pytest --junitxml=reports/junit.xml` | Machine-readable test results |
| `post { always { junit '...' } }` | Publish test results even if tests failed → *Test Result* page and trend chart |
| `docker build ... app` | The CLI in Jenkins streams the `app/` folder to the host daemon (build context) |
| `when { expression { isDeployable() } }` | Stage is **skipped** (shown grey) when the condition is false |
| `./scripts/deploy_local.sh` | Deployment logic lives in a script – testable outside Jenkins |
| `./scripts/health_check.sh http://host.docker.internal:5001/health` | Verify the deployment; `host.docker.internal` = the Docker host as seen from the Jenkins container |
| `post { success / failure / always }` | Notifications and cleanup; `cleanWs()` deletes the workspace |

## 4. Groovy quoting rules (common interview trap)
```groovy
sh 'echo $HOME'              // single quotes: the SHELL expands $HOME on the agent  ✅ secrets
sh "echo ${env.BUILD_NUMBER}" // double quotes: GROOVY interpolates before the shell runs
sh "echo \$HOME"             // escaped: shell expands it
```
Rule of thumb: **secrets → single quotes**; values computed in Groovy → double quotes.

## 5. Validate a Jenkinsfile before pushing
- Jenkins UI → any Pipeline job → **Pipeline Syntax → Declarative Directive Generator / Snippet Generator**.
- Command-line linter (uses Jenkins' validator; needs an API token from *your user → Security → API Token*):
```bash
curl -s -u admin:<api-token> -X POST -F "jenkinsfile=<Jenkinsfile" http://localhost:8080/pipeline-model-converter/validate
# Jenkinsfile successfully validated.
```
- **Replay** a build to try a modified Jenkinsfile without committing.

## 6. Scripted equivalent (for comparison)
```groovy
node {
    stage('Checkout') { checkout scm }
    stage('Test') {
        dir('app') { sh 'python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements-dev.txt && pytest' }
    }
    if (env.BRANCH_NAME == 'main') {
        stage('Deploy') { sh './scripts/deploy_local.sh jenkins-demo-app:latest' }
    }
}
```
More flexible (any Groovy), but no built-in validation, `options`, `when` or `post` – teams prefer Declarative.

➡️ Next: [Module 08 – Automated Build, Test & Basic Deployment](08-build-test-deploy.md)
