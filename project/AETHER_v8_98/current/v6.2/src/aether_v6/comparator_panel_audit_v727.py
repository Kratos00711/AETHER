"""Contract-bound matched comparator panel audit (v7.27).

This composes the draft contract with ResourceRecord panel checks. It is a
development eligibility audit only; it cannot freeze preregistration or launch
confirmatory experiments.
"""
from __future__ import annotations

from typing import Mapping, Sequence
import hashlib
import json
from datetime import datetime

from .bmps_resource_accounting_v664 import ResourceCaps, ResourceRecord, audit_matched_comparison
from .evaluation_contract_v719 import verify_preregistration_contract



def validate_converted_work_record(record, records: Sequence[ResourceRecord], *, artifact_root=None) -> dict[str, object]:
    """Validate a separately reviewed rational conversion between native counters.

    The record is evidence supplied by the study team; this function checks its
    structure and arithmetic, not the truth or independence of the review.
    """
    if not isinstance(record, Mapping):
        raise TypeError("converted_work_record must be a mapping")
    required = {"schema", "review_status", "reviewer", "reviewed_at", "review_basis",
                "independence_statement", "common_work_unit", "methods"}
    if not required.issubset(record):
        raise ValueError(f"converted-work record missing fields: {sorted(required-set(record))}")
    schema = record.get("schema")
    if schema not in {"aether.converted-work.v1", "aether.converted-work.v2", "aether.converted-work.v3"}:
        raise ValueError("unsupported converted-work record schema")
    if schema in {"aether.converted-work.v2", "aether.converted-work.v3"}:
        reviewer_identity = record.get("reviewer_identity")
        if not isinstance(reviewer_identity, str) or not reviewer_identity.strip():
            raise ValueError("converted-work v2 reviewer_identity must be non-empty")
    if record.get("review_status") != "independently_reviewed":
        raise ValueError("converted-work record must be marked independently_reviewed")
    for field in ("reviewer", "review_basis", "independence_statement", "common_work_unit"):
        value = record.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"converted-work {field} must be non-empty")
    try:
        reviewed_at = datetime.fromisoformat(str(record["reviewed_at"]).replace("Z", "+00:00"))
        if reviewed_at.tzinfo is None or reviewed_at.utcoffset() is None:
            raise ValueError("timezone offset is required")
    except Exception as exc:
        raise ValueError("converted-work reviewed_at must be timezone-aware ISO-8601") from exc
    if not isinstance(record.get("cost_model_id"), str) or not record["cost_model_id"].strip():
        raise ValueError("converted-work cost_model_id must be non-empty")
    methods = record.get("methods")
    if not isinstance(methods, list):
        raise ValueError("converted-work methods must be a list")
    by_id = {}
    for item in methods:
        if not isinstance(item, Mapping):
            raise ValueError("converted-work method entries must be mappings")
        method_id = item.get("method_id")
        if not isinstance(method_id, str) or not method_id or method_id in by_id:
            raise ValueError("converted-work method IDs must be non-empty and unique")
        for field in ("native_work_unit", "calibration_basis"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                raise ValueError(f"converted-work {field} must be non-empty")
        for field in ("numerator", "denominator"):
            value = item.get(field)
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f"converted-work {field} must be a positive integer")
        digest = item.get("evidence_sha256")
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError("converted-work evidence_sha256 must be lowercase SHA-256")
        if schema in {"aether.converted-work.v2", "aether.converted-work.v3"}:
            artifact = item.get("evidence_artifact_path")
            if not isinstance(artifact, str) or not artifact.strip():
                raise ValueError("converted-work v2 evidence_artifact_path must be non-empty")
            from pathlib import PurePosixPath, Path
            artifact_path = PurePosixPath(artifact)
            if artifact_path.is_absolute() or ".." in artifact_path.parts:
                raise ValueError("converted-work evidence_artifact_path must be a safe relative path")
            if schema == "aether.converted-work.v3":
                manifest_path = record.get("artifact_manifest_path")
                manifest_digest = record.get("artifact_manifest_sha256")
                if not isinstance(manifest_path, str) or not manifest_path.strip():
                    raise ValueError("converted-work v3 artifact_manifest_path must be non-empty")
                if not isinstance(manifest_digest, str) or len(manifest_digest) != 64 or any(c not in "0123456789abcdef" for c in manifest_digest):
                    raise ValueError("converted-work v3 artifact_manifest_sha256 must be lowercase SHA-256")
                if artifact_root is None:
                    raise ValueError("converted-work v3 requires artifact_root for manifest verification")
                from pathlib import Path as _Path, PurePosixPath as _PurePosixPath
                import json as _json
                mp = _PurePosixPath(manifest_path)
                if mp.is_absolute() or ".." in mp.parts:
                    raise ValueError("converted-work artifact_manifest_path must be safe and relative")
                base = _Path(artifact_root).resolve(); manifest_file = (base / _Path(*mp.parts)).resolve()
                if base not in manifest_file.parents or not manifest_file.is_file():
                    raise ValueError("converted-work artifact manifest is missing or outside artifact_root")
                manifest = _json.loads(manifest_file.read_text(encoding="utf-8"))
                from .artifact_manifest_v737 import verify_artifact_manifest
                verify_artifact_manifest(manifest, base, expected_sha256=manifest_digest)
                indexed = {entry["path"]: entry["sha256"] for entry in manifest["entries"]}
                if indexed.get(artifact_path.as_posix()) != digest:
                    raise ValueError("converted-work evidence artifact is not bound by the declared manifest")
            if artifact_root is not None:
                root = Path(artifact_root).resolve()
                resolved = (root / Path(*artifact_path.parts)).resolve()
                if root not in resolved.parents and resolved != root:
                    raise ValueError("converted-work evidence artifact escapes artifact_root")
                if not resolved.is_file():
                    raise ValueError(f"converted-work evidence artifact is missing: {artifact}")
                import hashlib as _hashlib
                actual = _hashlib.sha256(resolved.read_bytes()).hexdigest()
                if actual != digest:
                    raise ValueError(f"converted-work evidence artifact digest mismatch: {artifact}")
        by_id[method_id] = item
    validated = [r.validate() for r in records]
    expected = {r.method_id for r in validated}
    if set(by_id) != expected:
        raise ValueError("converted-work method roster must exactly match panel records")
    counts = {}
    for item in validated:
        spec = by_id[item.method_id]
        if spec["native_work_unit"] != item.native_work_unit:
            raise ValueError(f"{item.method_id}: converted-work native unit mismatch")
        numerator, denominator = spec["numerator"], spec["denominator"]
        scaled = item.native_work_count * numerator
        if scaled % denominator:
            raise ValueError(f"{item.method_id}: converted work count is not an exact integer")
        counts[item.method_id] = scaled // denominator
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return {"common_work_unit": record["common_work_unit"], "converted_work_counts": counts,
            "record_sha256": hashlib.sha256(canonical).hexdigest(),
            "review_status": record["review_status"], "reviewer": record["reviewer"],
            "provenance_schema": schema,
            "reviewer_identity": record.get("reviewer_identity"),
            "artifact_paths_bound": schema in {"aether.converted-work.v2", "aether.converted-work.v3"},
            "artifact_presence_verified": bool(schema in {"aether.converted-work.v2", "aether.converted-work.v3"} and artifact_root is not None),
            "artifact_manifest_bound": schema == "aether.converted-work.v3"}


