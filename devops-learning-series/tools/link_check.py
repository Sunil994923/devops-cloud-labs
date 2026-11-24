"""Link-check READMEs and PDFs in the monorepo."""
import re
from pathlib import Path
from urllib.parse import unquote
from pypdf import PdfReader

ROOT = Path(r"C:\Sunil\my_github\devops-learning-series")
GH = "https://github.com/Sunil994923/devops-learning-series"
checked = []
failed = []
md_link = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def main():
    for md in ROOT.rglob("README.md"):
        text = md.read_text(encoding="utf-8")
        for _label, href in md_link.findall(text):
            if href.startswith("http"):
                if href.startswith(GH) and "/main/" in href:
                    path = href.split("/main/", 1)[-1].split("#")[0]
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

    for pdf in (ROOT / "docs").rglob("*.pdf"):
        reader = PdfReader(str(pdf))
        if not reader.outline:
            failed.append(("no bookmarks", str(pdf.relative_to(ROOT))))
        else:
            checked.append(("bookmarks", pdf.name, True))
        for page in reader.pages:
            annots = page.get("/Annots")
            if not annots:
                continue
            for annot in annots:
                obj = annot.get_object()
                a = obj.get("/A")
                if not a:
                    continue
                uri = a.get("/URI")
                if not uri:
                    continue
                uri = str(uri)
                if uri.startswith("http"):
                    checked.append(("pdf-http", uri, True))
                    if uri.startswith(GH + "/blob/main/") or uri.startswith(GH + "/tree/main/"):
                        rel = unquote(uri.split("/main/", 1)[1].split("#")[0])
                        ok = (ROOT / rel).exists()
                        checked.append(("pdf-gh", rel, ok))
                        if not ok:
                            failed.append(("pdf gh missing", f"{pdf.name}: {rel}"))
                elif uri.startswith("file:"):
                    rel = uri[5:]
                    target = (pdf.parent / rel).resolve()
                    ok = target.exists()
                    checked.append(("pdf-file", rel, ok))
                    if not ok:
                        failed.append(("pdf file missing", f"{pdf.name}: {rel}"))
                elif uri.startswith("#"):
                    checked.append(("pdf-internal", uri, True))

    print(f"Checked: {len(checked)}")
    print(f"Failures: {len(failed)}")
    for kind, detail in failed[:50]:
        print(f" FAIL {kind}: {detail}")
    req = [
        "docs/00-Start-Here.pdf",
        "docs/guides/POC-1-Guide-Docker.pdf",
        "docs/guides/POC-2-Guide-DevOps.pdf",
        "docs/guides/POC-3-Guide-Jenkins.pdf",
        "docs/guides/POC-4-Guide-CICD.pdf",
        "docs/runbooks/POC-1-Runbook-Docker.pdf",
        "docs/runbooks/POC-2-Runbook-DevOps.pdf",
        "docs/runbooks/POC-3-Runbook-Jenkins.pdf",
        "docs/runbooks/POC-4-Runbook-CICD.pdf",
    ]
    for r in req:
        p = ROOT / r
        print(("OK" if p.exists() else "MISS"), r, p.stat().st_size if p.exists() else "")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
