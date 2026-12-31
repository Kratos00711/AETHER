import pytest

from aether_v6.arena import StatefulSpec
from aether_v6.bamcp import bamcp_search
from aether_v6.bamcp_chain import bamcp_chain_search
from aether_v6.arena_chain import ChainSpec
from aether_v6.search_pipeline_v687_v688 import (
    run_bamcp_search_pipeline, run_uct_search_pipeline,
)
from aether_v6.uct_mcts import run_uct, PersistentUCT


class DeterministicTwoStepMDP:
    def actions(self, state):
        return ("go",) if state < 2 else ()

    def transitions(self, state, action):
        reward = 2.0 if state == 0 else 3.0
        return [(1.0, reward, state + 1)]

    def terminal_value(self, state):
        return 0.0


class TinyMDP:
    def actions(self, state):
        return (0, 1) if state < 2 else ()

    def transitions(self, state, action):
        return [(1.0, float(action), state + 1)]

    def terminal_value(self, state):
        return 0.0


def test_uct_new_child_backup_does_not_double_count_edge_reward():
    result = run_uct(DeterministicTwoStepMDP(), 0, 2, simulations=1, seed=4)
    assert result.action == "go"
    assert result.action_values["go"] == pytest.approx(5.0)


def test_persistent_uct_new_child_backup_does_not_double_count_edge_reward():
    sampler = PersistentUCT(DeterministicTwoStepMDP(), seed=4)
    sample = sampler.sample_return(0, 2)
    assert sample == pytest.approx(5.0)
    result = sampler.root_result(0, 2)
    assert result.action_values["go"] == pytest.approx(5.0)
    assert result.root_visits == 1


def test_bamcp_pipeline_matches_direct_arena_search():
    spec = StatefulSpec("pipeline-arena", 4, ((2.0, 2.0), (2.0, 2.0)))
    root = ((0, 0, 0, 0), 0)
    expected = bamcp_search(
        spec, root[0], root[1], 4, simulations=32, seed=19, exploration=1.2
    )
    output, assembled = run_bamcp_search_pipeline(
        spec, root, 4, simulations=32, seed=19,
        exploration=1.2, variant="arena",
    )
    assert output == {"action": expected[0], "diagnostics": expected[1]}
    record = assembled.record
    assert record.method_id == "bamcp_root_sampled_uct"
    assert record.search_simulations == 32
    assert record.search_nodes_expanded == expected[1]["expanded_nodes"]
    assert record.native_work_unit == "bamcp_root_simulations"
    assert record.native_work_count == 32
    assert record.test_episodes is None


def test_bamcp_pipeline_matches_direct_delayed_chain_search():
    spec = ChainSpec(
        "pipeline-chain", 4, ((2.0, 2.0), (2.0, 2.0)),
        probe_cost=0.03, prepare_cost=0.04, invest_cost=0.1,
        base_success_reward=0.2, invested_success_reward=1.0,
    )
    root = ((0.0, 0.0, 0.0, 0.0), 0, 0)
    expected = bamcp_chain_search(spec, root, 4, simulations=32, seed=29)
    output, assembled = run_bamcp_search_pipeline(
        spec, root, 4, simulations=32, seed=29, variant="chain",
    )
    assert output == {"action": expected[0], "diagnostics": expected[1]}
    assert assembled.record.search_simulations == 32
    assert assembled.record.search_nodes_expanded == expected[1]["expanded_nodes"]


def test_uct_pipeline_matches_direct_finite_horizon_search():
    mdp = TinyMDP()
    manifest = {"name": "tiny-mdp", "states": [0, 1, 2], "actions": [0, 1]}
    expected = run_uct(
        mdp, 0, 2, simulations=24, exploration=1.1, gamma=1.0, seed=31
    )
    output, assembled = run_uct_search_pipeline(
        mdp, 0, 2, simulations=24, exploration=1.1,
        gamma=1.0, seed=31, world_manifest=manifest,
    )
    assert output == expected
    assert assembled.record.method_id == "finite_horizon_uct"
    assert assembled.record.search_simulations == expected.simulations == 24
    assert assembled.record.search_nodes_expanded == expected.expanded_nodes
    assert assembled.record.native_work_unit == "finite_horizon_uct_simulations"
    assert assembled.record.native_work_count == 24
    assert assembled.record.test_episodes is None


def test_generic_uct_pipeline_requires_explicit_world_manifest():
    with pytest.raises(ValueError, match="world_manifest"):
        run_uct_search_pipeline(TinyMDP(), 0, 2, simulations=4, seed=1)


@pytest.mark.parametrize("kwargs", [
    {"simulations": True}, {"simulations": 0}, {"simulations": 2.5},
])
def test_search_pipelines_reject_invalid_simulation_budgets(kwargs):
    base = dict(simulations=8, seed=1)
    base.update(kwargs)
    spec = StatefulSpec("invalid", 3, ((2.0, 2.0), (2.0, 2.0)))
    with pytest.raises(ValueError, match="simulations"):
        run_bamcp_search_pipeline(
            spec, ((0, 0), 0), 3, **base
        )


def test_uct_pipeline_rejects_boolean_horizon():
    with pytest.raises(ValueError, match="horizon"):
        run_uct_search_pipeline(
            TinyMDP(), 0, True, simulations=4, seed=1,
            world_manifest={"name": "tiny"},
        )


def test_direct_uct_api_rejects_boolean_and_noninteger_simulation_budgets():
    mdp = TinyMDP()
    with pytest.raises(ValueError, match="simulations"):
        run_uct(mdp, 0, 2, simulations=True)
    with pytest.raises(ValueError, match="simulations"):
        run_uct(mdp, 0, 2, simulations=1.5)
    with pytest.raises(ValueError, match="horizon"):
        run_uct(mdp, 0, True, simulations=2)


def test_uct_rejects_nonfinite_terminal_values_in_rollout():
    class BadTerminalMDP(TinyMDP):
        def terminal_value(self, state):
            return float("nan")

    with pytest.raises(ValueError, match="terminal values must be finite"):
        run_uct(BadTerminalMDP(), 0, 1, simulations=1)


def test_uct_provenance_rejects_opaque_root_state_even_with_environment_manifest():
    class OpaqueState:
        pass

    class OpaqueMDP(TinyMDP):
        def actions(self, state):
            return ()

    with pytest.raises(ValueError, match="JSON-compatible"):
        run_uct_search_pipeline(
            OpaqueMDP(), OpaqueState(), 1, simulations=2, seed=3,
            world_manifest={"environment": "opaque-mdp"},
        )
