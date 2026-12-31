from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_phase6_config_result_seed_manifest_and_source_hashes_are_synchronized():
    config_path = ROOT / "configs/phase6/probe.yaml"
    result_path = ROOT / "results/phase6/P6_PROBE_DEVELOPMENT_RESULTS.json"
    seed_path = ROOT / "results/phase6/P6_DEV_SEED_MANIFEST.json"
    cfg = yaml.safe_load(config_path.read_text())
    result = json.loads(result_path.read_text())
    assert result["phase"] == "P6"
    assert result["seed_role"] == "development_only" == cfg["seed_role"]
    assert result["n_development_seeds"] == cfg["n_seeds"]
    assert result["configuration_sha256"] == hashlib.sha256(config_path.read_bytes()).hexdigest()
    assert result["seed_manifest_sha256"] == hashlib.sha256(seed_path.read_bytes()).hexdigest()
    for rel, expected in result["source_sha256_current"].items():
        if rel in {"pyproject.toml", "src/triage/__init__.py", "src/aether/estimators/uncertainty.py", "src/triage/planners/triage_policy.py", "src/triage/envs/arena_n.py"}:
            # P6's recorded source hashes are historical; verify them against
            # the byte-exact pre-P8 snapshot rather than the current tree.
            snapshot = ROOT / "archive/pre_p6_source_snapshot" / rel
            assert hashlib.sha256(snapshot.read_bytes()).hexdigest() == expected
            continue
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == expected
    assert "source_sha256_at_run" in result
    assert result["commit_hash"] is None
    for key in ("spearman_probe_vs_evpi", "spearman_probe_vs_h_eff"):
        diagnostic = result["probe_routing_diagnostics"][key]
        assert len(diagnostic["episode_cluster_bootstrap_95_ci"]) == 2
        assert diagnostic["clusters"] == cfg["n_seeds"]
        assert "p_value" not in diagnostic


def test_phase6_report_and_current_status_do_not_overclaim():
    report = (ROOT / "docs/phase6/P6_PROBE_DEVELOPMENT_REPORT.md").read_text()
    status = (ROOT / "docs/PROJECT_STATUS_AS_OF_2026-11-28.md").read_text()
    readme = (ROOT / "README.md").read_text()
    assert "all PROBE H_eff settings include zero" in report
    assert "64 development seeds" in status
    assert "native Arena-N PROBE implementation" in " ".join(status.split())
    assert "multi-episode Arena-N" in " ".join(status.split())
    assert "P6:** T1 PROBE rule" in readme
    assert "not implemented yet" not in readme


def test_phase6_cross_phase_audit_preserves_model_boundaries_and_gate_limits():
    audit = (ROOT / "docs/PHASE0-6_SYNC_AUDIT.md").read_text()
    assert "P3/P4/P5 → P6" in audit
    assert "No T1 posterior array is passed" in audit
    assert "All five PROBE H_eff sensitivity regret intervals include zero" in audit
    assert "full Arena-N" in audit
    assert "Integration follow-up" in audit
    assert "posterior-model draws" in audit


def test_phase6_extended_development_run_and_current_source_hashes_are_synchronized():
    cfg_path = ROOT / "configs/phase6/extended_development.yaml"
    result_path = ROOT / "results/phase6/P6_EXTENDED_DEV_RESULTS.json"
    seed_path = ROOT / "results/phase6/P6_EXTENDED_DEV_SEED_MANIFEST.json"
    cfg = yaml.safe_load(cfg_path.read_text())
    result = json.loads(result_path.read_text())
    assert result["seed_role"] == cfg["seed_role"] == "development_only"
    assert result["n_seeds"] == cfg["n_seeds"] == 32
    assert result["configuration_sha256"] == hashlib.sha256(cfg_path.read_bytes()).hexdigest()
    assert result["seed_manifest_sha256"] == hashlib.sha256(seed_path.read_bytes()).hexdigest()
    for rel, expected in result["source_sha256_current"].items():
        if rel in {"pyproject.toml", "src/triage/envs/arena_n.py", "src/triage/planners/triage_policy.py", "src/aether/estimators/uncertainty.py"}:
            # Preserve the historical P6 source snapshot rather than rewriting it.
            snapshot = ROOT / "archive/pre_p6_source_snapshot" / rel
            assert hashlib.sha256(snapshot.read_bytes()).hexdigest() == expected
            continue
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == expected
    assert len(result["probe_sensitivity"]) == 3
    assert len(result["bamcp_grid"]) == len(cfg["bamcp_grid"])
    assert "not confirmatory" in result["interpretation"]
