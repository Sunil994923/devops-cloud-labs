"""Rewrite same-file TOC anchors to match GitHub heading slugs."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def github_slug(text: str) -> str:
    s = text.strip().lower()
    out = []
    for ch in s:
        if ch.isalnum() or ch in " _-":
            out.append(ch)
    s = "".join(out)
    s = re.sub(r"[\s_]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s


def exporter_slug(title: str) -> str:
    t = title.lower()
    t = t.replace("·", "-").replace("—", "-").replace("–", "-").replace("→", "-")
    t = re.sub(r"[^\w\s\-]", "", t, flags=re.UNICODE)
    t = re.sub(r"\s+", "-", t.strip())
    t = re.sub(r"-+", "-", t)
    return t


def collect_heading_slugs(text: str) -> tuple[dict[str, str], list[tuple[str, str]]]:
    seen: dict[str, str] = {}
    order: list[tuple[str, str]] = []
    for m in re.finditer(r"^(#{1,6})\s+(.+?)\s*$", text, re.M):
        title = re.sub(r"\s*\{#[^}]+\}\s*$", "", m.group(2).strip())
        base = github_slug(title)
        n = 0
        slug = base
        while slug in seen:
            n += 1
            slug = f"{base}-{n}"
        seen[slug] = title
        order.append((title, slug))
    return seen, order


def fix_file(md: Path) -> int:
    text = md.read_text(encoding="utf-8")
    heads, order = collect_heading_slugs(text)
    remap: dict[str, str] = {}
    seen_ex: set[str] = set()
    for title, good in order:
        ex = exporter_slug(title)
        n = 0
        key = ex
        while key in seen_ex:
            n += 1
            key = f"{ex}-{n}"
        seen_ex.add(key)
        if key != good:
            remap[key] = good

    fixed = 0

    def fix_href(m: re.Match[str]) -> str:
        nonlocal fixed
        label, href = m.group(1), m.group(2)
        if "#" not in href:
            return m.group(0)
        path, frag = href.split("#", 1)
        if path and path not in ("", md.name):
            return m.group(0)
        if frag in heads:
            return m.group(0)
        for candidate in (frag, exporter_slug(label), github_slug(label)):
            if candidate in remap:
                fixed += 1
                return f"[{label}]({path}#{remap[candidate]})"
            if candidate in heads:
                fixed += 1
                return f"[{label}]({path}#{candidate})"
        return m.group(0)

    new = re.sub(r"\[([^\]]*)\]\(([^)]+)\)", fix_href, text)
    if new != text:
        md.write_text(new, encoding="utf-8")
    return fixed


def main() -> int:
    files = (
        list(DOCS.glob("00-*.md"))
        + list((DOCS / "guides").glob("*.md"))
        + list((DOCS / "runbooks").glob("*.md"))
    )
    total = 0
    for md in files:
        n = fix_file(md)
        if n:
            print(f"{md.relative_to(ROOT)}: fixed {n}")
            total += n
    print(f"total_fixed={total}")

    bad: list[str] = []
    for md in files:
        text = md.read_text(encoding="utf-8")
        heads, _ = collect_heading_slugs(text)
        for label, href in re.findall(r"\[([^\]]*)\]\(([^)]+)\)", text):
            if "#" not in href:
                continue
            path, frag = href.split("#", 1)
            if path:
                continue
            if frag not in heads:
                bad.append(f"{md.name} #{frag} <- {label[:60]}")
    print(f"remaining_misses={len(bad)}")
    for b in bad[:40]:
        print(" ", b)
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
