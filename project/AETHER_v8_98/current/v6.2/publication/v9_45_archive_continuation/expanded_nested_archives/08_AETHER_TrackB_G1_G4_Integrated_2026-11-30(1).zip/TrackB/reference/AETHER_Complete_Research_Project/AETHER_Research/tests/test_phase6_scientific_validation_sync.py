from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_phase6_scientific_validation_provenance_and_source_hashes():
    config = ROOT / "configs/phase6/scientific_validation.yaml"
    result_path = ROOT / "results/phase6/P6_SCIENTIFIC_VALIDATION_RESULTS.json"
    seed_path = ROOT / "results/phase6/P6_SCIENTIFIC_VALIDATION_SEED_MANIFEST.json"
    cfg = yaml.safe_load(config.read_text())
    result = json.loads(result_path.read_text())
    seeds = json.loads(seed_path.read_text())
    assert result["run_id"] == "AETHER-P6-SCI-DEV-2026-11-28-001"
    assert result["seed_role"] == "development_only"
    assert result["test_seeds_accessed"] is False
    assert seeds["test_seed_accessed"] is False
    assert result["configuration_sha256"] == hashlib.sha256(config.read_bytes()).hexdigest()
    assert result["seed_manifest_sha256"] == hashlib.sha256(seed_path.read_bytes()).hexdigest()
    assert result["arena_n_multi_episode"]["episodes"] == cfg["evaluation_episodes"] == 24
    assert result["b8_exact_dp_calibration"]["design"]["states"] == 25
    assert result["ess_fallback_stress_test"]["fallback_resamples"] == 26
    assert result["ess_fallback_stress_test"]["posterior_model_draws"] == 6 * 128 * 27
    assert result["deadline_fairness_stress_test"]["service_counts"] == [5] * 8
    historical_sources = {"src/triage/envs/arena_n.py"}
    for rel, expected in result["source_sha256_current"].items():
        if rel in historical_sources:
            snapshot = ROOT / "archive/pre_p6_source_snapshot" / rel
            assert hashlib.sha256(snapshot.read_bytes()).hexdigest() == expected
            continue
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == expected


def test_phase6_scientific_report_preserves_negative_and_positive_findings():
    report = (ROOT / "docs/phase6/P6_SCIENTIFIC_VALIDATION_REPORT.md").read_text()
    decision = (ROOT / "docs/phase6/P6_GATE_DECISION.md").read_text()
    assert "reward/event difference" in report
    assert "PROBE-vs-H_eff Spearman rho: -0.144" in report
    assert "H_eff×EVPI reduction" in report
    assert "equal-total-compute superiority is not established" in report
    assert "P6 gate in the authoritative master plan is met" in decision
    assert "No test seeds" in decision


def test_phase6_current_status_and_readiness_are_synchronized():
    status = (ROOT / "docs/PROJECT_STATUS_AS_OF_2026-11-28.md").read_text()
    readiness = (ROOT / "docs/P7_READINESS_RECOMMENDATIONS.md").read_text()
    audit = (ROOT / "docs/PHASE0-6_SYNC_AUDIT.md").read_text()
    assert "Master-plan P6 development gate met" in status
    assert "P6 scientific validation — release 1.6.0" in status
    assert "P7 has not started" in readiness
    assert "P6 scientific validation follow-up — release 1.6.0" in audit
    assert "corrected six-context draw accounting" in audit
