"""Fail-closed admission checks for native BBRL BEB smoke runs (v9.04)."""
from __future__ import annotations
import hashlib
from pathlib import Path

SCHEMA = "aether.bbrl_native_beb_smoke.v904"
REQUIRED_STAGES = ("offline", "agent_decompression", "experiment", "result_decompression")

def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def validate_beb_parameters(agent: str, params: dict) -> dict:
    if agent != "BEBAgent":
        raise ValueError("v9.04 native smoke admits BEBAgent only")
    if set(params) != {"beta"}:
        raise ValueError("BEBAgent requires exactly beta")
    beta = params["beta"]
    if isinstance(beta, bool) or not isinstance(beta, (int, float)):
        raise ValueError("beta must be numeric")
    if beta < 0 or beta > 1e6:
        raise ValueError("beta outside registered safety range [0, 1e6]")
    return {"agent": agent, "beta": float(beta)}

def admit_native_beb(*, agent: str, params: dict, stage_exit_codes: dict,
                     parsed: dict, expected_mdp_count: int, expected_horizon: int,
                     expected_gamma: float, artifact_paths: dict[str, str | Path]) -> dict:
    normalized = validate_beb_parameters(agent, params)
    if set(stage_exit_codes) != set(REQUIRED_STAGES):
        raise ValueError("stage exit-code ledger must contain exactly the four native stages")
    stages_ok = all(stage_exit_codes[s] == 0 for s in REQUIRED_STAGES)
    structural = {
        "mdp_count": parsed.get("mdp_count") == expected_mdp_count,
        "reward_vector_count": parsed.get("rlist_count") == expected_mdp_count,
        "next_mdp": parsed.get("next_mdp") == expected_mdp_count,
        "reward_lengths": parsed.get("reward_lengths") == [expected_horizon] * expected_mdp_count,
        "gamma": parsed.get("gamma") == expected_gamma,
        "horizon": parsed.get("horizon") == expected_horizon,
        "safe_simulations": parsed.get("safe_simulations") is True,
        "trailing_bytes": parsed.get("trailing_bytes") == 0,
    }
    artifacts = {}
    for label, path in artifact_paths.items():
        p = Path(path)
        artifacts[label] = {"exists": p.is_file(), "bytes": p.stat().st_size if p.is_file() else None,
                            "sha256": sha256_file(p) if p.is_file() else None}
    artifacts_ok = bool(artifacts) and all(x["exists"] and x["bytes"] > 0 for x in artifacts.values())
    admitted = stages_ok and all(structural.values()) and artifacts_ok
    return {"schema": SCHEMA, "classification": "NATIVE_SINGLE_CONDITION_PLUMBING_SMOKE_ONLY",
            "agent": normalized["agent"], "parameters": normalized,
            "stage_exit_codes": dict(stage_exit_codes), "stages_ok": stages_ok,
            "structural_checks": structural, "artifacts": artifacts,
            "artifacts_ok": artifacts_ok, "admitted": admitted,
            "interpretation": "plumbing validation only; not comparative or paper-level evidence"}
