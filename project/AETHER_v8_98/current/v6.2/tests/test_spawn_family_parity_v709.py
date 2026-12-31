"""Direct-versus-spawn parity for previously unverified comparator families."""
import hashlib
import pytest

from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.isolated_family_runner_v706 import run_isolated_family_adapter


def ctx(seed, label, test_manifest=None):
    h = lambda x: hashlib.sha256(x.encode()).hexdigest()
    return ExecutionContext(label, "equal_simulation", "spawn-test-block",
        test_manifest or h(label + "-test"), h(label + "-world"),
        "spawn-test-hardware", "spawn-test-software", seed).validate()


@pytest.mark.skipif("spawn" not in __import__("multiprocessing").get_all_start_methods(), reason="spawn unavailable")
def test_voc_spawn_matches_direct_output_and_native_count():
    from aether_v6.voc import GaussianBanditTree
    from aether_v6.voc_pipeline_v683_v684 import run_voc_comparator_episode, make_voc_execution_context
    tree = GaussianBanditTree(((0, 1), (2, 3)), (0.1, 0.3, 0.2, 0.4),
                              (0.8, 0.7, 0.9, 0.6), 0.25)
    context = make_voc_execution_context(seed=13, groups=tree.groups, means=tree.mu,
        variances=tree.var, noise_variance=tree.noise, budget=2, kind="static",
        score_backend="mc", stop_rule="fixed")
    direct, pipeline = run_voc_comparator_episode(tree, 2, samples=32, seed=13, context=context)
    isolated, record = run_isolated_family_adapter("voc", tree, 2, samples=32, seed=13,
        context=context, timeout_seconds=60)
    assert isolated == direct
    assert record.native_work_unit == pipeline.record.native_work_unit
    assert record.native_work_count == pipeline.record.native_work_count


@pytest.mark.skipif("spawn" not in __import__("multiprocessing").get_all_start_methods(), reason="spawn unavailable")
def test_bmps_spawn_matches_direct_output_and_native_count():
    from aether_v6.bmps_pipeline_v691 import run_bmps_full_pipeline, _expected_test_manifest
    seed, n = 17, 2
    context = ctx(seed, "bmps-spawn", _expected_test_manifest(seed, n))
    kwargs = dict(arms=2, cost=0.02, seed=seed, horizon=3, bo_iterations=2,
        train_episodes=2, selection_top_k=1, selection_episodes=2, test_episodes=n,
        mc_samples=2, initial_random=2, ei_candidate_pool=8)
    direct, pipeline = run_bmps_full_pipeline(context=context, **kwargs)
    isolated, record = run_isolated_family_adapter("bmps", context=context,
        timeout_seconds=90, **kwargs)
    assert isolated == direct
    assert record.native_work_unit == pipeline.record.native_work_unit
    assert record.native_work_count == pipeline.record.native_work_count


@pytest.mark.skipif("spawn" not in __import__("multiprocessing").get_all_start_methods(), reason="spawn unavailable")
@pytest.mark.parametrize("variant", ["arena", "chain"])
def test_bamcp_spawn_matches_direct_output_and_native_count(variant):
    from aether_v6.arena import StatefulSpec
    from aether_v6.arena_chain import ChainSpec
    from aether_v6.search_pipeline_v687_v688 import run_bamcp_search_pipeline
    seed = 19
    if variant == "arena":
        spec = StatefulSpec("spawn-arena", 4, ((2.0, 2.0), (2.0, 2.0)))
        root = ((0, 0, 0, 0), 0)
        rem = 4
        kw = dict(variant="arena", simulations=24, seed=seed, exploration=1.2)
    else:
        spec = ChainSpec("spawn-chain", 4, ((2.0, 2.0), (2.0, 2.0)),
            probe_cost=0.03, prepare_cost=0.04, invest_cost=0.1,
            base_success_reward=0.2, invested_success_reward=1.0)
        root = ((0.0, 0.0, 0.0, 0.0), 0, 0)
        rem = 4
        kw = dict(variant="chain", simulations=24, seed=seed)
    context = ctx(seed, "bamcp-" + variant)
    direct, pipeline = run_bamcp_search_pipeline(spec, root, rem, context=context, **kw)
    isolated, record = run_isolated_family_adapter("bamcp", spec, root, rem,
        context=context, timeout_seconds=60, **kw)
    assert isolated == direct
    assert record.native_work_unit == pipeline.record.native_work_unit
    assert record.native_work_count == pipeline.record.native_work_count


class SpawnTinyMDP:
    def actions(self, state):
        return (0, 1) if state < 2 else ()
    def transitions(self, state, action):
        return [(1.0, float(action), state + 1)]
    def terminal_value(self, state):
        return 0.0


