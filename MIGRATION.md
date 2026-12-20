# Migration record: devops-cloud-labs

Created on 2026-12-07 by consolidating 25 GitHub repositories into 7. After review, the owner deleted the old GitHub repositories the same day; full mirror backups of all of them are in `C:\Sunil\my_github-consolidation\backup\mirrors\`. The old local folders in `C:\Sunil\my_github` were not modified.

## Where everything came from

| Old repository | New folder |
|---|---|
| `github.com/Sunil994923/devops-learning-series` | [`devops-learning-series/`](devops-learning-series/) |
| `github.com/Sunil994923/azure-learning-series` | [`azure-learning-series/`](azure-learning-series/) |
| `github.com/Sunil994923/docker-hands-on-poc` | `archive/standalone-repos/docker-hands-on-poc/` (removed, see history) |
| `github.com/Sunil994923/devops-hands-on-poc` | `archive/standalone-repos/devops-hands-on-poc/` (removed, see history) |
| `github.com/Sunil994923/jenkins-github-integration-poc` | `archive/standalone-repos/jenkins-github-integration-poc/` (removed, see history) |
| `github.com/Sunil994923/end-to-end-cicd-pipeline-poc` | `archive/standalone-repos/end-to-end-cicd-pipeline-poc/` (removed, see history) |

## How it was migrated

1. Full mirror backup of every source (`git clone --mirror`) in `C:\Sunil\my_github-consolidation\backup\mirrors\`.
2. Each source's default branch was rewritten with `git filter-repo --to-subdirectory-filter <folder>` (tags prefixed with the source name) and merged with `--allow-unrelated-histories`. Every commit keeps its original author, date and message.
3. Nothing inside an imported folder was edited during the import. New files were added only at the root (README, this file, CI workflows, history exports). One later commit changed links only (see *Changes after import*).

## Verification

Each source file is compared by git blob id (identical id = byte-identical content) and file mode; each source commit by author, date and subject. Files are compared as they were right after the import (commit `2013f7d^`), before the link fix.

| Source | Subfolder | Files at source | Identical in target | Missing / changed | Commits at source | Found in target |
|---|---|---|---|---|---|---|
| devops-learning-series | `devops-learning-series/` at `2013f7d^` | 324 | 324 | 0 | 8 | 8 |
| azure-learning-series | `azure-learning-series/` at `2013f7d^` | 210 | 210 | 0 | 4 | 4 |
| docker-hands-on-poc | `archive/standalone-repos/docker-hands-on-poc/` at `2013f7d^` | 30 | 30 | 0 | 2 | 2 |
| devops-hands-on-poc | `archive/standalone-repos/devops-hands-on-poc/` at `2013f7d^` | 63 | 63 | 0 | 2 | 2 |
| jenkins-github-integration-poc | `archive/standalone-repos/jenkins-github-integration-poc/` at `2013f7d^` | 44 | 44 | 0 | 4 | 4 |
| end-to-end-cicd-pipeline-poc | `archive/standalone-repos/end-to-end-cicd-pipeline-poc/` at `2013f7d^` | 40 | 40 | 0 | 3 | 3 |

**Result: PASS**

## Changes after import

Commit `2013f7d` (*docs: point links at the consolidated repositories*) rewrote links to the deleted repositories so they point at their new folders: URLs and CI badges, clone commands with the `cd`/`cp` lines after them, and repository paths that depend on the repository root (Jenkins Script Path, PDF generator base URLs, Action `uses:` path). No other content changed. Files touched (35):

- `azure-learning-series/01-azure-vm-poc/docs/00-requirements.md`
- `azure-learning-series/01-azure-vm-poc/docs/04-os-and-ssh.md`
- `azure-learning-series/README.md`
- `azure-learning-series/docs/00-Start-Here.md`
- `azure-learning-series/docs/guides/POC-1-Guide-Azure-VM.md`
- `azure-learning-series/docs/runbooks/POC-1-Runbook-Azure-VM.md`
- `devops-learning-series/03-jenkins-poc/docs/01-installation-and-setup.md`
- `devops-learning-series/03-jenkins-poc/docs/04-github-credentials.md`
- `devops-learning-series/03-jenkins-poc/docs/06-pull-request-builds.md`
- `devops-learning-series/04-cicd-poc/README.md`
- `devops-learning-series/04-cicd-poc/docs/02-setup.md`
- `devops-learning-series/README.md`
- `devops-learning-series/docs/00-Complete-Implementation-Guide.md`
- `devops-learning-series/docs/00-Start-Here.md`
- `devops-learning-series/docs/README.md`
- `devops-learning-series/docs/guides/POC-1-Guide-Docker.md`
- `devops-learning-series/docs/guides/POC-2-Guide-DevOps.md`
- `devops-learning-series/docs/guides/POC-3-Guide-Jenkins.md`
- `devops-learning-series/docs/guides/POC-4-Guide-CICD.md`
- `devops-learning-series/docs/modules/03-jenkins/01-installation-and-setup.md`
- `devops-learning-series/docs/modules/03-jenkins/04-github-credentials.md`
- `devops-learning-series/docs/modules/03-jenkins/06-pull-request-builds.md`
- `devops-learning-series/docs/modules/04-cicd/02-setup.md`
- `devops-learning-series/docs/runbooks/POC-1-Runbook-Docker.md`
- `devops-learning-series/docs/runbooks/POC-2-Runbook-DevOps.md`
- `devops-learning-series/docs/runbooks/POC-3-Runbook-Jenkins.md`
- `devops-learning-series/docs/runbooks/POC-4-Runbook-CICD.md`
- `devops-learning-series/tools/link_check.py`
- `devops-learning-series/tools/pdf-generator/export_md.py`
- `devops-learning-series/tools/pdf-generator/g0_start_here.py`
- `devops-learning-series/tools/pdf-generator/g_complete.py`
- `devops-learning-series/tools/pdf-generator/guide_render.py`
- `devops-learning-series/tools/pdf-generator/nav_config.py`
- `devops-learning-series/tools/pdf-generator/r3_jenkins.py`
- `devops-learning-series/tools/pdf-generator/r4_cicd.py`

## Notes

- The four `archive/standalone-repos/*` sources were **local clones only**: their GitHub repositories had already been deleted. Each held 3 files found nowhere in the monorepo's history (its README and two PDF guides/runbooks), so they were imported with full history from the local clones.
- `devops-learning-series/02-devops-poc/.github/workflows/ci.yml` and `04-cicd-poc/.github/workflows/publish-dockerhub.yml` are lab material (they never ran in the old monorepo either) and stay where they are.
- Azure CI: the gitleaks secret scan now scans only the `azure-learning-series/` history, using that folder's `.gitleaks.toml`.

## After your review

- [x] Links and CI badges point at the consolidated repositories (link-fix commit, see *Changes after import*). Clone commands and the `cd`/`cp` lines after them, the Jenkins Script Path for whole-repository checkouts (now `devops-learning-series/0N-…/Jenkinsfile`) and the PDF generator's base URLs were updated too.
- [x] Old GitHub repositories deleted (2026-12-07).
- [ ] Remove or archive the old local folders in `C:\Sunil\my_github`.

## December 2026: archive removed

`archive/standalone-repos/` (the four original single-POC repositories) was removed from the working tree to keep the repository focused. Nothing was rewritten: every archived file is still in the commit history before this change.
