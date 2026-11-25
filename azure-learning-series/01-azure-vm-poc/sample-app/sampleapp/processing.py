"""The "work" a job does: simple, deterministic analysis of the uploaded bytes."""
from __future__ import annotations

import hashlib


def analyse(data: bytes) -> dict:
    text = data.decode("utf-8", errors="replace")
    first_line = text.splitlines()[0] if text else ""
    return {
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "lines": len(text.splitlines()),
        "words": len(text.split()),
        "preview": first_line[:80],
    }
