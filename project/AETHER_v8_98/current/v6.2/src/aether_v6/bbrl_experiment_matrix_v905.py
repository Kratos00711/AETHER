"""Deterministic, fail-closed BBRL experiment matrix and run ledger (v9.05).

This module defines experiment conditions; it does not launch native BBRL jobs.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import os
from pathlib import Path
import random
import re
import tempfile
from typing import Any, Iterable

SCHEMA = "aether.bbrl_experiment_matrix.v905"
STATUS_VALUES = {"PLANNED", "RUNNING", "SUCCEEDED", "FAILED", "TIMED_OUT", "REJECTED"}
_ID_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_.-]{2,127}$")


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _canonical_hash(value: Any) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return hashlib.sha256(raw).hexdigest()


def _safe_id(value: str, field: str = "condition_id") -> str:
    if not isinstance(value, str) or not _ID_RE.fullmatch(value):
        raise ValueError(f"{field} must be 3-128 safe identifier characters")
    return value


@dataclass(frozen=True)
class Condition:
    condition_id: str
    algorithm: str
    environment: str
    prior: str
    parameters: dict[str, Any]
    pair_id: str
    offline_seed: int
    run_seed: int
    input_sha256: str
    prior_sha256: str

    def validate(self) -> None:
        _safe_id(self.condition_id)
        _safe_id(self.pair_id, "pair_id")
        if self.algorithm not in {"BFS3Agent", "BEBAgent"}:
            raise ValueError("algorithm must be BFS3Agent or BEBAgent")
        if not all(isinstance(x, str) and x.strip() for x in (self.environment, self.prior)):
            raise ValueError("environment and prior must be non-empty strings")
        if not isinstance(self.parameters, dict) or not self.parameters:
            raise ValueError("parameters must be a non-empty object")
        if any(isinstance(s, bool) or not isinstance(s, int) or s < 0 for s in (self.offline_seed, self.run_seed)):
            raise ValueError("seeds must be non-negative integers")
        if not re.fullmatch(r"[0-9a-f]{64}", self.input_sha256):
            raise ValueError("input_sha256 must be a lowercase SHA-256 hex digest")
        if not re.fullmatch(r"[0-9a-f]{64}", self.prior_sha256):
            raise ValueError("prior_sha256 must be a lowercase SHA-256 hex digest")
        if self.algorithm == "BFS3Agent":
            if set(self.parameters) != {"K", "C", "D"}:
                raise ValueError("BFS3 parameters must be exactly K, C, D")
            if any(isinstance(self.parameters[k], bool) or not isinstance(self.parameters[k], int) or self.parameters[k] <= 0 for k in ("K", "C", "D")):
                raise ValueError("BFS3 K, C, D must be positive integers")
        else:
            if set(self.parameters) != {"beta"}:
                raise ValueError("BEB parameters must be exactly beta")
            beta = self.parameters["beta"]
            if isinstance(beta, bool) or not isinstance(beta, (int, float)) or not 0 <= beta <= 1e6:
                raise ValueError("BEB beta must be numeric in [0, 1e6]")


def derive_seed(master_seed: int, *labels: str) -> int:
    if isinstance(master_seed, bool) or not isinstance(master_seed, int) or master_seed < 0:
        raise ValueError("master_seed must be a non-negative integer")
    digest = hashlib.sha256((str(master_seed) + "|" + "|".join(labels)).encode()).digest()
    return int.from_bytes(digest[:4], "big")


def make_condition(*, condition_id: str, algorithm: str, environment: str, prior: str,
                   parameters: dict[str, Any], pair_id: str, master_seed: int,
                   input_path: str | Path, prior_path: str | Path) -> Condition:
    c = Condition(condition_id, algorithm, environment, prior, dict(parameters), pair_id,
                  derive_seed(master_seed, pair_id, "offline"),
                  derive_seed(master_seed, pair_id, "run"), sha256_file(input_path),
                  sha256_file(prior_path))
    c.validate()
    return c


def validate_matrix(conditions: Iterable[Condition]) -> list[Condition]:
    items = list(conditions)
    if not items:
        raise ValueError("matrix must contain at least one condition")
    ids = [c.condition_id for c in items]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate condition_id")
    for c in items:
        c.validate()
    # A pair is a matched prior comparison within algorithm/environment/parameters/input.
    pairs: dict[str, list[Condition]] = {}
    for c in items:
        pairs.setdefault(c.pair_id, []).append(c)
    for pair_id, group in pairs.items():
        if len(group) < 2:
            raise ValueError(f"pair {pair_id} must contain at least two conditions")
        priors = [c.prior for c in group]
        if len(priors) != len(set(priors)):
            raise ValueError(f"pair {pair_id} contains duplicate prior labels")
        if len({c.prior_sha256 for c in group}) != len(group):
            raise ValueError(f"pair {pair_id} must identify distinct prior artifacts")
        invariant = {(c.algorithm, c.environment, _canonical_hash(c.parameters), c.offline_seed,
                      c.run_seed, c.input_sha256) for c in group}
        if len(invariant) != 1:
            raise ValueError(f"pair {pair_id} has mismatched algorithm/environment/parameters/seeds/input")
    return items


def randomized_order(conditions: Iterable[Condition], order_seed: int) -> list[str]:
    items = validate_matrix(conditions)
    if isinstance(order_seed, bool) or not isinstance(order_seed, int):
        raise ValueError("order_seed must be an integer")
    ids = [c.condition_id for c in items]
    random.Random(order_seed).shuffle(ids)
    return ids


def build_plan(conditions: Iterable[Condition], *, master_seed: int, order_seed: int) -> dict:
    items = validate_matrix(conditions)
    if isinstance(master_seed, bool) or not isinstance(master_seed, int) or master_seed < 0:
        raise ValueError("master_seed must be non-negative")
    rows = [asdict(c) for c in items]
    return {"schema": SCHEMA, "master_seed": master_seed, "order_seed": order_seed,
            "condition_count": len(rows), "execution_order": randomized_order(items, order_seed),
            "conditions": rows, "plan_sha256": _canonical_hash(rows),
            "status": "PLANNED"}


def write_plan(plan: dict, path: str | Path) -> None:
    if plan.get("schema") != SCHEMA or plan.get("condition_count") != len(plan.get("conditions", [])):
        raise ValueError("invalid plan schema/count")
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(plan, indent=2, sort_keys=True) + "\n"
    fd, tmp = tempfile.mkstemp(prefix=p.name + ".", suffix=".tmp", dir=p.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(payload); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)


def load_plan(path: str | Path) -> dict:
    plan = json.loads(Path(path).read_text(encoding="utf-8"))
    if plan.get("schema") != SCHEMA:
        raise ValueError("unsupported plan schema")
    conditions = [Condition(**row) for row in plan.get("conditions", [])]
    validate_matrix(conditions)
    if plan.get("plan_sha256") != _canonical_hash([asdict(c) for c in conditions]):
        raise ValueError("plan content hash mismatch")
    if plan.get("execution_order") != randomized_order(conditions, plan["order_seed"]):
        raise ValueError("execution order does not match deterministic order seed")
    return plan


def new_run_ledger(plan: dict) -> dict:
    if plan.get("schema") != SCHEMA:
        raise ValueError("invalid plan")
    return {"schema": SCHEMA, "plan_sha256": plan["plan_sha256"],
            "runs": {cid: {"status": "PLANNED", "attempt": 0, "result_sha256": None,
                           "metadata": {}} for cid in plan["execution_order"]}}


def update_run(ledger: dict, condition_id: str, status: str, *, result_path: str | Path | None = None,
               metadata: dict | None = None) -> dict:
    if status not in STATUS_VALUES:
        raise ValueError("unsupported run status")
    if condition_id not in ledger.get("runs", {}):
        raise ValueError("condition is not in run ledger")
    row = ledger["runs"][condition_id]
    if row["status"] in {"SUCCEEDED", "REJECTED"}:
        raise ValueError("terminal admitted/rejected run cannot be overwritten")
    if status == "SUCCEEDED":
        if result_path is None or not Path(result_path).is_file() or Path(result_path).stat().st_size == 0:
            raise ValueError("SUCCEEDED requires a non-empty result artifact")
        row["result_sha256"] = sha256_file(result_path)
    elif result_path is not None:
        raise ValueError("result_path is only accepted for SUCCEEDED")
    row["status"] = status
    row["attempt"] += 1
    row["metadata"] = dict(metadata or {})
    return ledger


def resume_admission(plan: dict, ledger: dict) -> dict:
    if ledger.get("schema") != SCHEMA or ledger.get("plan_sha256") != plan.get("plan_sha256"):
        raise ValueError("run ledger belongs to a different plan")
    expected = set(plan["execution_order"])
    if set(ledger.get("runs", {})) != expected:
        raise ValueError("run ledger condition set is incomplete or contains extras")
    statuses = {cid: ledger["runs"][cid]["status"] for cid in plan["execution_order"]}
    complete = all(s in {"SUCCEEDED", "REJECTED"} for s in statuses.values())
    succeeded = sum(s == "SUCCEEDED" for s in statuses.values())
    rejected = sum(s == "REJECTED" for s in statuses.values())
    return {"admitted": complete and rejected == 0, "complete": complete,
            "condition_count": len(expected), "succeeded": succeeded, "rejected": rejected,
            "pending_or_incomplete": [cid for cid, s in statuses.items() if s not in {"SUCCEEDED", "REJECTED"}],
            "statuses": statuses}


def aggregate_manifest(plan: dict, ledger: dict) -> dict:
    admission = resume_admission(plan, ledger)
    return {"schema": SCHEMA, "plan_sha256": plan["plan_sha256"],
            "condition_count": plan["condition_count"], "execution_order": plan["execution_order"],
            "runs": ledger["runs"], "admission": admission,
            "interpretation": "experiment orchestration manifest; no performance conclusion implied"}


def verify_artifact_bindings(plan: dict, bindings: dict[str, dict[str, str | Path]]) -> dict:
    """Re-hash the exact input and prior files immediately before execution."""
    if plan.get("schema") != SCHEMA:
        raise ValueError("invalid plan schema")
    rows = {row["condition_id"]: row for row in plan.get("conditions", [])}
    if set(bindings) != set(rows):
        raise ValueError("artifact bindings must cover every condition exactly once")
    results = {}
    for cid, row in rows.items():
        binding = bindings[cid]
        if set(binding) != {"input_path", "prior_path"}:
            raise ValueError(f"{cid}: binding requires input_path and prior_path")
        ip, pp = Path(binding["input_path"]), Path(binding["prior_path"])
        if not ip.is_file() or not pp.is_file():
            raise ValueError(f"{cid}: bound artifact is missing")
        ih, ph = sha256_file(ip), sha256_file(pp)
        results[cid] = {"input_path": str(ip), "input_sha256": ih,
                        "prior_path": str(pp), "prior_sha256": ph,
                        "input_match": ih == row["input_sha256"],
                        "prior_match": ph == row["prior_sha256"]}
    admitted = all(r["input_match"] and r["prior_match"] for r in results.values())
    return {"schema": SCHEMA, "plan_sha256": plan["plan_sha256"],
            "admitted": admitted, "conditions": results}
