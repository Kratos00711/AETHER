from __future__ import annotations

import json
from pathlib import Path

import yaml

from scripts import run_statistical_calibration as calibration

ROOT = Path(__file__).resolve().parents[1]


def test_phase4_runtime_settings_are_loaded_from_versioned_config():
    cfg = yaml.safe_load((ROOT / "configs/phase4/statistical_calibration.yaml").read_text())
    assert calibration.SEED == cfg["seed"]
    assert calibration.N_EPISODES == cfg["episodes"]
    assert calibration.HORIZON == cfg["horizon"]
    assert calibration.N_BINS == cfg["reliability_bins"]
    assert calibration.BOOTSTRAPS == cfg["episode_cluster_bootstraps"]
    assert calibration.CREDIBLE_LEVELS == tuple(cfg["credible_interval_levels"])
    assert calibration.P3_PRIOR == tuple(cfg["phase3"]["prior"])
    assert calibration.P3_HORIZONS == tuple(cfg["phase3"]["horizons"])


def test_phase4_report_and_machine_readable_results_agree():
    results = json.loads((ROOT / "results/phase4/STATISTICAL_CALIBRATION_RESULTS.json").read_text())
    report = (ROOT / "docs/phase4/STATISTICAL_CALIBRATION_REPORT.md").read_text()
    assert results["configuration_path"] == "configs/phase4/statistical_calibration.yaml"
    assert results["p3_multistep_heldout_interval_coverage"]["predictive_return_test_count"] == 122880
    assert f"{results['p3_multistep_heldout_interval_coverage']['predictive_return_interval_coverage']:.4%}" in report
    assert f"{results['evpi_mc_interval_coverage']['empirical_coverage']:.4%}" in report


def test_ci_and_readme_refer_to_phase4_sync_audit():
    workflow = (ROOT / ".github/workflows/tests.yml").read_text()
    readme = (ROOT / "README.md").read_text()
    assert "phase0-through-phase6-tests" in workflow
    assert "PHASE0-4_SYNC_AUDIT.md" in readme
    assert "not statistical calibration of opponent probabilities" not in readme
