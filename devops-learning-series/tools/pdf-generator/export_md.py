"""Export every guide/runbook content module to Markdown (same names as PDFs, .md).

    python export_md.py
"""
from __future__ import annotations

import importlib
import os
import re
from pathlib import Path

from nav_config import (
    COMPLETE_GUIDE,
    GH,
    GH_BLOB,
    GH_TREE,
    GUIDES,
    POCS,
    RUNBOOKS,
    START_HERE,
    related_for,
)

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
CAPTURE = Path(__file__).resolve().parent / "captures"

# Markdown basenames (PDF names with .md)
GUIDES_MD = {k: v.replace(".pdf", ".md") for k, v in GUIDES.items()}
RUNBOOKS_MD = {k: v.replace(".pdf", ".md") for k, v in RUNBOOKS.items()}
START_HERE_MD = START_HERE.replace(".pdf", ".md")
COMPLETE_MD = COMPLETE_GUIDE.replace(".pdf", ".md")

DOC_KEYS = {
    "0": ("g0_start_here", DOCS / START_HERE_MD, None, "index"),
    "m": ("g_complete", DOCS / COMPLETE_MD, None, "master"),
    "1": ("g1_docker", DOCS / "guides" / GUIDES_MD[1], 1, "guide"),
    "2": ("g2_devops", DOCS / "guides" / GUIDES_MD[2], 2, "guide"),
    "3": ("g3_jenkins", DOCS / "guides" / GUIDES_MD[3], 3, "guide"),
    "4": ("g4_cicd", DOCS / "guides" / GUIDES_MD[4], 4, "guide"),
    "r1": ("r1_docker", DOCS / "runbooks" / RUNBOOKS_MD[1], 1, "runbook"),
    "r2": ("r2_devops", DOCS / "runbooks" / RUNBOOKS_MD[2], 2, "runbook"),
    "r3": ("r3_jenkins", DOCS / "runbooks" / RUNBOOKS_MD[3], 3, "runbook"),
    "r4": ("r4_cicd", DOCS / "runbooks" / RUNBOOKS_MD[4], 4, "runbook"),
}


def pdf_to_md_href(href: str) -> str:
    """Rewrite in-doc hrefs so navigation targets Markdown siblings."""
    if not href:
        return href
    # GitHub blob PDF -> MD
    href = re.sub(
        r"(https://github\.com/Sunil994923/devops-learning-series/blob/main/docs/[^\s\)]+)\.pdf",
        r"\1.md",
        href,
    )
    # Relative / basename PDF -> MD (keep query/hash)
    def repl(m):
        return m.group(1) + ".md" + (m.group(2) or "")

    href = re.sub(r"([^:\s\]\(]+)\.pdf(#[^)\s]*)?", repl, href)
    # file: scheme not useful in MD
    href = href.replace("file:", "")
    return href


def fix_md_links_in_text(text: str) -> str:
    def sub(m):
        label, url = m.group(1), m.group(2)
        return f"[{label}]({pdf_to_md_href(url)})"

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", sub, text)


def esc_cell(s: str) -> str:
    return fix_md_links_in_text(str(s).replace("|", "\\|").replace("\n", "<br>"))


def _rewrite_related(related: dict) -> dict:
    out = {}
    for key, item in related.items():
        if key in ("pair", "prev", "next", "start_here", "code") and item:
            label, rel, gh = item
            out[key] = (label, pdf_to_md_href(rel), pdf_to_md_href(gh))
        else:
            out[key] = item
    return out


def related_md(kind: str | None, n: int | None, custom: dict | None) -> str:
    related = custom if isinstance(custom, dict) else None
    if related is None and n and kind in ("guide", "runbook"):
        related = related_for(kind, n)
    if not isinstance(related, dict):
        return ""
    related = _rewrite_related(related)
    lines = ["## Related documents", ""]
    for key in ("pair", "prev", "next", "start_here", "code"):
        item = related.get(key)
        if not item:
            continue
        label, rel, gh = item
        lines.append(f"- **{label}:** [{rel}]({rel}) · [GitHub]({gh})")
    lines.append("")
    return "\n".join(lines)


