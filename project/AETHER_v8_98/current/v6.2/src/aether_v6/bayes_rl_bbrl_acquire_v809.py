"""Multi-endpoint, commit-pinned BBRL source acquisition (v8.09).

The resolver may use GitHub REST commit metadata or its Atom commit feed.
Every archive endpoint receives the same resolved full commit SHA. No mutable
branch archive is downloaded. This module only acquires and safely ingests;
it never builds or executes upstream code.
"""
from __future__ import annotations
import hashlib, json, os, re, tempfile, time, urllib.error, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote, urlparse
from typing import Callable
from .bayes_rl_bbrl_source_ingest_v786 import ingest_bbrl_archive

OWNER, REPO = "mcastron", "BBRL"
REPOSITORY = f"https://github.com/{OWNER}/{REPO}"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
ALLOWED_HOSTS = {"api.github.com", "github.com", "codeload.github.com"}
MAX_METADATA_BYTES = 2_000_000
MAX_ARCHIVE_BYTES = 200 * 1024 * 1024
RETRYABLE_STATUS = {408, 425, 429, 500, 502, 503, 504}

class AcquisitionError(RuntimeError):
    pass

def _allowed_https(url: str) -> bool:
    p = urlparse(url)
    return p.scheme == "https" and p.hostname in ALLOWED_HOSTS and not p.username and not p.password

class _AllowlistedRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not _allowed_https(newurl):
            raise AcquisitionError("HTTP redirect target is outside the approved HTTPS hosts")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def _default_open(request, timeout=30.0):
    return urllib.request.build_opener(_AllowlistedRedirectHandler()).open(request, timeout=timeout)

def _read_limited(response, limit: int) -> bytes:
    body = response.read(limit + 1)
    if len(body) > limit:
        raise AcquisitionError("response exceeded configured size limit")
    return body

def _fetch(url: str, *, token: str | None, timeout: float, opener: Callable,
           retries: int, sleep: Callable, limit: int, user_agent: str) -> tuple[bytes, str]:
    if not _allowed_https(url):
        raise AcquisitionError("request URL is outside the HTTPS host allowlist")
    headers = {"Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": user_agent}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    for attempt in range(retries + 1):
        try:
            with opener(req, timeout=timeout) as response:
                final_url = response.geturl()
                if not _allowed_https(final_url):
                    raise AcquisitionError("response redirect left the approved HTTPS hosts")
                return _read_limited(response, limit), final_url
        except urllib.error.HTTPError as exc:
            if exc.code not in RETRYABLE_STATUS or attempt >= retries:
                raise AcquisitionError(f"HTTP request failed with status {exc.code}") from exc
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            try:
                delay = min(8.0, max(0.0, float(retry_after))) if retry_after else min(8.0, 0.5 * (2 ** attempt))
            except (TypeError, ValueError):
                delay = min(8.0, 0.5 * (2 ** attempt))
            sleep(delay)
        except AcquisitionError:
            raise
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            if attempt >= retries:
                raise AcquisitionError(f"network request failed after {attempt + 1} attempt(s): {exc}") from exc
            sleep(min(8.0, 0.5 * (2 ** attempt)))
    raise AcquisitionError("request exhausted retry budget")

def _sha_from_api(body: bytes) -> str | None:
    try:
        sha = json.loads(body.decode("utf-8")).get("sha")
    except (UnicodeDecodeError, json.JSONDecodeError, AttributeError):
        return None
    return sha.lower() if isinstance(sha, str) and SHA_RE.fullmatch(sha.lower()) else None

def _sha_from_atom(body: bytes) -> str | None:
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        return None
    for node in root.iter():
        if node.tag.rsplit("}", 1)[-1] == "id" and node.text:
            m = re.search(r"(?:Commit/|/)([0-9a-fA-F]{40})(?:$|[?#])", node.text.strip())
            if m:
                return m.group(1).lower()
    return None

