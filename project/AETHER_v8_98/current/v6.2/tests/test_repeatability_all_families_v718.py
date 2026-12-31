"""Repeatability checks for the non-bandit comparator families (v7.18).

These are deterministic development fixtures. They do not establish GPU
determinism, cross-platform bitwise identity, or confirmatory performance.
"""
import hashlib
import multiprocessing
import pytest

from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.isolated_family_runner_v706 import (
    FAMILY_ADAPTERS, run_isolated_family_adapter,
)
from aether_v6.comparator_eligibility_v714 import (
    LIFECYCLE_COVERAGE, validate_lifecycle_registry, validate_recorded_lifecycle_phases,
)


def _sha(value):
    return hashlib.sha256(value.encode()).hexdigest()


def _assert_repeatable(family, exec_context, *args, **kwargs):
    first_output, first_record = run_isolated_family_adapter(
        family, *args, context=exec_context, timeout_seconds=45, **kwargs
    )
    second_output, second_record = run_isolated_family_adapter(
        family, *args, context=exec_context, timeout_seconds=45, **kwargs
    )
    assert first_output == second_output
    assert first_record.native_work_unit == second_record.native_work_unit
    assert first_record.native_work_count == second_record.native_work_count
    assert first_record.inference_actions == second_record.inference_actions
    validate_recorded_lifecycle_phases(family, first_record)
    validate_recorded_lifecycle_phases(family, second_record)
    return first_output, first_record


@pytest.mark.skipif("spawn" not in multiprocessing.get_all_start_methods(),
                    reason="multiprocessing spawn unavailable")
def test_voc_static_and_dynamic_spawn_runs_are_repeatable():
    from aether_v6.voc import GaussianBanditTree
    from aether_v6.voc_pipeline_v683_v684 import make_voc_execution_context

    tree = GaussianBanditTree(
        groups=((0, 1), (2, 3)),
        means=(0.1, 0.3, 0.2, 0.4),
        variances=(0.8, 0.7, 0.9, 0.6),
        noise_variance=0.25,
    )
    for kind in ("static", "dynamic"):
        context = make_voc_execution_context(
            seed=53, groups=tree.groups, means=tree.mu, variances=tree.var,
            noise_variance=tree.noise, budget=2, kind=kind,
            score_backend="mc", stop_rule="fixed",
        )
        output, record = _assert_repeatable(
            "voc", context, tree, 2, kind=kind, samples=32, seed=53,
            stop_rule="fixed", score_backend="mc",
        )
        assert output["computations_used"] <= 2
        assert record.native_work_unit == "voc_leaf_computations"


@pytest.mark.skipif("spawn" not in multiprocessing.get_all_start_methods(),
                    reason="multiprocessing spawn unavailable")
def test_bmps_full_protocol_spawn_runs_are_repeatable():
    from aether_v6.bmps_pipeline_v691 import _expected_test_manifest
    seed, test_n = 17, 2
    context = ExecutionContext(
        condition_id="bmps-repeatability-v718", budget_mode="equal_simulation",
        test_seed_block="bmps-repeatability-test",
        test_seed_manifest_sha256=_expected_test_manifest(seed, test_n),
        evaluation_world_manifest_sha256=_sha("bmps-repeatability-world"),
        hardware_fingerprint="test-hardware", software_fingerprint="test-software",
        algorithm_seed=seed,
    ).validate()
    kwargs = dict(
        arms=2, cost=0.02, seed=seed, horizon=3, bo_iterations=2,
        train_episodes=2, selection_top_k=1, selection_episodes=2,
        test_episodes=test_n, mc_samples=2, initial_random=2, ei_candidate_pool=8,
    )
    output, record = _assert_repeatable("bmps", context, **kwargs)
    assert output["classification"] == "development_replication_not_confirmatory"
    assert record.test_episodes == test_n
    assert record.native_work_count > 0


@pytest.mark.skipif("spawn" not in multiprocessing.get_all_start_methods(),
                    reason="multiprocessing spawn unavailable")