@pytest.mark.skipif("spawn" not in __import__("multiprocessing").get_all_start_methods(), reason="spawn unavailable")
def test_uct_spawn_matches_direct_output_and_native_count():
    from aether_v6.search_pipeline_v687_v688 import run_uct_search_pipeline
    mdp = SpawnTinyMDP()
    manifest = {"name": "spawn-tiny-mdp", "states": [0, 1, 2], "actions": [0, 1]}
    context = ctx(31, "uct-spawn")
    kwargs = dict(simulations=24, exploration=1.1, gamma=1.0, seed=31)
    direct, pipeline = run_uct_search_pipeline(mdp, 0, 2, context=context,
        world_manifest=manifest, **kwargs)
    isolated, record = run_isolated_family_adapter("uct", mdp, 0, 2,
        context=context, world_manifest=manifest, timeout_seconds=60, **kwargs)
    assert isolated == direct
    assert record.native_work_unit == pipeline.record.native_work_unit
    assert record.native_work_count == pipeline.record.native_work_count


@pytest.mark.skipif("spawn" not in __import__("multiprocessing").get_all_start_methods(), reason="spawn unavailable")
def test_dqn_spawn_worker_matches_direct_cpu_lifecycle(tmp_path):
    pytest.importorskip("torch")
    from aether_v6.bmps_dqn_v663 import BernoulliMetaDQN, DQNConfig
    from aether_v6.advanced_baseline_pipeline_v692_v693 import (
        run_dqn_lifecycle_pipeline, seed_manifest_sha256,
    )
    from aether_v6.dqn_spawn_worker_v709 import DQNWorkerSpec
    
    config = DQNConfig(arms=2, horizon=4, hidden_sizes=(8,), replay_capacity=32,
        batch_size=2, warmup_steps=2, target_update_interval=2,
        epsilon_decay_steps=10, train_steps=8)
    seed, episodes, evaluation_seed = 7, 3, 29
    context = ctx(seed, "dqn-spawn", seed_manifest_sha256(evaluation_seed, episodes))
    direct_agent = BernoulliMetaDQN(config, seed=seed, device="cpu")
    direct, direct_pipeline = run_dqn_lifecycle_pipeline(context=context,
        agent=direct_agent, cost=0.1, train_steps=8, test_episodes=episodes,
        evaluation_seed=evaluation_seed)

    spec = DQNWorkerSpec(config=config.as_dict(), agent_seed=seed, cost=0.1,
        train_steps=8, test_episodes=episodes, evaluation_seed=evaluation_seed,
        device="cpu")
    isolated, record = run_isolated_family_adapter("dqn", spec, context=context,
        timeout_seconds=90)
    assert isolated == direct
    assert record.native_work_unit == direct_pipeline.record.native_work_unit
    assert record.native_work_count == direct_pipeline.record.native_work_count
    assert record.training_env_steps == direct_pipeline.record.training_env_steps
    assert record.test_episodes == direct_pipeline.record.test_episodes


@pytest.mark.skipif("spawn" not in __import__("multiprocessing").get_all_start_methods(), reason="spawn unavailable")
def test_dqn_spawn_worker_checkpoint_io_is_counted_in_setup_and_logging(tmp_path):
    pytest.importorskip("torch")
    from aether_v6.bmps_dqn_v663 import BernoulliMetaDQN, DQNConfig
    from aether_v6.advanced_baseline_pipeline_v692_v693 import seed_manifest_sha256
    from aether_v6.dqn_spawn_worker_v709 import DQNWorkerSpec

    config = DQNConfig(arms=2, horizon=4, hidden_sizes=(8,), replay_capacity=32,
        batch_size=2, warmup_steps=2, target_update_interval=2,
        epsilon_decay_steps=10, train_steps=8)
    seed, episodes, evaluation_seed = 7, 2, 33
    source = tmp_path / "source.pt"
    BernoulliMetaDQN(config, seed=seed, device="cpu").save_checkpoint(source)
    target = tmp_path / "trained.pt"
    context = ctx(seed, "dqn-spawn-io", seed_manifest_sha256(evaluation_seed, episodes))
    spec = DQNWorkerSpec(config=config.as_dict(), agent_seed=seed, cost=0.1,
        train_steps=4, test_episodes=episodes, evaluation_seed=evaluation_seed,
        checkpoint_load_path=str(source), checkpoint_save_path=str(target))
    output, record = run_isolated_family_adapter("dqn", spec, context=context,
        timeout_seconds=90)
    assert output["checkpoint_loaded"] is True
    assert output["checkpoint_saved"] is True
    assert target.exists()
    assert record.setup_seconds is not None and record.logging_seconds is not None


def test_dqn_worker_spec_rejects_gpu_nan_cost_and_nonstring_paths():
    from aether_v6.dqn_spawn_worker_v709 import DQNWorkerSpec
    base = dict(config={"arms": 2}, agent_seed=1, cost=0.1, train_steps=2,
        test_episodes=2, evaluation_seed=3)
    with pytest.raises(ValueError, match="CPU only"):
        DQNWorkerSpec(**base, device="cuda").validate()
    with pytest.raises(ValueError, match="finite non-negative"):
        DQNWorkerSpec(**{**base, "cost": float("nan")}).validate()
    with pytest.raises(ValueError, match="checkpoint_save_path"):
        DQNWorkerSpec(**base, checkpoint_save_path=123).validate()
