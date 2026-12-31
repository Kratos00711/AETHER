import json
from pathlib import Path


def _contract():
    path = Path(__file__).parents[1] / "docs" / "review" / "AETHER_v6_60_Baseline_Fidelity_Contract.json"
    return json.loads(path.read_text())


def test_baseline_contract_does_not_claim_universal_leaderboard_or_gate_pass():
    data = _contract()
    assert data["universal_leaderboard_permitted"] is False
    assert data["gate"]["G4"] == "OPEN_NOT_PASSED"
    assert data["gate"]["G1"] == "NOT_PASSED"


def test_kg_is_explicitly_one_step_not_multistep_optimal():
    kg = next(x for x in _contract()["comparators"] if x["id"] == "kg")
    assert kg["is_multistep_optimal"] is False
    assert kg["status"] == "one_step_specialization_validated_not_multistep_planner"


def test_generic_uct_and_hierarchical_ucb_are_not_canonical_voc_baselines():
    rows = {x["id"]: x for x in _contract()["comparators"]}
    assert rows["generic_finite_mdp_uct"]["canonical_voc_baseline"] is False
    assert rows["hierarchical_ucb"]["canonical_voc_baseline"] is False


def test_high_precision_ids_domain_is_machine_readable_and_conservative():
    ids = next(x for x in _contract()["comparators"] if x["id"] == "ids")
    assert ids["high_precision_domain"] == {
        "arms_min": 2, "arms_max": 5, "beta_shape_min": 0.5
    }


def test_all_comparators_have_role_scope_status_and_open_items():
    for item in _contract()["comparators"]:
        assert item["role"]
        assert item["scope"]
        assert item["status"]
        if "open_items" in item:
            assert isinstance(item["open_items"], list)