def blocks_to_md(blocks) -> str:
    out: list[str] = []
    for b in blocks:
        kind = b[0]
        if kind == "h1":
            out.append(f"\n# {fix_md_links_in_text(b[1])}\n")
        elif kind == "h2":
            out.append(f"\n## {fix_md_links_in_text(b[1])}\n")
        elif kind == "h3":
            out.append(f"\n### {fix_md_links_in_text(b[1])}\n")
        elif kind == "p":
            out.append(fix_md_links_in_text(b[1]) + "\n")
        elif kind == "bullets":
            for it in b[1]:
                out.append(f"- {fix_md_links_in_text(it)}")
            out.append("")
        elif kind == "numbers":
            for i, it in enumerate(b[1], 1):
                out.append(f"{i}. {fix_md_links_in_text(it)}")
            out.append("")
        elif kind == "code":
            text, label = b[1], b[2]
            if label:
                # FILE labels often "path → github"
                out.append(f"**{fix_md_links_in_text(label)}**\n")
            out.append("```")
            out.append(text.rstrip("\n"))
            out.append("```\n")
        elif kind == "table":
            _, header, rows, _widths = b
            out.append("| " + " | ".join(esc_cell(h) for h in header) + " |")
            out.append("| " + " | ".join("---" for _ in header) + " |")
            for row in rows:
                out.append("| " + " | ".join(esc_cell(c) for c in row) + " |")
            out.append("")
        elif kind == "box":
            _, label, text = b
            out.append(f"> **{label}:** {fix_md_links_in_text(text)}\n")
        elif kind == "diagram":
            _, nodes, edges, groups, cols, rows, height, caption = b
            out.append("```text")
            out.append("Diagram (nodes):")
            for nd in nodes:
                nid, label = nd[0], nd[1].replace("\n", " / ")
                out.append(f"  [{nid}] {label}")
            if edges:
                out.append("Edges:")
                for e in edges:
                    a, b_ = e[0], e[1]
                    lab = e[2] if len(e) > 2 and e[2] else ""
                    out.append(f"  {a} -> {b_}" + (f" ({lab})" if lab else ""))
            out.append("```")
            if caption:
                out.append(f"*{fix_md_links_in_text(caption)}*\n")
            else:
                out.append("")
        elif kind == "term":
            _, text, title, caption = b
            out.append(f"**Terminal — {title}**\n")
            out.append("```text")
            out.append(text.rstrip("\n"))
            out.append("```")
            if caption:
                out.append(f"*{caption}*\n")
            else:
                out.append("")
        elif kind == "shot":
            _, png, caption, _frac, url, _crop = b
            name = os.path.basename(png)
            rel_cap = f"../../tools/pdf-generator/captures/{name}"
            # From docs/guides or docs/runbooks, captures path:
            # guides -> ../../tools/... ; docs root -> ../tools/...
            # We'll set path later based on depth; for now use repo-root relative from docs:
            # Actually from docs/guides: ../../tools/pdf-generator/captures/
            lines = []
            if url:
                lines.append(f"**Screenshot** ({url})")
            else:
                lines.append("**Screenshot**")
            if Path(png).is_file():
                # default assume under guides/ or runbooks/ (depth 2 under docs)
                lines.append(f"\n![{caption or name}](../../tools/pdf-generator/captures/{name})\n")
            else:
                lines.append(f"\n*(Screenshot `{name}` not bundled — open the URL above in the lab.)*\n")
            if caption:
                lines.append(f"*{fix_md_links_in_text(caption)}*\n")
            out.extend(lines)
        elif kind == "pagebreak":
            out.append("\n---\n")
        elif kind == "related":
            out.append(related_md(None, None, b[1]))
        elif kind == "back":
            out.append("[↑ Back to contents](#contents)\n")
        else:
            out.append(f"<!-- unknown block {kind} -->\n")
    return "\n".join(out)


def build_one(key: str) -> Path:
    mod_name, path, poc_n, kind = DOC_KEYS[key]
    m = importlib.import_module(mod_name)
    path.parent.mkdir(parents=True, exist_ok=True)

    # guide_render also exports a RELATED() helper — only treat a dict as nav config
    nav = getattr(m, "RELATED", None)
    if not isinstance(nav, dict):
        nav = None

    toc = ["## Contents", ""]
    for b in m.BLOCKS:
        if b[0] == "h1":
            title = b[1]
            anchor = re.sub(r"[^\w\- ]", "", title).strip().lower().replace(" ", "-")
            toc.append(f"- [{title}](#{anchor})")
        elif b[0] == "h2":
            title = b[1]
            anchor = re.sub(r"[^\w\- ]", "", title).strip().lower().replace(" ", "-")
            toc.append(f"  - [{title}](#{anchor})")
    toc.append("")

    twin = path.with_suffix(".pdf").name
    header = [
        f"# {m.TITLE}",
        "",
        f"> {m.SUBTITLE}",
        "",
        f"**Series:** {m.KICKER}",
        "",
    ]
    for k, v in m.META:
        header.append(f"- **{k}:** {fix_md_links_in_text(v)}")
    header.append("")
    header.append(f"- **PDF twin:** [{twin}]({twin})")
    header.append("")

    body_related = related_md(
        "guide" if kind == "guide" else ("runbook" if kind == "runbook" else None),
        poc_n,
        nav,
    )

    # Fix screenshot relative path for docs/ root vs guides/runbooks
    md_body = blocks_to_md(m.BLOCKS)
    if path.parent == DOCS:
        md_body = md_body.replace(
            "../../tools/pdf-generator/captures/",
            "../tools/pdf-generator/captures/",
        )

    text = "\n".join(header) + "\n" + body_related + "\n" + "\n".join(toc) + "\n" + md_body
    # Final pass: any remaining .pdf links in markdown
    text = fix_md_links_in_text(text)
    # But keep the "PDF twin" link as .pdf
    twin = path.with_suffix(".pdf").name
    text = text.replace(f"]({twin.replace('.pdf', '.md')})", f"]({twin})", 1)

    path.write_text(text, encoding="utf-8")
    return path


def main():
    written = []
    for key in DOC_KEYS:
        p = build_one(key)
        written.append(p)
        print(f"OK  {p.relative_to(ROOT)}")
    # Align TOC anchors with GitHub heading slugs
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    from fix_md_anchors import fix_file

    for p in written:
        n = fix_file(p)
        if n:
            print(f"anchors {p.relative_to(ROOT)}: {n}")
    return written


if __name__ == "__main__":
    main()