def test_bamcp_arena_spawn_runs_are_repeatable():
    from aether_v6.arena import StatefulSpec
    from aether_v6.search_pipeline_v687_v688 import make_search_execution_context

    spec = StatefulSpec("repeatable-bamcp", 4, ((2.0, 2.0), (2.0, 2.0)))
    root = ((0, 0, 0, 0), 0)
    seed, simulations, remaining = 61, 24, 4
    context = make_search_execution_context(
        seed=seed, method_id="bamcp_root_sampled_uct",
        world_manifest={"spec": "repeatable-bamcp", "arms": 4},
        search_config={"variant": "arena", "root_state": [list(root[0]), root[1]],
                       "remaining": remaining, "simulations": simulations,
                       "exploration": 1.2},
    )
    output, record = _assert_repeatable(
        "bamcp", context, spec, root, remaining, simulations=simulations, seed=seed,
        exploration=1.2, variant="arena",
    )
    assert record.search_simulations == simulations
    assert record.native_work_unit == "bamcp_root_simulations"


@pytest.mark.skipif("spawn" not in multiprocessing.get_all_start_methods(),
                    reason="multiprocessing spawn unavailable")
def test_bamcp_chain_spawn_runs_are_repeatable():
    from aether_v6.arena_chain import ChainSpec
    from aether_v6.search_pipeline_v687_v688 import make_search_execution_context

    spec = ChainSpec(
        "repeatable-bamcp-chain", 4, ((2.0, 2.0), (2.0, 2.0)),
        probe_cost=0.03, prepare_cost=0.04, invest_cost=0.1,
        base_success_reward=0.2, invested_success_reward=1.0,
    )
    root = ((0.0, 0.0, 0.0, 0.0), 0, 0)
    seed, simulations, remaining = 73, 24, 4
    context = make_search_execution_context(
        seed=seed, method_id="bamcp_root_sampled_uct",
        world_manifest={"spec": "repeatable-bamcp-chain", "arms": 4},
        search_config={"variant": "chain", "root_state": [list(root[0]), root[1], root[2]],
                       "remaining": remaining, "simulations": simulations,
                       "exploration": 1.4},
    )
    output, record = _assert_repeatable(
        "bamcp", context, spec, root, remaining, simulations=simulations,
        seed=seed, variant="chain",
    )
    assert record.search_simulations == simulations
    assert record.native_work_unit == "bamcp_root_simulations"


class _TinyDeterministicMDP:
    def actions(self, state):
        return (0, 1) if state < 2 else ()

    def transitions(self, state, action):
        return [(1.0, float(action + 1), state + 1)]

    def terminal_value(self, state):
        return 0.0


@pytest.mark.skipif("spawn" not in multiprocessing.get_all_start_methods(),
                    reason="multiprocessing spawn unavailable")
def test_uct_spawn_runs_are_repeatable():
    from aether_v6.search_pipeline_v687_v688 import make_search_execution_context
    mdp = _TinyDeterministicMDP()
    seed, simulations, horizon = 67, 24, 2
    world = {"name": "tiny-repeatability-mdp", "states": [0, 1, 2]}
    config = {"root_state": 0, "horizon": horizon, "simulations": simulations,
              "exploration": 1.1, "gamma": 1.0}
    context = make_search_execution_context(
        seed=seed, method_id="finite_horizon_uct",
        world_manifest=world, search_config=config,
    )
    output, record = _assert_repeatable(
        "uct", context, mdp, 0, horizon, simulations=simulations, exploration=1.1,
        gamma=1.0, seed=seed, world_manifest=world,
    )
    assert output.simulations == simulations
    assert record.native_work_unit == "finite_horizon_uct_simulations"


