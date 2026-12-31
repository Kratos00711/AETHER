"""Content-addressed workspace artifact manifest (v7.37)."""
from __future__ import annotations
import hashlib, json
from pathlib import Path, PurePosixPath

SCHEMA = "aether.workspace-artifact-manifest.v1"

def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")

def build_artifact_manifest(root, relative_paths):
    base=Path(root).resolve(); entries=[]
    for raw in sorted(set(relative_paths)):
        rel=PurePosixPath(raw)
        if rel.is_absolute() or ".." in rel.parts or not rel.parts:
            raise ValueError(f"unsafe artifact path: {raw}")
        path=(base/Path(*rel.parts)).resolve()
        if base not in path.parents or not path.is_file():
            raise ValueError(f"artifact missing or outside root: {raw}")
        blob=path.read_bytes()
        entries.append({"path":rel.as_posix(),"sha256":hashlib.sha256(blob).hexdigest(),"size_bytes":len(blob)})
    payload={"schema":SCHEMA,"entries":entries}
    payload["manifest_sha256"]=hashlib.sha256(_canonical(payload)).hexdigest()
    return payload

def verify_artifact_manifest(manifest, root, *, expected_sha256=None):
    if not isinstance(manifest,dict) or manifest.get("schema")!=SCHEMA:
        raise ValueError("unsupported artifact manifest schema")
    supplied=manifest.get("manifest_sha256")
    payload={k:v for k,v in manifest.items() if k!="manifest_sha256"}
    actual=hashlib.sha256(_canonical(payload)).hexdigest()
    if supplied!=actual or (expected_sha256 is not None and expected_sha256!=actual):
        raise ValueError("artifact manifest digest mismatch")
    base=Path(root).resolve(); seen=set()
    for item in manifest.get("entries",[]):
        if not isinstance(item,dict) or set(item)!={"path","sha256","size_bytes"}:
            raise ValueError("malformed artifact manifest entry")
        rel=PurePosixPath(item["path"])
        if rel.is_absolute() or ".." in rel.parts or rel.as_posix() in seen:
            raise ValueError("unsafe or duplicate artifact manifest path")
        seen.add(rel.as_posix()); path=(base/Path(*rel.parts)).resolve()
        if base not in path.parents or not path.is_file(): raise ValueError(f"manifest artifact missing: {rel}")
        blob=path.read_bytes()
        if len(blob)!=item["size_bytes"] or hashlib.sha256(blob).hexdigest()!=item["sha256"]:
            raise ValueError(f"manifest artifact content mismatch: {rel}")
    return {"manifest_sha256":actual,"entries_verified":len(seen),"status":"verified"}
