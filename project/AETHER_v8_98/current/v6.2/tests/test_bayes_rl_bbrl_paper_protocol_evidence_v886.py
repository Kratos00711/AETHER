import pytest
from aether_v6.bayes_rl_bbrl_paper_protocol_evidence_v886 import (
    ALGORITHM_INVENTORY, BENCHMARKS, PAPER_PROTOCOL, build_record, validate_record,
)


def test_paper_record_is_valid_and_keeps_source_limits():
    assert validate_record(build_record()) == {
        "valid": True, "paper_method_entries": 8, "non_random_methods": 7, "benchmarks": 3,
        "source_code_verified": False, "supplements_verified": False,
        "native_parity_established": False, "research_gates_changed": False,
    }


def test_all_eight_entries_include_random_baseline_and_seven_methods():
    assert set(ALGORITHM_INVENTORY) == {"Random", "EpsilonGreedy", "Softmax", "OPPS_DS", "BAMCP", "BFS3", "SBOSS", "BEB"}


def test_bbrl_historical_protocol_uses_one_trajectory_per_mdp():
    assert PAPER_PROTOCOL["n_simulations_per_mdp"] == 1
    assert PAPER_PROTOCOL["agent_budget_passed_to_algorithm"] is False


def test_time_metrics_preserve_offline_online_and_trajectory_timing():
    assert "offline computation time" in PAPER_PROTOCOL["time_metrics"]
    assert "empirical average online computation time" in PAPER_PROTOCOL["time_metrics"]
    assert "per trajectory" in PAPER_PROTOCOL["per_decision_timing"]


def test_sboss_delta_grid_ambiguity_is_not_silently_repaired():
    delta = ALGORITHM_INVENTORY["SBOSS"]["parameters"]["delta"]
    assert delta["normalized_full_grid"] is None
    assert "1e-3 n 1e-4" in delta["ambiguous_rendered_segment"]


def test_benchmark_dimensions_are_paper_grounded():
    assert (BENCHMARKS["GC"]["states"], BENCHMARKS["GC"]["actions"]) == (5, 3)
    assert (BENCHMARKS["GDL"]["states"], BENCHMARKS["GDL"]["actions"]) == (9, 2)
    assert (BENCHMARKS["Grid"]["states"], BENCHMARKS["Grid"]["actions"]) == (25, 4)


@pytest.mark.parametrize("method,parameter", [("BAMCP", "K"), ("BAMCP", "depth"), ("BFS3", "K"), ("BFS3", "C"), ("BFS3", "depth"), ("SBOSS", "epsilon"), ("BEB", "beta")])
def test_algorithm_parameter_grids_are_present(method, parameter):
    assert ALGORITHM_INVENTORY[method]["parameters"][parameter]["tested_values"]


def test_rejects_fabricated_supplement_or_native_source_claim():
    for key in ("s1_pdf_bytes_retrieved", "s2_pdf_bytes_retrieved", "s3_pdf_bytes_retrieved", "bbrl_cpp_source_inspected", "native_build_performed", "native_algorithm_parity_established"):
        record = build_record()
        record["evidence_boundaries"][key] = True
        with pytest.raises(ValueError):
            validate_record(record)


def test_rejects_historical_protocol_mutation():
    record = build_record()
    record["paper_protocol"]["n_simulations_per_mdp"] = 2
    with pytest.raises(ValueError):
        validate_record(record)


def test_rejects_unlabeled_aether_inference():
    record = build_record()
    record["aether_interpretation"]["is_model_inference"] = False
    with pytest.raises(ValueError):
        validate_record(record)
