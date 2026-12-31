import json
from pathlib import Path


def test_v931_protocol_does_not_overclaim_author_grid_or_shortlist_semantics():
    root = Path(__file__).resolve().parents[1]
    p = root / "publication/v9_31_bmps_source_closure/V9_31_PROTOCOL_CLARIFICATIONS.json"
    data = json.loads(p.read_text())
    assert data["benchmark"]["arm_counts"] == [2, 3, 4, 5]
    assert data["benchmark"]["horizon_total_actions"] == 25
    assert data["benchmark"]["test_episodes_per_cost_arm_condition"] == 2000
    assert data["cost_grids"]["exact_author_discrete_grid"] is None
    assert data["shortlist"]["canonical_interpretation_established"] is False
    assert data["shortlist"]["primary_operational_variant"] == "per_candidate_5000"
    assert data["shortlist"]["sensitivity_variant"] == "pooled_total_5000"
    assert data["optimizer"]["claim_ceiling"] == "paper-aligned implementation; not author-code reproduction"
    assert data["confirmatory_authorized"] is False
    assert data["stage_2_frozen"] is False
