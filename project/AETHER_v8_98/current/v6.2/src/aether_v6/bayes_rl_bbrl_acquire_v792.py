"""Retry-aware, commit-pinned BBRL acquisition adapter (v7.92).

Retries only transient HTTP/network failures. The resolved full commit SHA remains
the archive reference; this module does not weaken v7.87 safe extraction.
"""
from __future__ import annotations
import hashlib, json, os, tempfile, time, urllib.error, urllib.request
from urllib.parse import quote
from pathlib import Path
from .bayes_rl_bbrl_source_ingest_v786 import ingest_bbrl_archive
from typing import Callable
from .bayes_rl_bbrl_acquire_v787 import (API, OWNER, REPO, SHA_RE, MAX_ARCHIVE_BYTES,
    AcquisitionError, acquire_bbrl_source)

RETRYABLE_STATUS = {408, 425, 429, 500, 502, 503, 504}

def retry_delay(attempt: int, retry_after: str | None = None, *, base: float = 0.5, cap: float = 8.0) -> float:
    if retry_after:
        try: return min(cap, max(0.0, float(retry_after)))
        except (TypeError, ValueError): pass
    return min(cap, base * (2 ** max(0, attempt - 1)))

def request_with_retry(url: str, *, token: str | None = None, timeout: float = 30.0,
                       opener: Callable = urllib.request.urlopen, retries: int = 3,
                       sleep: Callable = time.sleep) :
    headers={"Accept":"application/vnd.github+json", "X-GitHub-Api-Version":"2022-11-28",
             "User-Agent":"AETHER-BBRL-source-auditor/7.92"}
    if token: headers["Authorization"] = f"Bearer {token}"
    req=urllib.request.Request(url, headers=headers)
    for attempt in range(1, retries+2):
        try: return opener(req, timeout=timeout)
        except urllib.error.HTTPError as exc:
            if exc.code not in RETRYABLE_STATUS or attempt > retries:
                raise AcquisitionError(f"GitHub HTTP request failed with status {exc.code}") from exc
            sleep(retry_delay(attempt, exc.headers.get("Retry-After") if exc.headers else None))
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            if attempt > retries: raise AcquisitionError(f"GitHub request failed after {attempt} attempts: {exc}") from exc
            sleep(retry_delay(attempt))
    raise AcquisitionError("GitHub request exhausted retry budget")

def acquisition_readiness_note() -> dict:
    return {"schema":"aether.bbrl.acquisition_retry_policy.v792",
            "retryable_http_statuses":sorted(RETRYABLE_STATUS), "max_retries_default":3,
            "backoff":"bounded exponential; honors numeric Retry-After",
            "archive_identity":"full immutable commit SHA",
            "source_acquired":False, "native_parity_established":False}


def acquire_bbrl_source_v792(destination: str | Path, *, branch: str="master", token: str | None=None,
                            timeout: float=30.0, opener: Callable=urllib.request.urlopen,
                            retries: int=3, sleep: Callable=time.sleep) -> dict:
    """Resolve a full commit SHA, retry transient requests, then ingest its SHA archive."""
    if not isinstance(branch,str) or not branch.strip() or any(ord(c)<32 for c in branch) or "?" in branch or "#" in branch:
        raise AcquisitionError("branch must be a non-empty Git ref without control, query or fragment characters")
    dest=Path(destination)
    if dest.exists() and any(dest.iterdir()): raise AcquisitionError("destination must be absent or empty")
    commit_url=f"{API}/repos/{OWNER}/{REPO}/commits/{quote(branch,safe='')}"
    with request_with_retry(commit_url,token=token,timeout=timeout,opener=opener,retries=retries,sleep=sleep) as response:
        commit_payload=json.loads(response.read().decode("utf-8"))
    sha=commit_payload.get("sha","")
    if not isinstance(sha,str) or not SHA_RE.fullmatch(sha): raise AcquisitionError("GitHub API did not return a full immutable commit SHA")
    archive_url=f"{API}/repos/{OWNER}/{REPO}/zipball/{sha}"
    with request_with_retry(archive_url,token=token,timeout=timeout,opener=opener,retries=retries,sleep=sleep) as response:
        final_url=response.geturl()
        if not (final_url.startswith("https://api.github.com/") or final_url.startswith("https://codeload.github.com/")):
            raise AcquisitionError("archive redirect left the approved GitHub hosts")
        payload=response.read(MAX_ARCHIVE_BYTES+1)
    if not payload or len(payload)>MAX_ARCHIVE_BYTES: raise AcquisitionError("archive is empty or exceeds the configured size limit")
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(prefix="aether_bbrl_v792_",suffix=".zip",dir=dest.parent,delete=False) as f:
        f.write(payload); archive_path=Path(f.name)
    try: ing=ingest_bbrl_archive(archive_path,dest,commit_sha=sha)
    finally: archive_path.unlink(missing_ok=True)
    result={"schema":"aether.bbrl.source_acquisition.v792","repository":f"https://github.com/{OWNER}/{REPO}",
            "requested_branch":branch,"resolved_commit_sha":sha,"commit_api_url":commit_url,
            "archive_api_url":archive_url,"final_archive_url":final_url,"archive_size_bytes":len(payload),
            "archive_sha256":hashlib.sha256(payload).hexdigest(),"ingestion_manifest":"AETHER_BBRL_SOURCE_INGEST_MANIFEST_v786.json",
            "source_member_count":ing["member_count"],"cpp_source_count":ing["cpp_source_count"],
            "symbol_hits":ing["symbol_hits"],"native_semantic_parity_established":False,
            "note":"Commit-pinned source acquired with retry-aware transport; semantic review and native tests remain separate."}
    dest.mkdir(parents=True,exist_ok=True)
    (dest/"AETHER_BBRL_ACQUISITION_v792.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return result
