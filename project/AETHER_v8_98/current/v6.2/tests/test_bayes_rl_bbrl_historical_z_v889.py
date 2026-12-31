import math
import pytest

from aether_v6.bayes_rl_bbrl_historical_z_v889 import analyze_bbrl_paired_sampled_z_v889


def _data(n=30):
    ids_a = [f"mdp-{i:02d}" for i in range(n)]
    # 15 differences of 2 and 15 differences of 1 => mean 1.5, population SD 0.5.
    a = [2.0] * 15 + [1.0] * (n - 15)
    b = [0.0] * n
    return ids_a, a, ids_a.copy(), b


def test_source_aware_test_joins_by_mdp_identity_even_when_input_order_differs():
    ids_a, a, ids_b, b = _data()
    reversed_ids = list(reversed(ids_b))
    reversed_scores = list(reversed(b))
    result = analyze_bbrl_paired_sampled_z_v889(ids_a, a, reversed_ids, reversed_scores)
    assert result["pairing"]["same_sampled_mdp_set"]
    assert result["pairing"]["n_pairs"] == 30
    assert result["pairing"]["differences_a_minus_b"] == a
    assert result["test"]["source_N_ge_30_condition_satisfied"]


def test_dispersion_ambiguity_is_exposed_as_separate_branches():
    ids_a, a, ids_b, b = _data()
    result = analyze_bbrl_paired_sampled_z_v889(ids_a, a, ids_b, b)
    summary = result["summary"]
    assert summary["mean_difference"] == pytest.approx(1.5)
    assert summary["printed_sbar_d_expression_value"] == pytest.approx(0.25)
    assert summary["population_sd_from_printed_expression"] == pytest.approx(0.5)
    assert summary["sample_sd"] == pytest.approx(math.sqrt(7.5 / 29))
    branches = result["test"]["branches_by_dispersion_interpretation"]
    assert branches["paper_literal_mean_squared_deviation_used_as_sigma"]["sigma_used"] == pytest.approx(0.25)
    assert branches["square_root_of_printed_mean_squared_deviation_population_sd"]["sigma_used"] == pytest.approx(0.5)
    assert branches["conventional_unbiased_sample_sd"]["sigma_used"] == pytest.approx(math.sqrt(7.5 / 29))
    assert "not a formal equivalence result" in result["test"]["non_rejection_label"]
    assert result["test"]["formal_equivalence_test"] is False


def test_below_n30_keeps_descriptive_stats_but_withholds_inference():
    ids_a, a, ids_b, b = _data(29)
    result = analyze_bbrl_paired_sampled_z_v889(ids_a, a, ids_b, b)
    assert not result["test"]["source_N_ge_30_condition_satisfied"]
    for branch in result["test"]["branches_by_dispersion_interpretation"].values():
        assert branch["decision"] == "not_evaluated_below_source_N_ge_30_condition"


def test_wrong_mdp_set_and_duplicate_ids_are_rejected():
    ids_a, a, ids_b, b = _data()
    with pytest.raises(ValueError, match="exact same sampled MDP"):
        analyze_bbrl_paired_sampled_z_v889(ids_a, a, ids_b[:-1] + ["other"], b)
    duplicate = ids_a.copy()
    duplicate[-1] = duplicate[0]
    with pytest.raises(ValueError, match="duplicate"):
        analyze_bbrl_paired_sampled_z_v889(duplicate, a, ids_b, b)


def test_one_sided_direction_is_a_greater_than_b_not_equivalence():
    ids_a, a, ids_b, b = _data()
    result = analyze_bbrl_paired_sampled_z_v889(ids_a, [0.0] * 30, ids_b, [1.0] * 30)
    for branch in result["test"]["branches_by_dispersion_interpretation"].values():
        assert branch["decision"] == "fail_to_reject_H0_A_not_demonstrated_greater_than_B"
    assert result["test"]["H_alpha"] == "mu_d > 0"
    assert not result["test"]["formal_equivalence_test"]


def test_invalid_scores_and_length_mismatches_are_rejected():
    ids = [f"m{i}" for i in range(30)]
    with pytest.raises(ValueError):
        analyze_bbrl_paired_sampled_z_v889(ids, [1.0] * 29, ids, [0.0] * 30)
    with pytest.raises(ValueError):
        analyze_bbrl_paired_sampled_z_v889(ids, [float("nan")] * 30, ids, [0.0] * 30)
