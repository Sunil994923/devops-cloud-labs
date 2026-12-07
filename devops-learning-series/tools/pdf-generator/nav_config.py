"""Related-document and naming config for the monorepo PDFs."""
GH_REPO = "https://github.com/Sunil994923/devops-cloud-labs"
GH = GH_REPO + "/tree/main/devops-learning-series"   # this series inside the devops-cloud-labs repo
GH_BLOB = GH_REPO + "/blob/main/devops-learning-series"
GH_TREE = GH_REPO + "/tree/main/devops-learning-series"

# Output PDF basenames under docs/
GUIDES = {
    1: "POC-1-Guide-Docker.pdf",
    2: "POC-2-Guide-DevOps.pdf",
    3: "POC-3-Guide-Jenkins.pdf",
    4: "POC-4-Guide-CICD.pdf",
}
RUNBOOKS = {
    1: "POC-1-Runbook-Docker.pdf",
    2: "POC-2-Runbook-DevOps.pdf",
    3: "POC-3-Runbook-Jenkins.pdf",
    4: "POC-4-Runbook-CICD.pdf",
}
START_HERE = "00-Start-Here.pdf"
COMPLETE_GUIDE = "00-Complete-Implementation-Guide.pdf"
POCS = {
    1: "01-docker-poc",
    2: "02-devops-poc",
    3: "03-jenkins-poc",
    4: "04-cicd-poc",
}


def related_for(kind: str, n: int) -> dict:
    """kind = 'guide' | 'runbook'. Returns cover 'Related documents' fields."""
    guide = GUIDES[n]
    runbook = RUNBOOKS[n]
    poc = POCS[n]
    if kind == "guide":
        pair = ("Hands-on runbook (same POC)", f"../runbooks/{runbook}",
                f"{GH_BLOB}/docs/runbooks/{runbook}")
        doc_type = "Guide"
    else:
        pair = ("Theory guide (same POC)", f"../guides/{guide}",
                f"{GH_BLOB}/docs/guides/{guide}")
        doc_type = "Runbook"

    prev = next_ = None
    if n > 1:
        prev_name = GUIDES[n - 1] if kind == "guide" else RUNBOOKS[n - 1]
        folder = "guides" if kind == "guide" else "runbooks"
        prev = (f"Previous: POC {n - 1}", f"../{folder}/{prev_name}",
                f"{GH_BLOB}/docs/{folder}/{prev_name}")
    if n < 4:
        next_name = GUIDES[n + 1] if kind == "guide" else RUNBOOKS[n + 1]
        folder = "guides" if kind == "guide" else "runbooks"
        next_ = (f"Next: POC {n + 1}", f"../{folder}/{next_name}",
                 f"{GH_BLOB}/docs/{folder}/{next_name}")

    return {
        "doc_type": doc_type,
        "poc_num": n,
        "poc_folder": poc,
        "pair": pair,
        "prev": prev,
        "next": next_,
        "start_here": ("Series index", f"../{START_HERE}",
                       f"{GH_BLOB}/docs/{START_HERE}"),
        "code": ("Code folder", f"../../{poc}/", f"{GH_TREE}/{poc}"),
    }
