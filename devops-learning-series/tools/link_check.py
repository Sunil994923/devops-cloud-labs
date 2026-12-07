"""Link-check READMEs and required Markdown docs in the monorepo."""
import re
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
GH = "https://github.com/Sunil994923/devops-cloud-labs"
SUB = "/main/devops-learning-series/"  # this series is a folder of devops-cloud-labs
checked = []
failed = []
md_link = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")

REQUIRED_MD = [
    "docs/00-Start-Here.md",
    "docs/00-Complete-Implementation-Guide.md",
    "docs/guides/POC-1-Guide-Docker.md",
    "docs/guides/POC-2-Guide-DevOps.md",
    "docs/guides/POC-3-Guide-Jenkins.md",
    "docs/guides/POC-4-Guide-CICD.md",
    "docs/runbooks/POC-1-Runbook-Docker.md",
    "docs/runbooks/POC-2-Runbook-DevOps.md",
    "docs/runbooks/POC-3-Runbook-Jenkins.md",
    "docs/runbooks/POC-4-Runbook-CICD.md",
]


def main():
    for md in ROOT.rglob("README.md"):
        text = md.read_text(encoding="utf-8")
        for _label, href in md_link.findall(text):
            if href.startswith("http"):
                if href.startswith(GH) and SUB in href:
                    path = href.split(SUB, 1)[-1].split("#")[0]
                    local = ROOT / unquote(path)
                    ok = local.exists()
                    checked.append(("gh", href, ok))
                    if not ok:
                        failed.append(("gh path missing", href))
                else:
                    checked.append(("ext", href, True))
            elif href.startswith("#"):
                checked.append(("anchor", href, True))
            else:
                target = (md.parent / href.split("#")[0]).resolve()
                ok = target.exists()
                checked.append(("md", href, ok))
                if not ok:
                    failed.append(("md link", f"{md.relative_to(ROOT)} -> {href}"))

    print(f"Checked: {len(checked)}")
    print(f"Failures: {len(failed)}")
    for kind, detail in failed[:50]:
        print(f" FAIL {kind}: {detail}")
    for r in REQUIRED_MD:
        p = ROOT / r
        print(("OK" if p.exists() else "MISS"), r, p.stat().st_size if p.exists() else "")
        if not p.exists():
            failed.append(("missing required md", r))
    leftover = list((ROOT / "docs").rglob("*.pdf"))
    if leftover:
        for p in leftover:
            failed.append(("pdf still present", str(p.relative_to(ROOT))))
            print(" FAIL pdf still present:", p.relative_to(ROOT))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
