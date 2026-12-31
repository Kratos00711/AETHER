"""Identity-preserving GitHub endpoint plan (v7.95); never resolves refs to mutable names."""
from __future__ import annotations
from urllib.parse import urlparse

ALLOWED_HOSTS={"github.com","api.github.com","codeload.github.com"}
def build_endpoint_plan(owner: str, repo: str, commit_sha: str) -> dict:
    if not owner or not repo or any(x in owner+repo for x in ("/","\\","..")):
        raise ValueError("owner/repo must be simple path components")
    if len(commit_sha)!=40 or any(c not in "0123456789abcdef" for c in commit_sha):
        raise ValueError("commit_sha must be a full lowercase 40-character SHA")
    urls=[f"https://api.github.com/repos/{owner}/{repo}/commits/{commit_sha}",
          f"https://github.com/{owner}/{repo}/archive/{commit_sha}.tar.gz",
          f"https://codeload.github.com/{owner}/{repo}/legacy.tar.gz/{commit_sha}"]
    for url in urls:
        p=urlparse(url)
        if p.scheme!="https" or p.hostname not in ALLOWED_HOSTS: raise ValueError("endpoint host is not allowlisted")
    return {"schema":"aether.bbrl.endpoint_plan.v795","commit_sha":commit_sha,"endpoints":urls,
            "fallback_order":["github_archive","codeload_archive"],
            "identity_rule":"all archive requests address the same immutable full commit SHA",
            "executed":False,"source_acquired":False,
            "note":"Fallbacks are plans only; DNS/network failure remains unresolved and no mutable branch fallback is permitted."}
