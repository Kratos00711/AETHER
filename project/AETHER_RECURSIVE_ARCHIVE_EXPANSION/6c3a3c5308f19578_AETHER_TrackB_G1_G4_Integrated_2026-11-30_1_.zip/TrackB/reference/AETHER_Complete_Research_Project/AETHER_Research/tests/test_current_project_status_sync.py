from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_current_status_supplement_covers_official_phases_and_open_gates():
    status = (ROOT / "docs/PROJECT_STATUS_AS_OF_2026-11-28.md").read_text()
    for phase in ("P0", "P1", "P2", "P3", "P4", "P5", "P6"):
        assert f"| {phase} |" in status
    assert "| P4 |" in status and "No superiority over B5/B6 is established" in status
    assert "H3 is partially supported" in status
    assert "N=4" in status and "N=16" in status
    assert "Frozen test seeds remain untouched" in status
    assert "DECISION_RECORD_2026-11-28.md" in status
    assert "all PROBE H_eff settings" in status or "all PROBE H_eff settings" in (ROOT / "docs/phase6/P6_PROBE_DEVELOPMENT_REPORT.md").read_text()
    assert "native Arena-N PROBE implementation" in status
    assert "multi-episode Arena-N PROBE evaluation" in status


def test_master_plan_snapshot_is_preserved_and_current_status_is_separate():
    master = (ROOT / "source/TRIAGE_Master_Plan_v1.md").read_text()
    readme = (ROOT / "README.md").read_text()
    assert "**Current status:** Nothing is implemented." in master
    assert "27 November 2026" in master
    assert "PROJECT_STATUS_AS_OF_2026-11-28.md" in readme


def test_historical_status_documents_are_explicitly_labelled():
    expected = {
        "docs/PHASE0_FINAL_REPORT.md": "Historical status note",
        "docs/P0_CHECKLIST.md": "Historical status note",
        "docs/PHASE3_4_CORRECTION_AUDIT.md": "Historical status note",
        "docs/PHASE0-3_SYNC_AUDIT.md": "Historical snapshot",
        "docs/PHASE0-4_SYNC_AUDIT.md": "Historical snapshot",
    }
    for rel, marker in expected.items():
        assert marker in (ROOT / rel).read_text()


def test_cross_phase_audit_records_unresolved_estimator_and_experiment_limits():
    audit = (ROOT / "docs/PHASE0-5_SYNC_AUDIT.md").read_text()
    for phrase in (
        "CRR edge semantics — resolved",
        "KG implementation variant — operationally selected",
        "EVPI split-sample scope remains limited",
        "P5 deadline pressure is not stressed",
        "P5 timing is allocator-only",
        "P5 precision — decision recorded",
        "P5 KG Monte-Carlo noise",
    ):
        assert phrase in audit


def test_risk_register_status_matches_current_evidence():
    risks = (ROOT / "docs/phase0_risk_register.md").read_text()
    assert "24,310 states" in risks
    assert "96 policy-state cells and 360 paired trajectories" in risks
    assert "zero/zero fallback" in risks
    assert "R20" in risks


def test_p5_aggregator_preserves_snapshot_id_only_when_source_hashes_match():
    from scripts.analyze_phase5_sustained import verified_prior_snapshot_commit

    hashes = {"allocator.py": "abc", "runner.py": "def"}
    prior = {
        "source_snapshot_commit_verified_after_run": "249b7049af1e274787eef06946c9716bf8d1d112",
        "source_sha256": hashes,
    }
    assert verified_prior_snapshot_commit(hashes, prior) == prior[
        "source_snapshot_commit_verified_after_run"
    ]
    assert verified_prior_snapshot_commit({"allocator.py": "changed"}, prior) == (
        "UNAVAILABLE_NO_GIT_METADATA"
    )


def test_readme_uses_chunk_aggregator_for_p5_release_reproduction():
    readme = (ROOT / "README.md").read_text()
    validation = readme.split("## Validation and reproduction commands", 1)[1].split("## ", 1)[0]
    assert "python scripts/analyze_phase5_sustained.py" in validation
    assert "run_phase5_allocator_validation" not in validation
    assert "run_phase5_equal_wallclock" not in validation
    assert "fresh experiment runners" in validation


def test_owner_decision_record_and_new_development_reports_are_linked():
    decision = (ROOT / "docs/DECISION_RECORD_2026-11-28.md").read_text()
    p3 = (ROOT / "docs/phase3/PHASE3_BROADER_RELEVANCE_REPORT.md").read_text()
    p4 = (ROOT / "docs/phase4/PHASE4_DEVELOPMENT_INVESTIGATION_REPORT.md").read_text()
    p5 = (ROOT / "results/phase5/P5_PRECISION_REANALYSIS.md").read_text()
    assert "zero_total_regret" in decision
    assert "exact enumerator" in decision
    assert "0.01 normalized regret units" in decision
    assert "360 paired episodes" in p3
    assert "no-CRR variant" in p4
    assert "N=4 remains statistically inconclusive" in p5


def test_phase5_fixed_budget_source_snapshot_verifies_against_immutable_chunks():
    from scripts.verify_phase5_source_snapshot import verify
    result = verify()
    assert result["status"] == "PASS"
    assert result["chunk_count"] == 52


def test_p5_secondary_absolute_precision_is_not_misreported_as_relative_precision():
    import json
    data = json.loads((ROOT / "results/phase5/P5_PRECISION_REANALYSIS.json").read_text())
    for n, item in data["by_N"].items():
        assert item["absolute_precision_target_met"] is True
    assert data["by_N"]["4"]["original_relative_precision_target_met"] is False
    assert data["by_N"]["16"]["original_relative_precision_target_met"] is False


def test_p5_exact_kg_sensitivity_is_development_only_and_budget_safe():
    import json
    data = json.loads((ROOT / "results/phase5/P5_KG_ESTIMATOR_SENSITIVITY.json").read_text())
    assert data["seed_role"] == "development_only"
    assert data["test_seeds_used"] is False
    assert data["design"]["paired_scenario_seeds"] == 5
    assert all(v["exact_simulation_budget_preserved"] for v in data["paired_comparisons"].values())
    assert all(v["mc32_simulation_budget_preserved"] for v in data["paired_comparisons"].values())
    assert data["paired_comparisons"]["global_think_heap"]["n_pairs"] == 5


def test_p7_shift_handling_is_complete_at_development_gate():
    status = (ROOT / "docs/PROJECT_STATUS_AS_OF_2026-11-29.md").read_text()
    report = (ROOT / "docs/phase7/P7_SHIFT_VALIDATION_REPORT.md").read_text()
    master = (ROOT / "source/TRIAGE_Master_Plan_v1.md").read_text()
    assert "P7 development measurement gate: MET" in report
    assert "P7 development gate met" in status
    assert "| P7 Shift handling |" in master
    assert "recovery time" in report.lower()