def test_dqn_cpu_lifecycle_runs_are_repeatable():
    """Repeat the CPU lifecycle in-process; CUDA/GPU and spawn determinism remain separate."""
    pytest.importorskip("torch")
    from aether_v6.dqn_spawn_worker_v709 import DQNWorkerSpec, run_dqn_spawn_worker
    from aether_v6.advanced_baseline_pipeline_v692_v693 import seed_manifest_sha256

    agent_seed, eval_seed, episodes = 71, 83, 3
    config = {
        "arms": 2, "horizon": 4, "hidden_sizes": [8], "replay_capacity": 32,
        "batch_size": 2, "warmup_steps": 2, "target_update_interval": 2,
        "epsilon_decay_steps": 10, "train_steps": 6,
    }
    spec = DQNWorkerSpec(
        config=config, agent_seed=agent_seed, cost=0.1, train_steps=6,
        test_episodes=episodes, evaluation_seed=eval_seed, device="cpu",
    )
    context = ExecutionContext(
        condition_id="dqn-cpu-repeatability-v718", budget_mode="equal_simulation",
        test_seed_block="dqn-cpu-heldout",
        test_seed_manifest_sha256=seed_manifest_sha256(eval_seed, episodes),
        evaluation_world_manifest_sha256=_sha("dqn-cpu-world"),
        hardware_fingerprint="test-cpu", software_fingerprint="test-python-torch",
        algorithm_seed=agent_seed,
    ).validate()
    first_output, first_pipeline = run_dqn_spawn_worker(spec, context=context)
    second_output, second_pipeline = run_dqn_spawn_worker(spec, context=context)
    assert first_output == second_output
    assert first_pipeline.record.native_work_unit == second_pipeline.record.native_work_unit
    assert first_pipeline.record.native_work_count == second_pipeline.record.native_work_count
    assert first_pipeline.record.inference_actions == second_pipeline.record.inference_actions
    assert first_pipeline.record.test_episodes == episodes


def test_all_registered_families_have_lifecycle_contracts():
    assert set(FAMILY_ADAPTERS) == set(LIFECYCLE_COVERAGE)
    assert validate_lifecycle_registry(FAMILY_ADAPTERS) == tuple(sorted(FAMILY_ADAPTERS))


@pytest.mark.skipif("spawn" not in multiprocessing.get_all_start_methods(),
                    reason="multiprocessing spawn unavailable")
def test_dqn_cpu_spawn_worker_lifecycle_is_repeatable():
    """Exercise the real spawn boundary, not only repeated in-process calls."""
    pytest.importorskip("torch")
    from aether_v6.dqn_spawn_worker_v709 import DQNWorkerSpec
    from aether_v6.advanced_baseline_pipeline_v692_v693 import seed_manifest_sha256

    agent_seed, eval_seed, episodes = 71, 83, 3
    spec = DQNWorkerSpec(
        config={
            "arms": 2, "horizon": 4, "hidden_sizes": [8], "replay_capacity": 32,
            "batch_size": 2, "warmup_steps": 2, "target_update_interval": 2,
            "epsilon_decay_steps": 10, "train_steps": 6,
        },
        agent_seed=agent_seed, cost=0.1, train_steps=6,
        test_episodes=episodes, evaluation_seed=eval_seed, device="cpu",
    )
    context = ExecutionContext(
        condition_id="dqn-cpu-spawn-repeatability-v720", budget_mode="equal_simulation",
        test_seed_block="dqn-cpu-spawn-heldout",
        test_seed_manifest_sha256=seed_manifest_sha256(eval_seed, episodes),
        evaluation_world_manifest_sha256=_sha("dqn-cpu-spawn-world"),
        hardware_fingerprint="test-cpu", software_fingerprint="test-python-torch",
        algorithm_seed=agent_seed,
    ).validate()
    first_output, first_record = run_isolated_family_adapter(
        "dqn", spec, context=context, timeout_seconds=60,
    )
    second_output, second_record = run_isolated_family_adapter(
        "dqn", spec, context=context, timeout_seconds=60,
    )
    assert first_output == second_output
    assert first_record.native_work_unit == second_record.native_work_unit
    assert first_record.native_work_count == second_record.native_work_count
    assert first_record.training_env_steps == second_record.training_env_steps
    assert first_record.inference_actions == second_record.inference_actions
    assert first_record.training_seconds is not None and first_record.training_seconds > 0
    assert first_record.test_seconds is not None and first_record.test_seconds > 0
    assert first_record.test_episodes == episodes
    assert "spawn-isolated adapter" in first_record.notes
    validate_recorded_lifecycle_phases("dqn", first_record)
    validate_recorded_lifecycle_phases("dqn", second_record)
