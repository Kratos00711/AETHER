"""Fail-closed intake and provenance for canonical BBRL source/S2/S3 artifacts.

The default candidate release is BBRL 2.0 (GitHub release page lists it as the
latest release, published 2016-02-18). This is a candidate source snapshot,
NOT proof that it generated the paper's experiments. Human source-to-paper
revision review remains mandatory.
"""
from __future__ import annotations
import hashlib, json, re, stat, zipfile, tempfile
from pathlib import Path, PurePosixPath
from typing import Any

REPO = "https://github.com/mcastron/BBRL"
REPO_API = "https://api.github.com/repos/mcastron/BBRL"
DEFAULT_RELEASE_TAG = "2.0"
SUPPLEMENTS = {
    "S2": {"doi": "10.1371/journal.pone.0157088.s002", "title": "MDP distributions in detail"},
    "S3": {"doi": "10.1371/journal.pone.0157088.s003", "title": "Paired sampled Z-test"},
}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")
MAX_ARCHIVE_BYTES = 2_000_000_000
MAX_FILES = 100_000


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_sha256(value: Any) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
    return sha256_bytes(raw)


def _safe_member_name(name: str) -> str:
    # GitHub zipballs have one top-level prefix; reject traversal before stripping it.
    p = PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts or not p.parts or "\\" in name or "\x00" in name:
        raise ValueError(f"unsafe ZIP member path: {name!r}")
    return name


def extract_source_zip(archive_path: str | Path, destination: str | Path) -> dict:
    """Safely extract a source ZIP, rejecting links, traversal, duplicates and bombs."""
    archive_path, destination = Path(archive_path), Path(destination)
    if not archive_path.is_file():
        raise ValueError("source archive does not exist")
    if archive_path.stat().st_size > MAX_ARCHIVE_BYTES:
        raise ValueError("source archive exceeds configured byte limit")
    destination.mkdir(parents=True, exist_ok=True)
    seen, total, count = set(), 0, 0
    with zipfile.ZipFile(archive_path) as zf:
        bad_member = zf.testzip()
        if bad_member is not None:
            raise ValueError(f"ZIP CRC check failed for: {bad_member}")
        infos = zf.infolist()
        if len(infos) > MAX_FILES:
            raise ValueError("source archive exceeds configured file-count limit")
        # Require one GitHub zipball root directory to avoid ambiguous layouts.
        roots = {PurePosixPath(i.filename).parts[0] for i in infos if PurePosixPath(i.filename).parts}
        if len(roots) != 1:
            raise ValueError("source ZIP must contain exactly one top-level directory")
        prefix = next(iter(roots))
        for info in infos:
            name = _safe_member_name(info.filename)
            parts = PurePosixPath(name).parts
            if not parts or parts[0] != prefix:
                raise ValueError("inconsistent ZIP root")
            rel_parts = parts[1:]
            if not rel_parts:
                continue
            rel = PurePosixPath(*rel_parts).as_posix()
            mode = (info.external_attr >> 16) & 0xFFFF
            if stat.S_ISLNK(mode):
                raise ValueError(f"symbolic link not admitted: {rel}")
            if info.is_dir():
                (destination / rel).mkdir(parents=True, exist_ok=True)
                continue
            if rel in seen:
                raise ValueError(f"duplicate ZIP member: {rel}")
            seen.add(rel); count += 1; total += info.file_size
            if total > MAX_ARCHIVE_BYTES:
                raise ValueError("expanded source archive exceeds configured byte limit")
            out = destination / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            data = zf.read(info)
            if len(data) != info.file_size:
                raise ValueError(f"ZIP member size mismatch: {rel}")
            out.write_bytes(data)
    if count == 0:
        raise ValueError("source ZIP contains no regular files")
    return {"file_count": count, "expanded_bytes": total, "zip_root": prefix}


def build_tree_manifest(source_root: str | Path) -> dict:
    root = Path(source_root).resolve()
    if not root.is_dir():
        raise ValueError("source tree root is not a directory")
    rows=[]
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise ValueError(f"symlink not admitted in extracted tree: {p.relative_to(root)}")
        if p.is_file():
            rows.append({"path":p.relative_to(root).as_posix(), "size_bytes":p.stat().st_size, "sha256":sha256_file(p)})
    if not rows:
        raise ValueError("source tree is empty")
    return {"schema":"aether.bbrl.source_tree_manifest.v871", "files":rows,
            "tree_sha256":canonical_sha256(rows), "file_count":len(rows)}


