import pytest
from triage.models.dirichlet_model import DirichletOpponentModel
from triage.planners.triage_policy import estimate_decomposition, route_think, think_index


def test_decomposition_nonnegative_and_crr_bounded():
    model = DirichletOpponentModel()
    d = estimate_decomposition(model, n_models=128, rollout_count=16, seed=4)
    assert d.evpi >= 0
    assert d.computational_regret >= 0
    assert 0 <= d.crr <= 1


def test_think_index_finite_nonnegative_and_declines_with_more_compute():
    model = DirichletOpponentModel()
    low = think_index(model, {a: 0 for a in range(6)}, batch_size=8, seed=1)
    high = think_index(model, {a: 256 for a in range(6)}, batch_size=8, seed=1)
    assert low >= 0 and high >= 0
    assert high <= low + 1e-12


@pytest.mark.parametrize("mode", ["cost_penalised", "budget_constrained"])
def test_router_respects_hard_simulation_budget(mode):
    model = DirichletOpponentModel()
    d = route_think(model, mode=mode, lambda_c=0, simulation_budget=73,
                    batch_size=2, min_batches=1, seed=3, n_models=128)
    assert d.simulations <= 73
    assert d.action in range(6)
    assert d.route == "ACT"
    assert d.batches * 2 == d.simulations


def test_router_handles_budget_below_minimum_batch_with_greedy_fallback():
    model = DirichletOpponentModel()
    d = route_think(model, simulation_budget=1, batch_size=2, seed=1)
    assert d.simulations == 0
    assert d.reason == "hard_budget_below_minimum_batch"
    assert d.action in range(6)


def test_same_seed_deterministic():
    model = DirichletOpponentModel()
    a = route_think(model, simulation_budget=48, batch_size=2, seed=77, n_models=128)
    b = route_think(model, simulation_budget=48, batch_size=2, seed=77, n_models=128)
    assert a == b


def test_evpi_is_separate_from_rollout_budget_and_rcomp_decreases_in_expected_grid():
    model = DirichletOpponentModel()
    small = estimate_decomposition(model, n_models=2048, rollout_count=4,
                                    n_rollout_replicates=128, seed=5)
    large = estimate_decomposition(model, n_models=2048, rollout_count=128,
                                   n_rollout_replicates=128, seed=5)
    assert small.evpi == pytest.approx(large.evpi, abs=1e-12)
    assert large.computational_regret < small.computational_regret


def test_think_index_is_zero_when_only_one_action_is_legal():
    model = DirichletOpponentModel()
    index = think_index(model, {0: 0}, batch_size=4, seed=9, legal_actions=(2,))
    assert index == pytest.approx(0.0, abs=1e-12)


def test_router_distinguishes_budget_exhaustion_from_deadline_stop():
    model = DirichletOpponentModel()
    budget_stop = route_think(model, simulation_budget=8, batch_size=2,
                               mode="budget_constrained", seed=3, n_models=128)
    assert budget_stop.budget_exhausted
    assert not budget_stop.deadline_exhausted
    deadline_stop = route_think(model, simulation_budget=20, batch_size=2,
                                mode="budget_constrained", deadline=False,
                                seed=3, n_models=128)
    assert deadline_stop.deadline_exhausted
    assert not deadline_stop.budget_exhausted


def test_budget_constrained_mode_is_invariant_to_positive_crr_discount_power():
    model = DirichletOpponentModel()
    full = route_think(model, mode="budget_constrained", simulation_budget=16,
                       batch_size=2, seed=313, n_models=256,
                       crr_discount_power=1.0)
    none = route_think(model, mode="budget_constrained", simulation_budget=16,
                       batch_size=2, seed=313, n_models=256,
                       crr_discount_power=0.0)
    assert full.action == none.action
    assert full.simulations == none.simulations
    # The CRR magnitude matters for cost-penalised stopping and P5 ranking,
    # not for the positive-index test in budget-constrained mode.


def test_think_router_accepts_pre_registered_small_posterior_model_sensitivity():
    from triage.models.dirichlet_model import DirichletOpponentModel
    from triage.planners.triage_policy import route_think
    model = DirichletOpponentModel()
    result = route_think(model, simulation_budget=8, batch_size=2, min_batches=1,
                         seed=19, n_models=4, kg_mc_samples=16)
    assert result.action in range(6)
    assert 0 <= result.simulations <= 8