def audit_contract_record(contract, record: ResourceRecord) -> dict[str, object]:
    """Check one completed method record against its declared draft contract entry."""
    verify_preregistration_contract(contract)
    if not isinstance(record, ResourceRecord):
        raise TypeError("record must be a ResourceRecord")
    record.validate()
    methods = contract.get("methods")
    if not isinstance(methods, list):
        raise ValueError("contract methods must be a list")
    matches = [
        item for item in methods
        if isinstance(item, dict) and item.get("method_id") == record.method_id
    ]
    if len(matches) != 1:
        raise ValueError(f"method_id {record.method_id!r} must occur exactly once in contract")
    spec = matches[0]
    # Core comparator identity is mandatory. Additional run-identity fields
    # are checked whenever the contract declares them; older draft contracts
    # remain readable, but cannot claim these stronger identity guarantees.
    for field in ("budget_mode", "evaluation_world_manifest_sha256", "native_work_unit",
                  "condition_id", "test_seed_block", "test_seed_manifest_sha256",
                  "software_fingerprint", "algorithm_seed"):
        if field not in spec or spec.get(field) is None:
            if field in {"budget_mode", "evaluation_world_manifest_sha256", "native_work_unit"}:
                expected = spec.get(field)
            else:
                continue
        else:
            expected = spec.get(field)
        actual = getattr(record, field)
        if expected != actual:
            raise ValueError(
                f"{record.method_id}: ResourceRecord {field} does not match contract "
                f"({actual!r} != {expected!r})"
            )
    expected_hardware = spec.get("hardware_fingerprint")
    if expected_hardware is not None and record.hardware_fingerprint != expected_hardware:
        raise ValueError(f"{record.method_id}: hardware_fingerprint does not match contract")
    expected_clock = spec.get("wallclock_measurement_method")
    if expected_clock is not None and record.wallclock_measurement_method != expected_clock:
        raise ValueError(
            f"{record.method_id}: wallclock_measurement_method does not match contract "
            f"({record.wallclock_measurement_method!r} != {expected_clock!r})"
        )
    if record.budget_mode == "equal_wallclock" and not record.wallclock_measurement_method:
        raise ValueError(
            f"{record.method_id}: equal_wallclock contract requires recorded "
            "wallclock_measurement_method"
        )
    return {
        "method_id": record.method_id,
        "contract_method_match": True,
        "budget_mode": record.budget_mode,
        "native_work_unit": record.native_work_unit,
        "wallclock_measurement_method": record.wallclock_measurement_method,
        "condition_id": record.condition_id,
        "test_seed_block": record.test_seed_block,
        "test_seed_manifest_sha256": record.test_seed_manifest_sha256,
        "software_fingerprint": record.software_fingerprint,
        "algorithm_seed": record.algorithm_seed,
    }

