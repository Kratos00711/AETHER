"""Fail-closed local BBRL source bundle audit (v8.81).

This composes existing safe intake, lexical source and build-system audits. It
never treats a user-supplied commit label as proof of upstream provenance and
never executes CMake, a compiler, or native BBRL.
"""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from .bayes_rl_bbrl_source_intake_v871 import (
    COMMIT_RE, build_tree_manifest, extract_source_zip, sha256_file, verify_license,
)
from .bayes_rl_bbrl_source_audit_v788 import audit_source_tree
from .bayes_rl_bbrl_build_recon_v789 import audit_build_system
from .bayes_rl_bbrl_native_conformance_v811 import build_native_conformance_plan

SCHEMA = "aether.bbrl.local_source_conformance.v881"


def _load_json(path: str | Path | None) -> dict[str, Any] | None:
    if path is None:
        return None
    obj = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(obj, dict):
        raise ValueError("intake record must be a JSON object")
    return obj


def _intake_binds_archive(record: dict[str, Any] | None, archive_sha: str,
                          tree_sha: str) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not record:
        return False, ["no acquisition intake record supplied"]
    if record.get("valid_artifact_intake") is not True:
        errors.append("intake record does not declare valid_artifact_intake=true")
    if not COMMIT_RE.fullmatch(str(record.get("commit_sha", ""))):
        errors.append("intake record lacks a full lowercase commit SHA")
    if record.get("archive_sha256") != archive_sha:
        errors.append("intake record archive SHA-256 does not match supplied archive")
    tm = record.get("tree_manifest")
    if not isinstance(tm, dict) or tm.get("tree_sha256") != tree_sha:
        errors.append("intake record tree digest does not match extracted source tree")
    retrieval = record.get("retrieval")
    if not isinstance(retrieval, dict) or not all(retrieval.get(k) for k in
            ("release_api_url", "commit_api_url", "archive_url", "retrieved_at_utc")):
        errors.append("intake record lacks complete release/commit/archive retrieval provenance")
    return not errors, errors


def audit_local_bundle(*, source_archive: str | Path, output_dir: str | Path,
                       intake_record_path: str | Path | None = None,
                       s2_pdf: str | Path | None = None,
                       s3_pdf: str | Path | None = None) -> dict:
    archive = Path(source_archive)
    if not archive.is_file():
        raise FileNotFoundError(f"source archive not found: {archive}")
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    intake = _load_json(intake_record_path)
    archive_sha = sha256_file(archive)

    with TemporaryDirectory(prefix="aether_bbrl_v881_") as td:
        root = Path(td) / "source"
        extraction = extract_source_zip(archive, root)
        tree = build_tree_manifest(root)
        license_audit = verify_license(root)
        source_audit = audit_source_tree(root, out / "source_lexical_audit")
        build_audit = audit_build_system(root, out / "build_recon")

        symbol_names = {x.get("symbol") for x in source_audit.get("symbol_hits", [])}
        # BBRL source naming may differ; preserve exact lexical observations.
        required = {"BFS3Agent", "SBOSSAgent", "BEBAgent"}
        found = sorted(required & symbol_names)
        missing = sorted(required - symbol_names)
        cmake_files = [x for x in build_audit.get("build_files", [])
                       if x.get("kind") == "cmake" and x.get("path", "").lower().endswith("cmakelists.txt")]
        cmake_targets = build_audit.get("cmake_dependency_and_target_references", [])
        provenance_ok, provenance_errors = _intake_binds_archive(intake, archive_sha, tree["tree_sha256"])
        commit = intake.get("commit_sha") if provenance_ok and intake else None

        parser_hits = source_audit.get("option_hits", [])
        delta_hits = [x for x in parser_hits if x.get("option") == "--delta"]
        c_hits = [x for x in parser_hits if x.get("option") == "--C"]
        source_contract = {
            "required_agent_class_names": sorted(required),
            "found_agent_class_names": found,
            "missing_agent_class_names": missing,
            "delta_option_occurrences": delta_hits,
            "capital_c_option_occurrences": c_hits,
            "cmake_lists_files": cmake_files,
            "cmake_lexical_references": cmake_targets,
            "interpretation": "lexical navigation only; no parser binding or algorithm semantics certified",
        }
        source_evidence = {
            "source_snapshot_verified": provenance_ok,
            "source_commit": commit,
            "license_text_verified": license_audit.get("valid") is True,
            "cmake_graph_available": bool(cmake_files),
            "all_three_agent_classes_found": not missing,
        }
        plan = build_native_conformance_plan(source_audit=source_evidence,
                                             parser_source_evidence=None)
        supplement_status = {}
        if s2_pdf is not None or s3_pdf is not None:
            from .bayes_rl_bbrl_source_intake_v871 import verify_pdf
            supplement_status = {
                "S2": verify_pdf(s2_pdf, "S2") if s2_pdf is not None else {"valid": False, "errors": ["not supplied"]},
                "S3": verify_pdf(s3_pdf, "S3") if s3_pdf is not None else {"valid": False, "errors": ["not supplied"]},
            }

        report = {
            "schema": SCHEMA,
            "source_archive": {"basename": archive.name, "size_bytes": archive.stat().st_size,
                                "sha256": archive_sha},
            "extraction": extraction,
            "source_tree": {"file_count": tree["file_count"], "tree_sha256": tree["tree_sha256"]},
            "provenance": {"verified": provenance_ok, "commit_sha": commit,
                           "errors": provenance_errors,
                           "note": "A supplied commit string alone is never accepted as provenance."},
            "license_audit": license_audit,
            "source_contract": source_contract,
            "build_recon_summary": {
                "build_file_count": build_audit.get("build_file_count", 0),
                "build_system_counts": build_audit.get("build_system_counts", {}),
                "cmake_lists_count": len(cmake_files),
                "ci_configuration_files": build_audit.get("ci_configuration_files", []),
                "git_submodule_metadata": build_audit.get("git_submodule_metadata", []),
            },
            "supplements": supplement_status,
            "native_conformance_plan": plan,
            "claims": {
                "native_build_performed": False,
                "native_execution_performed": False,
                "algorithm_parity_established": False,
                "historical_paper_revision_established": False,
                "research_gate_promotion": False,
            },
            "blockers": sorted(set(provenance_errors + plan.get("blockers", []))),
            "interpretation": [
                "Source and CMake inventories are lexical; they do not establish semantics or buildability.",
                "Missing class-name matches may reflect upstream naming differences and require manual source review.",
                "A valid artifact intake proves byte/provenance consistency, not that this revision generated the paper's results.",
                "No native build, native execution, experiment, or gate promotion is performed by this audit.",
            ],
        }
    (out / "BBRL_LOCAL_SOURCE_CONFORMANCE_v881.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    return report
