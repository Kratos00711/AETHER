import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "publication" / "v9_34_resource_power_gate"


def test_v934_gate_blocks_confirmatory_execution():
    gate = json.loads((ART / "V9_34_GATE.json").read_text())
    assert gate["confirmatory_seed_generation_authorized"] is False
    assert gate["confirmatory_runs_authorized"] is False
    assert gate["decision"] == "STAGE_2_DESIGN_RULES_EXTENDED_BUT_NOT_FROZEN"


def test_v934_power_not_fabricated_without_delta_and_variance():
    gate = json.loads((ART / "V9_34_GATE.json").read_text())
    assert gate["power"]["delta_min_frozen"] is False
    assert gate["power"]["bmps_final_power_calculation_complete"] is False
    assert gate["power"]["trackb_power_calculation_complete"] is False


def test_v934_resource_and_mc_rules_are_explicit():
    gate = json.loads((ART / "V9_34_GATE.json").read_text())
    assert gate["resource_accounting"]["shared_pair_metrics_must_not_be_attributed_per_method"] is True
    assert gate["monte_carlo"]["candidate_ladder"] == [512, 2048, 8192]
    assert gate["monte_carlo"]["proposed_hard_ceiling_per_decision"] == 8192
    assert gate["monte_carlo"]["stability_threshold_frozen"] is False
