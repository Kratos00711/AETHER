import math
import pytest

from aether_v6.bayes_rl_bbrl_analysis_v782 import (
    paired_sampled_z_test,
    project_expanded_action_index,
    SBOSSExpandedActionReferenceAgentV782,
)
from aether_v6.bayes_rl_reference_baselines_v774 import (
    DirichletTabularPosterior, SBOSSConfig,
)


def test_expanded_action_projection_is_modulo_not_origin_label():
    assert [project_expanded_action_index(i, 3) for i in range(8)] == [0, 1, 2, 0, 1, 2, 0, 1]
    assert project_expanded_action_index(4, 2) == 0


@pytest.mark.parametrize("idx,n", [(-1, 2), (0, 0), (True, 2), (1, True)])
def test_expanded_action_projection_rejects_invalid_indices(idx, n):
    with pytest.raises(ValueError):
        project_expanded_action_index(idx, n)


def test_sboss_v782_uses_expanded_ids_and_records_projection():
    prior = [[[1.0, 9.0], [1.0, 9.0]], [[1.0, 9.0], [1.0, 9.0]]]
    rewards = [[[0.0, 1.0], [0.0, 2.0]], [[0.0, 0.0], [0.0, 0.0]]]
    posterior = DirichletTabularPosterior(prior, rewards)
    agent = SBOSSExpandedActionReferenceAgentV782(
        posterior, SBOSSConfig(epsilon=0.01, delta=0.0, gamma=0.0, max_samples_per_row=5)
    )
    action = agent.plan(0, seed=41)
    diag = agent.diagnostics
    assert action in (0, 1)
    assert diag["action_projection"] == "expanded_action_id % n_base_actions"
    assert diag["author_cpp_parity"] is False
    assert len(diag["expanded_action_origins"]) == sum(sum(row) for row in diag["samples_per_state_action"])
    for item in diag["expanded_action_origins"]:
        assert item["projected_base_action"] == item["expanded_action_id"] % 2
    for state in range(2):
        state_items = [x for x in diag["expanded_action_origins"] if x["state"] == state]
        assert [x["expanded_action_id"] for x in state_items] == list(range(len(state_items)))


def test_paired_sampled_z_requires_same_paired_mdp_count_and_n30():
    with pytest.raises(ValueError, match="identical lengths"):
        paired_sampled_z_test([1.0] * 30, [0.0] * 29)
    with pytest.raises(ValueError, match="at least 30"):
        paired_sampled_z_test([1.0] * 29, [0.0] * 29)


def test_paired_sampled_z_uses_population_variance_and_one_sided_threshold():
    a = [2.0] * 30
    b = [1.0] * 30
    result = paired_sampled_z_test(a, b)
    assert result.n == 30
    assert result.mean_difference == pytest.approx(1.0)
    assert result.population_variance_difference == pytest.approx(0.0)
    assert result.z_statistic == math.inf
    assert result.one_sided_p_value == 0.0
    assert result.significant_a_better is True
    assert result.critical_value == pytest.approx(1.645)


def test_paired_sampled_z_no_effect_is_not_significant():
    a = [float(i % 5) for i in range(30)]
    b = list(a)
    result = paired_sampled_z_test(a, b)
    assert result.mean_difference == 0.0
    assert result.z_statistic == 0.0
    assert result.significant_a_better is False


def test_paired_sampled_z_calculates_sample_specific_differences():
    diffs = [(-1.0 if i % 2 == 0 else 2.0) for i in range(30)]
    a = diffs
    b = [0.0] * 30
    result = paired_sampled_z_test(a, b)
    assert result.mean_difference == pytest.approx(0.5)
    assert result.population_variance_difference == pytest.approx(2.25)
    assert result.standard_deviation_difference == pytest.approx(1.5)
    assert result.z_statistic == pytest.approx(0.5 / (1.5 / math.sqrt(30)))


def test_paired_sampled_z_rejects_nonfinite_scores_and_other_alpha():
    with pytest.raises(ValueError, match="finite"):
        paired_sampled_z_test([float("nan")] * 30, [0.0] * 30)
    with pytest.raises(ValueError, match="alpha=0.05"):
        paired_sampled_z_test([1.0] * 30, [0.0] * 30, alpha=0.01)


def test_v782_paired_runner_comparison_requires_matching_fingerprints():
    from aether_v6.bayes_rl_fdm_protocol_v782 import compare_paired_agent_runs_v782
    run_a = {"agent": "A", "episodes": [
        {"test_mdp_sha256": f"mdp-{i}", "discounted_return": float(i)} for i in range(30)
    ]}
    run_b = {"agent": "B", "episodes": [
        {"test_mdp_sha256": f"mdp-{i}", "discounted_return": float(i) - 1.0} for i in range(30)
    ]}
    result = compare_paired_agent_runs_v782(run_a, run_b)
    assert result["test"]["n"] == 30
    assert result["test"]["significant_a_better"] is True
    assert result["significant_higher_mean_agent"] == "A"
    reversed_result = compare_paired_agent_runs_v782(run_b, run_a)
    assert reversed_result["higher_mean_agent"] == "A"
    assert reversed_result["significant_higher_mean_agent"] == "A"
    run_b["episodes"][0]["test_mdp_sha256"] = "different-mdp"
    with pytest.raises(ValueError, match="identical ordered"):
        compare_paired_agent_runs_v782(run_a, run_b)
