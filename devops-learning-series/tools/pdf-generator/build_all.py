"""Build all series PDFs into docs/guides, docs/runbooks, and docs/.

    python build_all.py              # everything
    python build_all.py 0 r3         # start-here + runbook 3
    python build_all.py 1 2 3 4      # guides only
"""
import importlib
import os
import sys

from guide_render import build
from nav_config import GUIDES, RUNBOOKS, START_HERE, COMPLETE_GUIDE, related_for

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DOCS = os.path.join(ROOT, "docs")
GUIDE_DIR = os.path.join(DOCS, "guides")
RUN_DIR = os.path.join(DOCS, "runbooks")

GUIDE_MODS = {
    "0": ("g0_start_here", os.path.join(DOCS, START_HERE), None, "Series index", "Start here"),
    "m": ("g_complete", os.path.join(DOCS, COMPLETE_GUIDE), None, "Complete guide", "Master"),
    "1": ("g1_docker", os.path.join(GUIDE_DIR, GUIDES[1]), 1, "Guide"),
    "2": ("g2_devops", os.path.join(GUIDE_DIR, GUIDES[2]), 2, "Guide"),
    "3": ("g3_jenkins", os.path.join(GUIDE_DIR, GUIDES[3]), 3, "Guide"),
    "4": ("g4_cicd", os.path.join(GUIDE_DIR, GUIDES[4]), 4, "Guide"),
    "r1": ("r1_docker", os.path.join(RUN_DIR, RUNBOOKS[1]), 1, "Runbook"),
    "r2": ("r2_devops", os.path.join(RUN_DIR, RUNBOOKS[2]), 2, "Runbook"),
    "r3": ("r3_jenkins", os.path.join(RUN_DIR, RUNBOOKS[3]), 3, "Runbook"),
    "r4": ("r4_cicd", os.path.join(RUN_DIR, RUNBOOKS[4]), 4, "Runbook"),
}


def run_one(key: str):
    mod_name, path, poc_n, *rest = GUIDE_MODS[key]
    doc_kind = rest[0] if rest else "Guide"
    m = importlib.import_module(mod_name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    related = None
    header = getattr(m, "HEADER", doc_kind)
    footer = getattr(m, "FOOTER", "devops-learning-series")
    if key in ("0", "m"):
        related = getattr(m, "RELATED", None)
        header = "Start here · Index" if key == "0" else "Complete implementation · Master"
    elif poc_n:
        kind = "guide" if not key.startswith("r") else "runbook"
        related = related_for(kind, poc_n)
        header = f"POC {poc_n} · {doc_kind}"
    import guide_render
    guide_render.SKIPPED_LABELS.clear()
    pages = build(path, m.KICKER, m.TITLE, m.SUBTITLE, m.META, m.BLOCKS,
                  header, footer, related=related)
    print(f"OK  {os.path.relpath(path, ROOT)}  ({pages} pages)")
    if guide_render.SKIPPED_LABELS:
        print("    arrow labels dropped:", sorted(set(guide_render.SKIPPED_LABELS)))


if __name__ == "__main__":
    keys = sys.argv[1:] or list(GUIDE_MODS.keys())
    for key in keys:
        if key not in GUIDE_MODS:
            print(f"Unknown key: {key}", file=sys.stderr)
            sys.exit(1)
        run_one(key)
