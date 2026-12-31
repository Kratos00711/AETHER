"""Internal package-completeness audit (v7.43); never promotes scientific gates."""
from __future__ import annotations
import json
from pathlib import Path

ROLE_RULES = {
    "hypothesis_registry": ("prereg/prereg_v6_draft.md", "draft_candidate"),
    "primary_estimands_and_thresholds": ("prereg/prereg_v6_draft.md", "draft_candidate_thresholds_not_frozen"),
    "analysis_plan_and_exclusions": ("prereg/prereg_v6_draft.md", "draft_candidate"),
    "confirmatory_test_seed_manifest": (None, "missing_no_confirmatory_seeds_generated"),
    "evaluation_world_manifest": (None, "missing_frozen_confirmatory_world_manifest"),
    "objective_and_budget_contract": ("src/aether_v6/budget_objective_contract_v742.py", "engineering_schema_only_not_frozen_protocol"),
    "comparator_fidelity_registry": ("diagnostics/COMPARATOR_FIDELITY_REGISTRY_v741.json", "internal_review_not_independent"),
    "current_source_revision_and_hashes": ("WORKSPACE_MANIFEST_DELTA_v7_38_to_v7_43.json", "release_hash_manifest_present_git_commit_id_not_recorded"),
    "environment_and_dependencies": ("requirements.txt", "present_environment_specification"),
    "deviation_and_failure_log": ("diagnostics/DEVIATION_AND_FAILURE_LOG_v7_43.md", "release_deviation_log_present"),
    "reproduction_instructions": ("docs/REPRODUCE_v7_43.md", "current_release_engineering_validation_runbook"),
}
GATE_STATUS = {
    "G0": ("OPEN", "Mathematical estimand review and independent human expert review remain outstanding."),
    "G1": ("NOT PASSED", "Frozen v4 point estimate does not clear registered acceptance criteria."),
    "G2": ("OPEN / INCOMPLETE", "Full estimator calibration and required evidence package remain incomplete."),
    "G3": ("OPEN / NOT DEMONSTRATED", "Oracle diagnostic is not evidence of deployable allocator performance."),
    "G4": ("OPEN / NOT PASSED", "Required canonical comparator coverage and matched-budget evidence remain incomplete."),
    "G5": ("OPEN / INCOMPLETE", "Independent reproduction and external benchmark evidence remain incomplete."),
    "G6": ("NOT FROZEN", "Final evidence and release audit are not complete."),
}


def audit_reproducibility_package(root: str | Path) -> dict:
    root=Path(root).resolve()
    if not root.is_dir(): raise ValueError("root must be an existing directory")
    roles={}; missing=[]
    for role,(rel,status) in ROLE_RULES.items():
        exists=bool(rel and (root/rel).is_file())
        roles[role]={"candidate_path":rel if exists else None,"status":status if exists or rel is None else "missing_candidate_file"}
        if not exists or status.startswith("missing"):
            missing.append(role)
    return {
        "schema":"aether.reproducibility-package-audit.v1",
        "root_label":root.name,
        "preregistration_roles":roles,
        "preregistration_complete":False,
        "missing_or_incomplete_roles":missing,
        "gate_status_snapshot":{k:{"status":v[0],"reason":v[1]} for k,v in GATE_STATUS.items()},
        "gate_promotion_performed":False,
        "scientific_runs_performed":False,
        "limitations":[
            "Path presence is not proof that an artifact is complete, frozen, valid, or independently reviewed.",
            "The v6 preregistration is explicitly a draft; thresholds and confirmatory seed manifest are not frozen.",
            "The comparator fidelity registry is an internal bounded source-to-code review, not independent peer review.",
            "No confirmatory experiments, seeds, tuning campaigns, or gate promotions are performed.",
            "This audit is an internal engineering check, not an independent reproducibility certification.",
        ],
    }


def write_audit(root: str | Path, output: str | Path) -> dict:
    result=audit_reproducibility_package(root)
    output=Path(output); output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return result
