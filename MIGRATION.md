# Migration record: devops-cloud-labs

Created on 2026-12-07 by consolidating 25 GitHub repositories into 7. The original repositories and local folders were **not modified**; they stay until the owner has reviewed this repository.

## Where everything came from

| Old repository | New folder |
|---|---|
| `github.com/Sunil994923/devops-learning-series` | [`devops-learning-series/`](devops-learning-series/) |
| `github.com/Sunil994923/azure-learning-series` | [`azure-learning-series/`](azure-learning-series/) |
| `github.com/Sunil994923/docker-hands-on-poc` | [`archive/standalone-repos/docker-hands-on-poc/`](archive/standalone-repos/docker-hands-on-poc/) |
| `github.com/Sunil994923/devops-hands-on-poc` | [`archive/standalone-repos/devops-hands-on-poc/`](archive/standalone-repos/devops-hands-on-poc/) |
| `github.com/Sunil994923/jenkins-github-integration-poc` | [`archive/standalone-repos/jenkins-github-integration-poc/`](archive/standalone-repos/jenkins-github-integration-poc/) |
| `github.com/Sunil994923/end-to-end-cicd-pipeline-poc` | [`archive/standalone-repos/end-to-end-cicd-pipeline-poc/`](archive/standalone-repos/end-to-end-cicd-pipeline-poc/) |

## How it was migrated

1. Full mirror backup of every source (`git clone --mirror`) in `C:\Sunil\my_github-consolidation\backup\mirrors\`.
2. Each source's default branch was rewritten with `git filter-repo --to-subdirectory-filter <folder>` (tags prefixed with the source name) and merged with `--allow-unrelated-histories`. Every commit keeps its original author, date and message.
3. Nothing inside an imported folder was edited. New files were added only at the root (README, this file, CI workflows, history exports).

## Verification

Each source file is compared by git blob id (identical id = byte-identical content) and file mode; each source commit by author, date and subject.

| Source | Subfolder | Files at source | Identical in target | Missing / changed | Commits at source | Found in target |
|---|---|---|---|---|---|---|
| devops-learning-series | `devops-learning-series/` | 324 | 324 | 0 | 8 | 8 |
| azure-learning-series | `azure-learning-series/` | 210 | 210 | 0 | 4 | 4 |
| docker-hands-on-poc | `archive/standalone-repos/docker-hands-on-poc/` | 30 | 30 | 0 | 2 | 2 |
| devops-hands-on-poc | `archive/standalone-repos/devops-hands-on-poc/` | 63 | 63 | 0 | 2 | 2 |
| jenkins-github-integration-poc | `archive/standalone-repos/jenkins-github-integration-poc/` | 44 | 44 | 0 | 4 | 4 |
| end-to-end-cicd-pipeline-poc | `archive/standalone-repos/end-to-end-cicd-pipeline-poc/` | 40 | 40 | 0 | 3 | 3 |

**Result: PASS**

## Notes

- The four `archive/standalone-repos/*` sources were **local clones only**: their GitHub repositories had already been deleted. Each held 3 files found nowhere in the monorepo's history (its README and two PDF guides/runbooks), so they were imported with full history from the local clones.
- `devops-learning-series/02-devops-poc/.github/workflows/ci.yml` and `04-cicd-poc/.github/workflows/publish-dockerhub.yml` are lab material (they never ran in the old monorepo either) and stay where they are.
- Azure CI: the gitleaks secret scan now scans only the `azure-learning-series/` history, using that folder's `.gitleaks.toml`.

## After your review

- [ ] Old repo README links (`github.com/Sunil994923/devops-learning-series`, `.../azure-learning-series`) still point to the old repositories.
- [ ] Delete (or archive) the old repositories and local folders listed above.
