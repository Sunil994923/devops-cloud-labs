"""Check that relative links in every Markdown file resolve to an existing file.

    python tools/link_check_md.py        (exit 1 if any link is broken)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
SKIP_DIRS = {".git", "node_modules", ".venv", "__pycache__"}
CODE_FENCE = re.compile(r"```.*?```", re.S)


def main() -> int:
    checked, failed = 0, []
    for md in sorted(ROOT.rglob("*.md")):
        if SKIP_DIRS & set(md.relative_to(ROOT).parts):
            continue
        text = CODE_FENCE.sub("", md.read_text(encoding="utf-8"))
        for href in LINK.findall(text):
            if href.startswith(("http://", "https://", "mailto:", "#")):
                continue
            checked += 1
            target = (md.parent / href.split("#", 1)[0]).resolve()
            if not target.exists():
                failed.append(f"{md.relative_to(ROOT)} -> {href}")
    print(f"Relative links checked: {checked}, broken: {len(failed)}")
    for line in failed:
        print("  BROKEN", line)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
