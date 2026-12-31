"""Fetch and pin a public BBRL source snapshot through GitHub's documented API.

The default branch head is resolved to a full commit SHA first; the archive is
then requested by that SHA, never by a moving branch name. Network retrieval is
optional and is not performed during tests. A successful download is still
only a source acquisition event, not semantic parity.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import urllib.error
import urllib.request
from urllib.parse import quote
from pathlib import Path
from typing import Callable

from .bayes_rl_bbrl_source_ingest_v786 import ingest_bbrl_archive

API = "https://api.github.com"
OWNER, REPO = "mcastron", "BBRL"
REPOSITORY = f"https://github.com/{OWNER}/{REPO}"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
MAX_ARCHIVE_BYTES = 200 * 1024 * 1024


class AcquisitionError(RuntimeError):
    pass


def _request(url: str, token: str | None = None, *, timeout: float = 30.0,
             opener: Callable = urllib.request.urlopen):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "AETHER-BBRL-source-auditor/7.87",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    try:
        return opener(request, timeout=timeout)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise AcquisitionError(f"GitHub request failed: {exc}") from exc


def acquire_bbrl_source(destination: str | Path, *, branch: str = "master",
                        token: str | None = None, timeout: float = 30.0,
                        opener: Callable = urllib.request.urlopen) -> dict:
    """Resolve branch HEAD, download its SHA-addressed ZIP, ingest safely."""
    if (not isinstance(branch, str) or not branch.strip() or
            any(ord(ch) < 32 for ch in branch) or "?" in branch or "#" in branch):
        raise AcquisitionError("branch must be a non-empty Git ref without control, query or fragment characters")
    destination = Path(destination)
    if destination.exists() and any(destination.iterdir()):
        raise AcquisitionError("destination must be absent or empty")

    encoded_branch = quote(branch, safe="")
    commit_url = f"{API}/repos/{OWNER}/{REPO}/commits/{encoded_branch}"
    with _request(commit_url, token, timeout=timeout, opener=opener) as response:
        commit_payload = json.loads(response.read().decode("utf-8"))
    sha = commit_payload.get("sha", "")
    if not isinstance(sha, str) or not SHA_RE.fullmatch(sha):
        raise AcquisitionError("GitHub API did not return a full immutable commit SHA")

    archive_url = f"{API}/repos/{OWNER}/{REPO}/zipball/{sha}"
    with _request(archive_url, token, timeout=timeout, opener=opener) as response:
        final_url = response.geturl()
        if not (final_url.startswith("https://api.github.com/") or
                final_url.startswith("https://codeload.github.com/")):
            raise AcquisitionError("archive redirect left the approved GitHub hosts")
        payload = response.read(MAX_ARCHIVE_BYTES + 1)
    if not payload or len(payload) > MAX_ARCHIVE_BYTES:
        raise AcquisitionError("archive is empty or exceeds the configured size limit")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(prefix="aether_bbrl_", suffix=".zip",
                                     dir=destination.parent, delete=False) as tmp:
        tmp.write(payload)
        archive_path = Path(tmp.name)
    try:
        ingest = ingest_bbrl_archive(archive_path, destination, commit_sha=sha)
    finally:
        archive_path.unlink(missing_ok=True)

    result = {
        "schema": "aether.bbrl.source_acquisition.v787",
        "repository": REPOSITORY,
        "requested_branch": branch,
        "resolved_commit_sha": sha,
        "commit_api_url": commit_url,
        "archive_api_url": archive_url,
        "final_archive_url": final_url,
        "archive_size_bytes": len(payload),
        "archive_sha256": hashlib.sha256(payload).hexdigest(),
        "ingestion_manifest": "AETHER_BBRL_SOURCE_INGEST_MANIFEST_v786.json",
        "source_member_count": ingest["member_count"],
        "cpp_source_count": ingest["cpp_source_count"],
        "symbol_hits": ingest["symbol_hits"],
        "native_semantic_parity_established": False,
        "note": "Commit-pinned source snapshot acquired; native review, build and conformance tests remain separate gates.",
    }
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "AETHER_BBRL_ACQUISITION_v787.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", help="empty directory for pinned BBRL source")
    parser.add_argument("--branch", default="master", help="branch whose HEAD is resolved before SHA-pinned download")
    parser.add_argument("--token-env", default="GITHUB_TOKEN", help="environment variable containing an optional GitHub token")
    args = parser.parse_args(argv)
    try:
        result = acquire_bbrl_source(args.destination, branch=args.branch,
                                     token=os.environ.get(args.token_env))
    except AcquisitionError as exc:
        parser.exit(2, f"error: {exc}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
