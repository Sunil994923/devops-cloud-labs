"""Verify relative links in docs/**/*.md resolve to existing files."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
IMG = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")

checked = 0
failed: list[str] = []


def check_file(md: Path):
    global checked
    text = md.read_text(encoding="utf-8")
    for rx in (LINK, IMG):
        for _label, href in rx.findall(text):
            href = href.strip()
            if href.startswith(("http://", "https://", "mailto:", "#")):
                checked += 1
                continue
            if href.startswith("file:"):
                href = href[5:]
            path_part = href.split("#", 1)[0]
            if not path_part:
                checked += 1
                continue
            target = (md.parent / path_part).resolve()
            checked += 1
            if not target.exists():
                failed.append(f"{md.relative_to(ROOT)} -> {href}  (resolved {target})")


def main():
    for md in DOCS.rglob("*.md"):
        check_file(md)
    # Also root + POC READMEs that point into docs
    for md in ROOT.glob("*/README.md"):
        check_file(md)
    check_file(ROOT / "README.md")
    print(f"Checked: {checked}")
    print(f"Failures: {len(failed)}")
    for f in failed[:60]:
        print(" FAIL", f)
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
