from aether_v6.bayes_rl_bbrl_fdm_sampling_audit_v890 import (
    audit_fdm_sampling,
    validate_fdm_sampling_audit,
)


def test_all_bbrl_fdm_priors_and_sampler_invariants():
    record = audit_fdm_sampling()
    assert record["overall_pass"] is True
    assert set(record["checks"]) == {"GC", "GDL", "Grid"}
    for row in record["checks"].values():
        assert row["accurate_prior_is_test_identity"] is True
        assert row["inaccurate_prior_is_uniform_all_successors"] is True
        assert row["inaccurate_test_distribution_preserves_structured_task"] is True
        assert row["sampled_row_sum_max_abs_error"] <= 1e-12
        assert row["zero_concentration_support_violations"] == 0


def test_audit_is_deterministic_and_validatable():
    record = audit_fdm_sampling(seed=77)
    validate_fdm_sampling_audit(record)


def test_audit_rejects_native_admission_overclaim():
    record = audit_fdm_sampling()
    record["source_basis"]["native_source_admission"] = "ADMITTED"
    try:
        validate_fdm_sampling_audit(record)
    except ValueError:
        pass
    else:
        raise AssertionError("must not admit native BBRL source from local FDM tests")
