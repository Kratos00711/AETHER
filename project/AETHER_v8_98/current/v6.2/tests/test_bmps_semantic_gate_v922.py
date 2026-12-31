import json
from pathlib import Path

from aether_v6.aether_bmps_adapter_v919 import choose_aether_bmps_action


def test_v922_gate_keeps_candidate_scoped_and_unapproved():
    path = (Path(__file__).parents[1] / "publication" / "v9_22_bmps_semantic_audit" / "V9_22_SEMANTIC_GATE.json")
    gate = json.loads(path.read_text())
    assert gate["classification"] == "development_only_not_confirmatory"
    assert gate["is_full_aether"] is False
    assert gate["explicit_rcomp_estimator_present"] is False
    assert gate["multi_step_bellman_planner_present"] is False
    assert gate["independent_semantic_approval"] is False
    assert gate["confirmatory_seeds_generated"] is False


def test_candidate_diagnostics_do_not_mislabel_evpi_reduction_as_rcomp():
    out = choose_aether_bmps_action([1, 1], [1, 1], 0.01, 3, mc_samples=256, seed=922)
    assert out.diagnostics["adapter"] == "aether_one_step_evpi_reduction_candidate_v919"
    assert "estimated_evpi_reduction" in out.diagnostics["per_arm"][0]
    assert "rcomp" not in out.diagnostics
    assert out.diagnostics["classification"] == "development_candidate_not_semantically_approved"
