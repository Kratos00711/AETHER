"""Fail-closed source, panel, run, and execution admission for BBRL v8.61-v8.70.

This module validates supplied artifacts and experiment declarations. It does not
retrieve source, build native code, run experiments, or establish algorithm parity.
"""
from __future__ import annotations
import hashlib, json, math, re
from pathlib import Path
from typing import Any

SCHEMA = "aether.bbrl.source_panel_execution_admission.v861_v870"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")
METHODS = {"BAMCP", "BEB-BBRL", "SBOSS", "BFS3/FSSS"}
EXPECTED_SUPPLEMENTS = {
    "S2": "10.1371/journal.pone.0157088.s002",
    "S3": "10.1371/journal.pone.0157088.s003",
}


def canonical_sha256(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"),
                     ensure_ascii=False, allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build_source_tree_manifest(source_root: str | Path) -> dict:
    """Hash every regular file under a source root; reject symlinks."""
    root = Path(source_root).resolve()
    if not root.is_dir():
        raise ValueError("source_root must be an existing directory")
    entries = []
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise ValueError(f"symlink is not admitted in source tree: {p.relative_to(root)}")
        if p.is_file():
            rel = p.relative_to(root).as_posix()
            entries.append({"path": rel, "size_bytes": p.stat().st_size,
                            "sha256": sha256_file(p)})
    if not entries:
        raise ValueError("source tree contains no regular files")
    body = {"schema": "aether.bbrl.source_tree_manifest.v862", "files": entries}
    body["tree_sha256"] = canonical_sha256(entries)
    return body


def verify_source_archive_record(record: dict, *, source_root: str | Path | None = None, archive_path: str | Path | None = None) -> dict:
    """Verify declared immutable source identity and, optionally, extracted tree."""
    errors, warnings = [], []
    if not isinstance(record, dict):
        raise TypeError("source record must be an object")
    repo = record.get("repository")
    if repo != "https://github.com/mcastron/BBRL":
        errors.append("repository must identify the canonical mcastron/BBRL repository")
    commit = record.get("commit_sha")
    if not isinstance(commit, str) or not COMMIT_RE.fullmatch(commit):
        errors.append("commit_sha must be a full lowercase 40-character immutable commit SHA")
    archive_hash = record.get("archive_sha256")
    if not isinstance(archive_hash, str) or not SHA256_RE.fullmatch(archive_hash):
        errors.append("archive_sha256 must be a lowercase SHA-256 digest")
    if record.get("archive_ref") != commit:
        errors.append("archive_ref must equal the immutable commit SHA")
    if record.get("license") != "GPL-2.0":
        errors.append("license must be explicitly recorded as GPL-2.0")
    lic_hash = record.get("license_file_sha256")
    if not isinstance(lic_hash, str) or not SHA256_RE.fullmatch(lic_hash):
        errors.append("license_file_sha256 must be a lowercase SHA-256 digest")
    if record.get("branch_only") is True:
        errors.append("mutable branch-only source snapshots are not admitted")
    if archive_path is not None and not errors:
        ap = Path(archive_path)
        if not ap.is_file():
            errors.append("source archive bytes are not present")
        elif sha256_file(ap) != archive_hash:
            errors.append("source archive SHA-256 does not match declared archive_sha256")
    elif archive_path is None:
        warnings.append("source archive bytes were not supplied; archive hash is metadata-only")
    tree = None
    if source_root is not None and not errors:
        tree = build_source_tree_manifest(source_root)
        declared_tree = record.get("tree_sha256")
        if declared_tree != tree["tree_sha256"]:
            errors.append("extracted source tree digest does not match declared tree_sha256")
        # Require the exact license bytes to be represented in the extracted tree.
        license_paths = [x for x in tree["files"] if Path(x["path"]).name.lower() in {"license", "license.txt", "copying"}]
        if not license_paths:
            errors.append("no license file found in extracted source tree")
        elif lic_hash not in {x["sha256"] for x in license_paths}:
            errors.append("license_file_sha256 does not match any extracted license file")
    elif source_root is None:
        warnings.append("source tree bytes were not supplied; metadata-only validation cannot establish source acquisition")
    return {"schema": SCHEMA, "artifact": "native_source", "valid": not errors,
            "errors": errors, "warnings": warnings, "tree_manifest": tree,
            "source_identity_verified": not errors and source_root is not None}


def verify_supplement_records(records: list[dict], *, base_dir: str | Path) -> dict:
    """Verify S2/S3 DOI identity and exact local PDF bytes."""
    if not isinstance(records, list):
        raise TypeError("supplement records must be a list")
    root = Path(base_dir)
    errors, verified = [], {}
    for role, doi in EXPECTED_SUPPLEMENTS.items():
        matches = [r for r in records if isinstance(r, dict) and r.get("role") == role]
        if len(matches) != 1:
            errors.append(f"{role}: exactly one record is required")
            continue
        r = matches[0]
        if r.get("doi") != doi:
            errors.append(f"{role}: DOI mismatch")
        path = r.get("path")
        digest = r.get("sha256")
        if not isinstance(path, str) or not path:
            errors.append(f"{role}: local path is required")
            continue
        if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
            errors.append(f"{role}: lowercase SHA-256 is required")
            continue
        p = (root / path).resolve()
        try:
            p.relative_to(root.resolve())
        except ValueError:
            errors.append(f"{role}: path escapes base_dir")
            continue
        if not p.is_file():
            errors.append(f"{role}: exact PDF bytes are not present")
            continue
        actual = sha256_file(p)
        if actual != digest:
            errors.append(f"{role}: PDF SHA-256 mismatch")
            continue
        if p.suffix.lower() != ".pdf":
            errors.append(f"{role}: supplement artifact must be a PDF")
            continue
        with p.open("rb") as pdf_file:
            pdf_header = pdf_file.read(5)
        if p.stat().st_size < 8 or pdf_header != b"%PDF-":
            errors.append(f"{role}: file does not have a PDF header")
            continue
        if r.get("media_type") != "application/pdf":
            errors.append(f"{role}: media_type must be application/pdf")
            continue
        verified[role] = {"doi": doi, "path": path, "sha256": actual,
                          "size_bytes": p.stat().st_size}
    extra = sorted({r.get("role") for r in records if isinstance(r, dict)} - set(EXPECTED_SUPPLEMENTS))
    if extra:
        errors.append("unexpected supplement roles: " + ", ".join(extra))
    return {"valid": not errors, "errors": errors, "verified": verified,
            "all_supplements_verified": not errors and set(verified) == set(EXPECTED_SUPPLEMENTS)}


def validate_panel_split(panel: dict) -> dict:
    """Require unique MDP identities and disjoint tuning/confirmatory panels."""
    if not isinstance(panel, dict):
        raise TypeError("panel must be an object")
    errors = []
    tuning = panel.get("tuning_mdp_ids")
    confirm = panel.get("confirmatory_mdp_ids")
    if not isinstance(tuning, list) or not tuning:
        errors.append("tuning_mdp_ids must be a nonempty list")
        tuning = []
    if not isinstance(confirm, list) or not confirm:
        errors.append("confirmatory_mdp_ids must be a nonempty list")
        confirm = []
    if any(not isinstance(x, str) or not x.strip() for x in tuning + confirm):
        errors.append("MDP identifiers must be nonempty strings")
    tuning_valid = [x for x in tuning if isinstance(x, str) and x.strip()]
    confirm_valid = [x for x in confirm if isinstance(x, str) and x.strip()]
    if len(set(tuning_valid)) != len(tuning_valid):
        errors.append("duplicate MDP identifiers in tuning panel")
    if len(set(confirm_valid)) != len(confirm_valid):
        errors.append("duplicate MDP identifiers in confirmatory panel")
    overlap = sorted(set(tuning_valid) & set(confirm_valid))
    if overlap:
        errors.append("tuning and confirmatory panels overlap: " + ", ".join(overlap))
    digest = canonical_sha256({"tuning": sorted(tuning_valid), "confirmatory": sorted(confirm_valid)})
    declared = panel.get("panel_split_sha256")
    if declared is not None and declared != digest:
        errors.append("panel_split_sha256 does not match canonical panel identity")
    return {"valid": not errors, "errors": errors, "panel_split_sha256": digest,
            "n_tuning_mdps": len(tuning), "n_confirmatory_mdps": len(confirm),
            "overlap_count": len(overlap)}


def validate_run_records(records: list[dict], *, mode: str, required_methods: set[str] | None = None) -> dict:
    """Validate MDP pairing and one-trajectory historical design."""
    if mode not in {"historical_bbrl", "aether_budget_matched"}:
        raise ValueError("unsupported comparison mode")
    if not isinstance(records, list) or not records:
        raise ValueError("records must be a nonempty list")
    methods = required_methods or METHODS
    errors, seen_rows, method_mdps = [], set(), {m: set() for m in methods}
    method_mdp_trajectories = {}
    for i, r in enumerate(records):
        if not isinstance(r, dict):
            errors.append(f"record {i}: not an object"); continue
        m, mdp, traj = r.get("method"), r.get("mdp_id"), r.get("trajectory_id")
        if m not in methods: errors.append(f"record {i}: unsupported or undeclared method")
        if not isinstance(mdp, str) or not mdp.strip(): errors.append(f"record {i}: invalid mdp_id")
        if not isinstance(traj, str) or not traj.strip(): errors.append(f"record {i}: invalid trajectory_id")
        ret = r.get("return")
        if isinstance(ret, bool) or not isinstance(ret, (int, float)) or not math.isfinite(ret):
            errors.append(f"record {i}: return must be finite numeric")
        if m not in methods or not isinstance(mdp, str) or not isinstance(traj, str):
            continue
        row_key = (m, mdp, traj)
        if row_key in seen_rows:
            errors.append(f"duplicate method/MDP/trajectory identity: {m}/{mdp}/{traj}")
        seen_rows.add(row_key)
        if mode == "historical_bbrl" and mdp in method_mdps[m]:
            errors.append(f"duplicate method/MDP row in historical one-trajectory design: {m}/{mdp}")
        method_mdps[m].add(mdp)
        method_mdp_trajectories.setdefault((m, mdp), set()).add(traj)
    nonempty = {m: ids for m, ids in method_mdps.items() if ids}
    if len(nonempty) != len(methods):
        errors.append("one or more required methods have no records")
    if nonempty:
        base_method = sorted(nonempty)[0]
        for m, ids in nonempty.items():
            if ids != nonempty[base_method]:
                errors.append(f"MDP panel mismatch between {base_method} and {m}")
    if mode == "historical_bbrl":
        for r in records:
            if isinstance(r, dict) and r.get("replicate_count", 1) != 1:
                errors.append("historical BBRL mode requires one trajectory per sampled MDP")
                break
    return {"valid": not errors, "errors": errors, "mode": mode,
            "methods": sorted(nonempty), "mdp_counts": {m: len(ids) for m, ids in nonempty.items()},
            "paired_mdp_count": len(set.intersection(*nonempty.values())) if nonempty else 0,
            "interpretation": "record-integrity check only; not evidence of algorithm correctness or experiment authorization"}


def validate_configuration_freeze(record: dict, panel: dict) -> dict:
    """Ensure selected configuration is frozen before confirmatory outcomes exist."""
    errors = []
    if not isinstance(record, dict):
        raise TypeError("configuration record must be an object")
    digest = record.get("configuration_sha256")
    if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
        errors.append("configuration_sha256 must be lowercase SHA-256")
    if record.get("selection_panel") != "tuning":
        errors.append("configuration must be selected using the tuning panel only")
    if record.get("confirmatory_outcomes_accessed") is not False:
        errors.append("configuration freeze requires explicit confirmatory_outcomes_accessed=false")
    if record.get("frozen") is not True:
        errors.append("configuration must be marked frozen")
    timestamp = record.get("freeze_timestamp_utc")
    if not isinstance(timestamp, str) or not timestamp.endswith("Z"):
        errors.append("freeze_timestamp_utc must be an explicit UTC timestamp ending in Z")
    else:
        from datetime import datetime
        try:
            datetime.fromisoformat(timestamp[:-1] + "+00:00")
        except ValueError:
            errors.append("freeze_timestamp_utc must be a valid ISO-8601 timestamp")
    split = validate_panel_split(panel)
    if not split["valid"]:
        errors.extend("panel: " + e for e in split["errors"])
    if record.get("panel_split_sha256") != split["panel_split_sha256"]:
        errors.append("configuration freeze must bind to the exact panel split digest")
    return {"valid": not errors, "errors": errors, "configuration_sha256": digest,
            "panel_split_sha256": split["panel_split_sha256"]}


def validate_resource_records(records: list[dict], *, mode: str) -> dict:
    """Check timing semantics without conflating retrospective and enforced budgets."""
    errors = []
    if mode not in {"historical_bbrl", "aether_budget_matched"}:
        raise ValueError("unsupported comparison mode")
    if not isinstance(records, list) or not records:
        raise ValueError("resource records must be a nonempty list")
    required = ("offline_seconds", "online_seconds", "peak_rss_bytes")
    budgets = set()
    for i, r in enumerate(records):
        if not isinstance(r, dict):
            errors.append(f"record {i}: not an object"); continue
        for k in required:
            x = r.get(k)
            if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or x < 0:
                errors.append(f"record {i}: {k} must be finite and nonnegative")
        if mode == "historical_bbrl" and r.get("agent_side_budget_enforced") is True:
            errors.append(f"record {i}: historical BBRL protocol must not claim agent-side hard budget")
        if mode == "aether_budget_matched":
            if r.get("agent_side_budget_enforced") is not True:
                errors.append(f"record {i}: prospective matched mode requires enforced budget")
            b = r.get("budget_units")
            if isinstance(b, bool) or not isinstance(b, (int, float)) or not math.isfinite(b) or b <= 0:
                errors.append(f"record {i}: positive budget_units required")
            else:
                budgets.add(float(b))
    if mode == "aether_budget_matched" and len(budgets) > 1:
        errors.append("all methods must use the same declared budget_units for a matched-budget panel")
    return {"valid": not errors, "errors": errors, "mode": mode,
            "common_budget_units": next(iter(budgets)) if len(budgets) == 1 else None,
            "interpretation": "resource record validation only; no measurement accuracy is inferred"}


def build_execution_admission(*, source_audit: dict, supplement_audit: dict,
                              panel_audit: dict, run_audit: dict,
                              config_audit: dict, resource_audit: dict,
                              native_build: dict | None = None) -> dict:
    """Compose independent audits; never auto-promote research gates."""
    components = {"source": source_audit, "supplements": supplement_audit,
                  "panel": panel_audit, "runs": run_audit,
                  "configuration": config_audit, "resources": resource_audit}
    failures = [name for name, item in components.items()
                if not isinstance(item, dict) or item.get("valid") is not True]
    if isinstance(source_audit, dict) and source_audit.get("source_identity_verified") is not True:
        failures.append("source_identity_verified")
    if isinstance(supplement_audit, dict) and supplement_audit.get("all_supplements_verified") is not True:
        failures.append("supplement_bytes_verified")
    native_ok = isinstance(native_build, dict) and native_build.get("build_verified") is True \
        and isinstance(native_build.get("binary_sha256"), str) \
        and SHA256_RE.fullmatch(native_build.get("binary_sha256", "")) is not None \
        and native_build.get("source_commit") == (source_audit.get("commit_sha") if isinstance(source_audit, dict) else None)
    if not native_ok:
        failures.append("native_build")
    return {"schema": SCHEMA, "admission": "READY_FOR_MANUAL_REVIEW" if not failures else "BLOCKED",
            "failed_components": failures, "native_build_verified": native_ok,
            "execution_authorized": False, "experiment_executed": False,
            "claims": {"source_conformance": False, "native_parity": False,
                       "confirmatory_evidence": False, "gate_promotion": False},
            "interpretation": "Admission checks are prerequisites only; manual review and explicit authorization remain mandatory."}
