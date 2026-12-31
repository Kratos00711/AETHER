"""Fail-closed evidence admission for the v9.02 native BBRL smoke run."""
from __future__ import annotations
import hashlib, json
from pathlib import Path

REQUIRED = {
    "mdp_count": 30,
    "rlist_count": 30,
    "next_mdp": 30,
    "gamma": 0.95,
    "horizon": 250,
    "safe_simulations": True,
    "trailing_bytes": 0,
}


def sha256_file(path: str | Path) -> str:
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(p)
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_parsed_result(parsed: dict) -> dict:
    checks = {k: parsed.get(k) == v for k, v in REQUIRED.items() if k != "gamma"}
    checks["gamma"] = isinstance(parsed.get("gamma"), (int, float)) and abs(parsed["gamma"] - 0.95) <= 1e-12
    lengths = parsed.get("reward_lengths")
    checks["reward_lengths"] = isinstance(lengths, list) and len(lengths) == 30 and all(x == 250 for x in lengths)
    vectors = parsed.get("reward_vectors")
    checks["reward_vectors"] = isinstance(vectors, list) and len(vectors) == 30 and all(isinstance(x, list) and len(x) == 250 for x in vectors)
    return {"checks": checks, "admitted": bool(checks) and all(checks.values())}


def build_artifact_record(root: str | Path, relative_paths: list[str]) -> dict:
    base = Path(root).resolve()
    records = []
    for rel in relative_paths:
        p = (base / rel).resolve()
        if base not in p.parents:
            raise ValueError(f"artifact escapes evidence root: {rel}")
        records.append({"path": rel, "bytes": p.stat().st_size, "sha256": sha256_file(p)})
    return {"root": str(base), "artifacts": records, "all_present": len(records) == len(relative_paths)}


def admit_smoke(parsed: dict, commands: list[dict], artifacts: dict) -> dict:
    result = validate_parsed_result(parsed)
    command_checks = {
        "four_stages_recorded": len(commands) == 4,
        "all_exit_zero": all(c.get("exit_code") == 0 and not c.get("timed_out", False) for c in commands),
    }
    artifact_check = artifacts.get("all_present") is True and bool(artifacts.get("artifacts"))
    checks = {**result["checks"], **command_checks, "artifact_manifest_present": artifact_check}
    return {"checks": checks, "admitted": all(checks.values()), "classification": "NATIVE_SINGLE_CONDITION_PLUMBING_SMOKE_ONLY"}
