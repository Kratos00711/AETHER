import json
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]


def test_v649_final_result_provenance_and_counts():
    data = json.loads((PKG / "results/dev/uct_realized_return_external_outcome_v6_49.json").read_text())
    assert data["design"]["evaluation_episodes_per_candidate_policy"] == 512
    assert data["validation"]["candidate_records"] == 36_864
    assert data["validation"]["policy_maps"] == 36_864
    assert data["validation"]["run_level_records"] == 9_216
    assert data["validation"]["total_policy_evaluation_episodes"] == 18_874_368
    assert data["validation"]["evaluation_search_seed_overlap"] == 0
    assert len(data["condition_results"]) == 12


def test_v649_results_are_development_only_and_bootstrap_is_conditional():
    data = json.loads((PKG / "results/dev/uct_realized_return_external_outcome_v6_49.json").read_text())
    assert "not an independent world replication" in data["classification"]
    assert data["macro_average_relative_rmse_reduction"]["conditional_on_fitted_cv_models"] is True
    assert data["macro_average_relative_rmse_reduction"]["status"].startswith("exploratory")
    assert all(c["baseline_model"]["all_predictions_out_of_world"] for c in data["condition_results"])
    assert all(c["extended_model"]["all_predictions_out_of_world"] for c in data["condition_results"])


def test_v651_protocol_blocks_confirmatory_seeds_and_promotions():
    status = (PKG / "CURRENT_STATUS_v6_51.md").read_text()
    audit = (PKG / "docs/AETHER_v6_51_Review_Readiness_and_Red_Team_Audit.md").read_text()
    assert "No confirmatory seeds" in status
    assert "G0: OPEN" in status
    assert "all copies of one original world" in audit
    assert "episode-level terminal rewards" in audit
    assert "No gate was promoted" in audit


def test_v651_reviewer_materials_are_present_and_do_not_fabricate_review():
    packet = PKG / "docs/review/AETHER_v6_51_Independent_Review_Packet.md"
    response = PKG / "docs/review/AETHER_v6_51_Reviewer_Response_Template.md"
    findings = PKG / "docs/review/AETHER_v6_51_Internal_Red_Team_Findings.md"
    assert packet.is_file() and response.is_file() and findings.is_file()
    assert "Reviewer to complete" in packet.read_text()
    assert "Do not fill this document with assumed reviewer feedback" in response.read_text()
    assert "not an independent human review" in findings.read_text()
