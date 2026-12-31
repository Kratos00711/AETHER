from experiments.validate_bamcp_double_loop_v765 import run


def test_double_loop_prior_validation_passes_small_fixed_diagnostic():
    result = run(draws=12000, seed=76501)
    assert result["status"] == "PASS"
    assert result["source_domain"]["source_graph_checks"] == "PASS"
    assert result["lazy_sampling"]["same_row_cached_within_model"] is True
    assert result["classification"].startswith("DEVELOPMENT_ONLY")
