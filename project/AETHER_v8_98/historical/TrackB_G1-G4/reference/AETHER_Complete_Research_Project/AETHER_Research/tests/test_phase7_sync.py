from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_p7_config_seed_manifest_result_and_source_hashes_are_synchronized():
    config_path = ROOT / "configs/phase7/shift_validation.yaml"
    seed_path = ROOT / "results/phase7/P7_SHIFT_VALIDATION_SEED_MANIFEST.json"
    result_path = ROOT / "results/phase7/P7_SHIFT_VALIDATION_RESULTS.json"
    cfg = yaml.safe_load(config_path.read_text())
    seeds = json.loads(seed_path.read_text())
    result = json.loads(result_path.read_text())
    assert result["run_id"] == cfg["run_id"] == seeds["run_id"]
    assert result["phase"] == "P7"
    assert result["seed_role"] == cfg["seed_role"] == "development_only"
    assert result["test_seeds_accessed"] is False
    assert seeds["test_seeds_accessed"] is False
    assert len(seeds["seeds"]) == cfg["n_seeds"] == 40
    assert len(result["raw_runs"]) == 4 * 6 * 40 == 960
    assert result["configuration_sha256"] == hashlib.sha256(config_path.read_bytes()).hexdigest()
    assert result["seed_manifest_sha256"] == hashlib.sha256(seed_path.read_bytes()).hexdigest()
    master = ROOT / "source/TRIAGE_Master_Plan_v1.md"
    assert result["master_plan_sha256"] == hashlib.sha256(master.read_bytes()).hexdigest()
    for rel, expected in result["source_sha256"].items():
        if rel in {"src/triage/envs/arena_n.py", "pyproject.toml"}:
            # P7's source hash is an immutable historical snapshot; P8 adds
            # confirmatory-only test policies and bumps package metadata.
            snapshot = ROOT / "archive/pre_p8_source_snapshot" / rel
            assert hashlib.sha256(snapshot.read_bytes()).hexdigest() == expected
            continue
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == expected


def test_p7_results_preserve_negative_bocpd_and_probe_findings():
    result = json.loads((ROOT / "results/phase7/P7_SHIFT_VALIDATION_RESULTS.json").read_text())
    report = (ROOT / "docs/phase7/P7_SHIFT_VALIDATION_REPORT.md").read_text()
    gate = (ROOT / "docs/phase7/P7_GATE_DECISION.md").read_text()
    for scenario in result["summary"].values():
        assert scenario["forgetting_0.90"]["paired_delta_ci95"][1] < 0
        assert scenario["bocpd_hazard_1_over_40"]["bocpd_detection_success_fraction"] == 0.0
    assert result["probe_persistence_ablation"]["route_changes"] == 0
    assert "never crossed the predeclared 0.25 alarm threshold" in report
    assert "MET — development measurement gate" in gate
    assert "not an executable competitor" in gate


def test_p7_status_keeps_p8_p9_test_seeds_untouched():
    status = (ROOT / "docs/PROJECT_STATUS_AS_OF_2026-11-29.md").read_text()
    audit = (ROOT / "docs/PHASE0-7_SYNC_AUDIT.md").read_text()
    assert "P7 development" in status
    assert "P8 Freeze" in status and "P9 Full experiments" in status
    assert "No P8/P9 confirmatory test seeds were accessed" in audit


def test_audit_corrections_keep_current_release_documents_synchronized():
    report = (ROOT / "docs/phase7/P7_SHIFT_VALIDATION_REPORT.md").read_text()
    gate = (ROOT / "docs/phase7/P7_GATE_DECISION.md").read_text()
    readiness = (ROOT / "docs/P7_READINESS_RECOMMENDATIONS.md").read_text()
    readme = (ROOT / "README.md").read_text()
    audit = (ROOT / "docs/PHASE0-7_SYNC_AUDIT.md").read_text()

    assert "privileged-information reference, not a theoretical performance bound" in report
    assert "upper-bound diagnostic" not in report
    assert "Median recovery delay among recovered" in report
    assert "Mean event-wise max CP probability" in report
    assert "without bootstrap confidence intervals" in " ".join(gate.split())
    assert "Historical disposition at preparation (28 November 2026)" in readiness
    assert "**Current decision:** P7 has not started" not in readiness
    assert "P6 multi-episode THINK→ACT vs THINK→PROBE→ACT" in readme
    assert "multi-episode Arena-N performance experiment and" not in readme
    assert "not a theoretical performance bound" in audit
    status = (ROOT / "docs/PROJECT_STATUS_AS_OF_2026-11-29.md").read_text()
    historical_audit = (ROOT / "docs/PHASE0-6_SYNC_AUDIT.md").read_text()
    assert "without bootstrap intervals" in status
    assert "Sections 2, 3, 4, 7 and 8" in historical_audit
    assert "Section 10 records the subsequent 1.6.0 scientific-validation" in historical_audit


def test_confirmatory_only_arena_policies_are_valid_and_distinct_from_dev_split():
    from triage.envs.arena_n import ArenaState, POLICY_NAMES, player_policy_distribution
    policies = ("test_sparse_counter", "test_guarded_reactive", "test_switchback", "test_state_aware")
    assert set(policies).issubset(POLICY_NAMES)
    for policy in policies:
        for action in range(6):
            p = player_policy_distribution(policy, ArenaState(), action, shift_at=4)
            assert len(p) == 5
            assert all(x >= 0 for x in p)
            assert abs(sum(p) - 1.0) < 1e-12
