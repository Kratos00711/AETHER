import copy
import pytest

from aether_v6.bayes_rl_bbrl_manuscript_reaudit_v889 import (
    build_reaudit_record,
    reconstruct_appendix_b_equations,
    validate_reaudit_record,
)


def test_independent_appendix_b_reconstruction_matches_existing_full_fixtures():
    record = build_reaudit_record()
    assert validate_reaudit_record(record)["appendix_b_tensor_and_reward_mismatches"] == 0
    for benchmark in ("GC", "GDL", "Grid"):
        checks = record["appendix_b"]["comparison"][benchmark]
        assert checks["v821_appendix_theta_mismatch_count"] == 0
        assert checks["v779_development_theta_mismatch_count"] == 0
        assert checks["v779_development_reward_mismatch_count"] == 0


def test_appendix_b_reward_edges_and_grid_goal_reset_are_exact():
    data = reconstruct_appendix_b_equations()
    assert data["GC"]["rewards"][0][0] == [2.0, 0.0, 0.0, 0.0, 10.0]
    assert data["GDL"]["rewards"][4][0][0] == 1.0
    assert data["GDL"]["rewards"][8][1][0] == 2.0
    # (4,5),down -> state 1; source state and self-loop remain distinct outcomes.
    assert data["Grid"]["theta"][19][1][19] == 1.0
    assert data["Grid"]["theta"][19][1][0] == 1.0
    assert data["Grid"]["rewards"][19][1][0] == 10.0
    assert data["Grid"]["theta"][23][3][23] == 1.0
    assert data["Grid"]["theta"][23][3][0] == 1.0
    assert data["Grid"]["rewards"][23][3][0] == 10.0
    # No action transitions into the goal state 25 from its adjacent cells.
    assert all(data["Grid"]["theta"][19][a][24] == 0.0 for a in range(4))
    assert all(data["Grid"]["theta"][23][a][24] == 0.0 for a in range(4))


def test_fdm_theta_weights_are_not_normalized_transition_probabilities():
    data = reconstruct_appendix_b_equations()
    assert sum(data["GC"]["theta"][0][0]) == 2.0
    assert sum(data["GC"]["theta"][4][0]) == 3.0
    assert sum(data["Grid"]["theta"][19][1]) == 2.0


def test_gc_faq_versus_appendix_discrepancy_is_retained_without_overwrite():
    record = build_reaudit_record()
    discrepancy = record["appendix_b"]["cross_source_fixture_discrepancy"]
    assert discrepancy["legacy_faq_fixture_v815_gc_state_5_row"] == [1, 0, 0, 0, 1]
    assert discrepancy["author_manuscript_appendix_b_gc_state_5_row"] == [1, 1, 0, 0, 1]
    assert "retain source-specific variants" in discrepancy["handling"]


def test_orbi_manuscript_is_not_mislabelled_as_publisher_s2_s3_download():
    record = build_reaudit_record()
    assert record["source"]["browser_pdf_text_and_page_images_inspected"]
    assert not record["source"]["raw_pdf_bytes_retrieved_into_workspace"]
    assert record["source"]["raw_pdf_sha256"] is None
    assert not record["source"]["official_plos_s2_s3_pdf_bytes_retrieved"]
    assert record["evidence_boundary"]["native_source_admission"] == "BLOCKED"


def test_reaudit_validator_rejects_any_provenance_or_gate_overclaim():
    record = build_reaudit_record()
    record["source"]["raw_pdf_sha256"] = "0" * 64
    with pytest.raises(ValueError):
        validate_reaudit_record(record)
    record = copy.deepcopy(build_reaudit_record())
    record["evidence_boundary"]["native_source_admission"] = "ADMITTED"
    with pytest.raises(ValueError):
        validate_reaudit_record(record)