def verify_license(source_root: str | Path) -> dict:
    root=Path(source_root)
    candidates=[p for p in root.rglob("*") if p.is_file() and p.name.lower() in {"license", "license.md", "license.txt", "copying"}]
    if not candidates:
        return {"valid":False,"errors":["no license file found"]}
    matches=[]
    for p in candidates:
        raw=p.read_text(encoding="utf-8",errors="replace").lower()
        if "gnu general public license" in raw and ("version 2" in raw or "version 2.0" in raw):
            matches.append({"path":p.relative_to(root).as_posix(),"sha256":sha256_file(p)})
    if not matches:
        return {"valid":False,"errors":["license file(s) found, but GPL-2.0 text was not established"],
                "candidate_paths":[p.relative_to(root).as_posix() for p in candidates]}
    return {"valid":True,"license":"GPL-2.0","matches":matches}


def verify_pdf(path: str | Path, role: str) -> dict:
    if role not in SUPPLEMENTS:
        raise ValueError("role must be S2 or S3")
    p=Path(path)
    if not p.is_file():
        return {"valid":False,"role":role,"errors":["artifact bytes missing"]}
    with p.open("rb") as f: header=f.read(5)
    if header != b"%PDF-" or p.stat().st_size < 100:
        return {"valid":False,"role":role,"errors":["artifact does not pass basic PDF signature/size check"]}
    return {"valid":True,"role":role,"doi":SUPPLEMENTS[role]["doi"],"title":SUPPLEMENTS[role]["title"],
            "path":str(p),"size_bytes":p.stat().st_size,"sha256":sha256_file(p),
            "media_type":"application/pdf","content_validation":"header_and_size_only"}


def build_intake_record(*, release_tag: str, commit_sha: str, archive_path: str | Path,
                        source_root: str | Path, s2_path: str | Path, s3_path: str | Path,
                        release_api_url: str, commit_api_url: str, archive_url: str,
                        supplement_urls: dict[str,str], retrieved_at_utc: str) -> dict:
    """Build evidence only from local bytes; caller supplies retrieval metadata."""
    errors=[]
    if not COMMIT_RE.fullmatch(commit_sha or ""):
        errors.append("commit SHA must be a full lowercase 40-character value")
    if not release_tag or release_tag.startswith("refs/heads/"):
        errors.append("release tag/ref must be nonempty and not a branch ref")
    archive=Path(archive_path)
    if not archive.is_file(): errors.append("source archive bytes missing")
    tree=build_tree_manifest(source_root)
    archive_tree=None
    if archive.is_file():
        with tempfile.TemporaryDirectory(prefix="aether_bbrl_intake_") as tmp:
            extracted=Path(tmp)/"tree"
            extract_source_zip(archive,extracted)
            archive_tree=build_tree_manifest(extracted)
        if archive_tree["tree_sha256"] != tree["tree_sha256"]:
            errors.append("extracted source tree does not match the supplied source archive bytes")
    lic=verify_license(source_root)
    if not lic["valid"]: errors.extend(lic["errors"])
    supp={"S2":verify_pdf(s2_path,"S2"),"S3":verify_pdf(s3_path,"S3")}
    for role,rec in supp.items():
        if not rec["valid"]: errors.extend([f"{role}: {e}" for e in rec["errors"]])
        if not supplement_urls.get(role): errors.append(f"{role}: retrieval URL missing")
    if not release_api_url or not commit_api_url or not archive_url or not retrieved_at_utc:
        errors.append("release/commit/archive URLs and retrieval timestamp are required")
    return {"schema":"aether.bbrl.source_intake.v871", "repository":REPO,
        "release_tag_candidate":release_tag,"commit_sha":commit_sha,
        "archive_path":str(archive),"archive_sha256":sha256_file(archive) if archive.is_file() else None,
        "tree_manifest":tree,"archive_extracted_tree_manifest":archive_tree,
        "license_audit":lic,"supplements":supp,
        "retrieval":{"release_api_url":release_api_url,"commit_api_url":commit_api_url,
            "archive_url":archive_url,"supplement_urls":supplement_urls,"retrieved_at_utc":retrieved_at_utc},
        "interpretation":{"release_tag_is_candidate_not_paper_revision_proof":True,
            "native_build_performed":False,"native_parity_established":False,
            "supplement_pdf_content_reviewed":False},
        "valid_artifact_intake":not errors,"errors":errors}
