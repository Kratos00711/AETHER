import pytest
from aether_v6.arena import Action

from aether_v6.arena_chain import (
    ChainSpec, chain_transition, chain_legal_actions,
    chain_b1_action, chain_depth_d_action, ExactChainDP
)
from aether_v6.bamcp_chain import bamcp_chain_action
from aether_v6.evaluation_chain import evaluate_chain_episode


def _spec(horizon=5):
    return ChainSpec(
        "chain-test", horizon=horizon,
        priors=((2.0, 2.0), (2.0, 2.0)),
        probe_cost=0.03, prepare_cost=0.04, invest_cost=0.10,
        base_success_reward=0.20, invested_success_reward=1.0
    )


def test_prepare_invest_harvest_chain_is_persistent_and_delayed():
    spec = _spec()
    state = ((0.0, 0.0, 0.0, 0.0), 0, 0)
    state, r1 = chain_transition(spec, state, Action("prepare", 0), 0)
    assert r1 == pytest.approx(-spec.prepare_cost)
    assert state[1] == 1
    state, r2 = chain_transition(spec, state, Action("invest", 0), 0)
    assert r2 == pytest.approx(-spec.invest_cost)
    assert state[2] == 1
    state, r3 = chain_transition(spec, state, Action("harvest", 0), 1)
    assert r3 == pytest.approx(spec.invested_success_reward)
    assert state[2] == 1


def test_investment_requires_preparation():
    spec = _spec()
    state = ((0.0, 0.0, 0.0, 0.0), 0, 0)
    actions = chain_legal_actions(spec, 0, 0)
    assert all(a.kind != "invest" for a in actions)


def test_exact_chain_dp_and_planners_are_reproducible():
    spec = _spec(horizon=4)
    state = ((0.0, 0.0, 0.0, 0.0), 0, 0)
    dp = ExactChainDP(spec)
    first = dp.best_action(state, spec.horizon)
    second = dp.best_action(state, spec.horizon)
    assert first == second
    a = bamcp_chain_action(spec, state, spec.horizon, simulations=64, seed=99)
    b = bamcp_chain_action(spec, state, spec.horizon, simulations=64, seed=99)
    assert a == b


def test_chain_evaluation_replays_same_root():
    spec = _spec(horizon=4)
    a = evaluate_chain_episode(spec, 404, "bamcp", simulations=64)
    b = evaluate_chain_episode(spec, 404, "bamcp", simulations=64)
    assert a == b
    assert isinstance(evaluate_chain_episode(spec, 404, "exact_dp"), float)


def test_chain_bamcp_registers_child_nodes_and_builds_deeper_tree():
    from aether_v6.bamcp_chain import bamcp_chain_search

    spec = _spec(horizon=6)
    state = ((0.0, 0.0, 0.0, 0.0), 0, 0)
    _, diagnostics = bamcp_chain_search(
        spec, state, 6, simulations=256, seed=808
    )
    assert diagnostics["expanded_nodes"] > 1
    assert diagnostics["max_tree_depth"] >= 2