def resolve_commit_sha(*, branch: str = "master", token: str | None = None,
                       timeout: float = 20.0, opener: Callable | None = None,
                       retries: int = 2, sleep: Callable = time.sleep) -> tuple[str, list[dict]]:
    if not isinstance(branch, str) or not branch.strip() or any(ord(c) < 32 for c in branch) or "?" in branch or "#" in branch:
        raise AcquisitionError("branch must be a non-empty Git ref without control, query or fragment characters")
    opener = opener or _default_open
    encoded = quote(branch, safe="")
    endpoints = [
        ("github_rest_commit", f"https://api.github.com/repos/{OWNER}/{REPO}/commits/{encoded}", _sha_from_api),
        ("github_atom_commit_feed", f"https://github.com/{OWNER}/{REPO}/commits/{encoded}.atom", _sha_from_atom),
    ]
    attempts = []
    for label, url, parser in endpoints:
        try:
            body, final = _fetch(url, token=token, timeout=timeout, opener=opener, retries=retries,
                sleep=sleep, limit=MAX_METADATA_BYTES, user_agent="AETHER-BBRL-source-auditor/8.09")
            sha = parser(body)
            attempts.append({"endpoint": label, "url": url, "final_url": final,
                             "status": "resolved" if sha else "invalid_commit_response"})
            if sha:
                return sha, attempts
        except AcquisitionError as exc:
            attempts.append({"endpoint": label, "url": url, "status": "failed", "error": str(exc)})
    details = "; ".join(f"{x['endpoint']}={x.get('error', x.get('status'))}" for x in attempts)
    raise AcquisitionError("no approved endpoint resolved a full immutable commit SHA: " + details)

def acquire_bbrl_source_v809(destination: str | Path, *, branch: str = "master",
                            token: str | None = None, timeout: float = 30.0,
                            opener: Callable | None = None, retries: int = 2,
                            sleep: Callable = time.sleep) -> dict:
    opener = opener or _default_open
    dest = Path(destination)
    if dest.exists() and any(dest.iterdir()):
        raise AcquisitionError("destination must be absent or empty")
    sha, resolution = resolve_commit_sha(branch=branch, token=token, timeout=timeout,
        opener=opener, retries=retries, sleep=sleep)
    endpoints = [
        ("github_rest_zipball", f"https://api.github.com/repos/{OWNER}/{REPO}/zipball/{sha}"),
        ("github_archive_zip", f"https://github.com/{OWNER}/{REPO}/archive/{sha}.zip"),
        ("codeload_zip", f"https://codeload.github.com/{OWNER}/{REPO}/zip/{sha}"),
    ]
    failures, payload, final_url, selected = [], None, None, None
    for label, url in endpoints:
        try:
            payload, final_url = _fetch(url, token=token, timeout=timeout, opener=opener,
                retries=retries, sleep=sleep, limit=MAX_ARCHIVE_BYTES,
                user_agent="AETHER-BBRL-source-auditor/8.09")
            if not payload:
                raise AcquisitionError("archive endpoint returned an empty body")
            selected = label
            break
        except AcquisitionError as exc:
            failures.append({"endpoint": label, "url": url, "error": str(exc)})
    if payload is None:
        raise AcquisitionError("all immutable-SHA archive endpoints failed: " +
                               "; ".join(x["endpoint"] for x in failures))
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(prefix="aether_bbrl_v809_", suffix=".zip",
            dir=dest.parent, delete=False) as tmp:
        tmp.write(payload); archive_path = Path(tmp.name)
    try:
        ingest = ingest_bbrl_archive(archive_path, dest, commit_sha=sha)
    finally:
        archive_path.unlink(missing_ok=True)
    result = {
        "schema": "aether.bbrl.source_acquisition.v809", "repository": REPOSITORY,
        "requested_branch": branch, "resolved_commit_sha": sha,
        "commit_resolution_attempts": resolution, "archive_endpoint_selected": selected,
        "archive_final_url": final_url, "archive_endpoint_failures": failures,
        "archive_size_bytes": len(payload), "archive_sha256": hashlib.sha256(payload).hexdigest(),
        "source_member_count": ingest["member_count"], "cpp_source_count": ingest["cpp_source_count"],
        "symbol_hits": ingest["symbol_hits"], "source_acquired": True,
        "native_build_performed": False, "native_execution_performed": False,
        "native_semantic_parity_established": False,
        "identity_rule": "one resolved full commit SHA is reused for every archive fallback",
    }
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "AETHER_BBRL_ACQUISITION_v809.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result

def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination"); parser.add_argument("--branch", default="master")
    parser.add_argument("--token-env", default="GITHUB_TOKEN")
    parser.add_argument("--timeout", type=float, default=30.0); parser.add_argument("--retries", type=int, default=2)
    args = parser.parse_args(argv)
    if not 1 <= args.timeout <= 120 or not 0 <= args.retries <= 5:
        parser.error("timeout must be 1..120 seconds and retries 0..5")
    try:
        result = acquire_bbrl_source_v809(args.destination, branch=args.branch,
            token=os.environ.get(args.token_env), timeout=args.timeout, retries=args.retries)
    except AcquisitionError as exc:
        parser.exit(2, f"source acquisition failed: {exc}\n")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