def audit_contract_panel(
    contract,
    records: Sequence[ResourceRecord],
    *,
    required_fields: Sequence[str],
    caps: ResourceCaps,
    converted_work_record: Mapping[str, object] | None = None,
    artifact_root=None,
) -> dict[str, object]:
    """Audit a complete panel against the exact methods declared in a draft contract."""
    verify_preregistration_contract(contract)
    methods = contract.get("methods")
    if not isinstance(methods, list) or len(methods) < 2:
        raise ValueError("contract must declare at least two methods")
    specs = {}
    for spec in methods:
        if not isinstance(spec, dict):
            raise ValueError("contract method entries must be mappings")
        method_id = spec.get("method_id")
        if not isinstance(method_id, str) or not method_id.strip() or method_id in specs:
            raise ValueError("contract method IDs must be non-empty and unique")
        specs[method_id] = spec

    validated = [record.validate() for record in records]
    record_ids = [record.method_id for record in validated]
    expected_ids = list(specs)
    if len(set(record_ids)) != len(record_ids):
        raise ValueError("exactly one aggregate record per method is required per panel")
    missing = sorted(set(expected_ids) - set(record_ids))
    unexpected = sorted(set(record_ids) - set(expected_ids))
    if missing or unexpected:
        raise ValueError(f"method roster mismatch: missing={missing}, unexpected={unexpected}")

    for record in validated:
        audit_contract_record(contract, record)

    units = {record.native_work_unit for record in validated}
    mode = validated[0].budget_mode
    conversion_audit = None
    converted_unit = None
    converted_counts = None
    if mode in {"equal_simulation", "joint_cap"} and len(units) > 1:
        if converted_work_record is None:
            raise ValueError(
                "heterogeneous native units under equal_simulation/joint_cap require an "
                "independently reviewed converted-work record"
            )
        contract_cost_models = {specs[mid].get("cost_model_id") for mid in expected_ids}
        if len(contract_cost_models) != 1 or None in contract_cost_models:
            raise ValueError("heterogeneous-unit conversion requires one shared contract cost_model_id")
        if converted_work_record.get("cost_model_id") != next(iter(contract_cost_models)):
            raise ValueError("converted-work cost_model_id does not match the contract")
        if converted_work_record.get("schema") in {"aether.converted-work.v2", "aether.converted-work.v3"} and artifact_root is None:
            raise ValueError("converted-work v2 panel audit requires artifact_root for evidence-file verification")
        conversion_audit = validate_converted_work_record(converted_work_record, validated, artifact_root=artifact_root)
        converted_unit = conversion_audit["common_work_unit"]
        converted_counts = conversion_audit["converted_work_counts"]
    elif converted_work_record is not None:
        raise ValueError("converted-work record supplied for a homogeneous or non-simulation panel")

    panel = audit_matched_comparison(
        validated,
        required_fields=required_fields,
        caps=caps,
        expected_method_ids=expected_ids,
        converted_work_unit=converted_unit,
        converted_work_counts=converted_counts,
    )
    return {
        "schema": "aether.contract-panel-audit.v728",
        "status": panel["status"],
        "eligible": panel["eligible"],
        "contract_id": contract.get("contract_id"),
        "contract_sha256": contract.get("contract_sha256"),
        "contract_status": "draft_not_frozen",
        "confirmatory_authorized": False,
        "panel_audit": panel,
        "converted_work_audit": conversion_audit,
        "interpretation": (
            "This checks exact method roster, per-method declared native units, "
            "budget mode, evaluation-world manifest, shared test-seed parity, and "
            "declared resource caps. It is development eligibility only, not "
            "scientific validation or confirmatory authorization."
        ),
    }
