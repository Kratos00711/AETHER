"""Safe, commit-pinned ingestion of the upstream BBRL source archive (v7.86).

This utility deliberately does not fetch the network. It accepts a user-provided
source archive, requires an immutable 40-hex commit SHA, rejects unsafe archive
members, inventories native C++ files, and records algorithm-symbol evidence.
It does not itself establish semantic parity.
"""
from __future__ import annotations

import hashlib
import json
import re
import tarfile
import zipfile
from pathlib import Path, PurePosixPath
from typing import Iterable

REPOSITORY = "https://github.com/mcastron/BBRL"
COMMIT_RE = re.compile(r"^[0-9a-fA-F]{40}$")
CPP_SUFFIXES = {".h", ".hh", ".hpp", ".hxx", ".c", ".cc", ".cpp", ".cxx"}
SYMBOLS = ("BFS3Agent", "SBOSSAgent", "BEBAgent")


class SourceArchiveError(ValueError):
    pass


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _safe_member_name(name: str) -> str:
    # Normalize separators before validating. Reject absolute, drive-like,
    # parent traversal, empty and dot-only names rather than sanitizing them.
    normalized = name.replace("\\", "/")
    p = PurePosixPath(normalized)
    if p.is_absolute() or not p.parts or any(part in {"", ".", ".."} for part in p.parts):
        raise SourceArchiveError(f"unsafe archive member path: {name!r}")
    if p.parts and re.match(r"^[A-Za-z]:", p.parts[0]):
        raise SourceArchiveError(f"drive-qualified archive member path: {name!r}")
    return p.as_posix()


def _zip_members(archive: zipfile.ZipFile):
    for info in archive.infolist():
        if info.is_dir():
            continue
        name = _safe_member_name(info.filename)
        mode = (info.external_attr >> 16) & 0o170000
        if mode == 0o120000:
            raise SourceArchiveError(f"symlink member is not accepted: {info.filename!r}")
        yield name, archive.read(info)


def _tar_members(archive: tarfile.TarFile):
    for info in archive.getmembers():
        if info.isdir():
            continue
        if not info.isfile():
            raise SourceArchiveError(f"non-regular tar member is not accepted: {info.name!r}")
        name = _safe_member_name(info.name)
        stream = archive.extractfile(info)
        if stream is None:
            raise SourceArchiveError(f"cannot read tar member: {info.name!r}")
        yield name, stream.read()


def _iter_members(archive_path: Path):
    if zipfile.is_zipfile(archive_path):
        with zipfile.ZipFile(archive_path) as archive:
            yield from _zip_members(archive)
        return
    if tarfile.is_tarfile(archive_path):
        with tarfile.open(archive_path, "r:*") as archive:
            yield from _tar_members(archive)
        return
    raise SourceArchiveError("source archive must be ZIP or TAR/TAR.GZ")


def ingest_bbrl_archive(archive_path: str | Path, destination: str | Path,
                        *, commit_sha: str, repository_url: str = REPOSITORY) -> dict:
    archive_path, destination = Path(archive_path), Path(destination)
    if not archive_path.is_file():
        raise SourceArchiveError("source archive does not exist")
    if repository_url.rstrip("/") != REPOSITORY:
        raise SourceArchiveError("repository URL does not match the registered upstream")
    if not isinstance(commit_sha, str) or not COMMIT_RE.fullmatch(commit_sha):
        raise SourceArchiveError("an immutable 40-character commit SHA is required")
    commit_sha = commit_sha.lower()
    if destination.exists() and any(destination.iterdir()):
        raise SourceArchiveError("destination must be absent or empty")

    members = list(_iter_members(archive_path))
    if not members:
        raise SourceArchiveError("source archive is empty")
    names = [name for name, _ in members]
    if len(names) != len(set(names)):
        raise SourceArchiveError("duplicate archive member paths are not accepted")
    destination.mkdir(parents=True, exist_ok=True)
    inventory = []
    symbol_hits = {symbol: [] for symbol in SYMBOLS}
    for name, payload in members:
        target = destination.joinpath(*PurePosixPath(name).parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        digest = hashlib.sha256(payload).hexdigest()
        suffix = target.suffix.lower()
        record = {"path": name, "size_bytes": len(payload), "sha256": digest,
                  "is_cpp_source": suffix in CPP_SUFFIXES}
        inventory.append(record)
        if suffix in CPP_SUFFIXES:
            text = payload.decode("utf-8", errors="replace")
            for symbol in SYMBOLS:
                if symbol in text:
                    symbol_hits[symbol].append(name)

    cpp_files = [r for r in inventory if r["is_cpp_source"]]
    result = {
        "schema": "aether.bbrl.native_source_ingest.v786",
        "repository": REPOSITORY,
        "commit_sha": commit_sha,
        "archive_name": archive_path.name,
        "archive_sha256": sha256_file(archive_path),
        "destination": str(destination),
        "member_count": len(inventory),
        "cpp_source_count": len(cpp_files),
        "symbol_hits": symbol_hits,
        "algorithm_source_presence": {k: bool(v) for k, v in symbol_hits.items()},
        "all_three_agent_symbols_found": all(symbol_hits.values()),
        "source_inventory": sorted(inventory, key=lambda r: r["path"]),
        "native_semantic_parity_established": False,
        "parity_note": "Source ingestion and symbol discovery are provenance steps only; semantic review and tests remain required.",
    }
    (destination / "AETHER_BBRL_SOURCE_INGEST_MANIFEST_v786.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result
