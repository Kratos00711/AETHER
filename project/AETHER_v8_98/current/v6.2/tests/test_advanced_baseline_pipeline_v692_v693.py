import hashlib
import pytest

from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.advanced_baseline_pipeline_v692_v693 import (
    run_exact_dp_decision_pipeline, run_dqn_lifecycle_pipeline, seed_manifest_sha256,
)

WORLD = hashlib.sha256(b"world").hexdigest()


def context(seed=7, test_manifest=None):
    return ExecutionContext("advanced-baseline-smoke", "equal_simulation", "test-block",
                            test_manifest or hashlib.sha256(b"test").hexdigest(), WORLD,
                            "cpu-test", "python-test", seed)


def test_exact_dp_decision_pipeline_is_not_mislabeled_as_episode():
    result, assembled = run_exact_dp_decision_pipeline(
        context=context(), alpha=[1, 1], beta=[1, 1], cost=0.02, horizon=4)
    assert result["states"] > 0
    rec = assembled.record
    assert rec.test_episodes is None
    assert rec.dp_states_expanded == result["states"]
    assert rec.inference_actions == 0
    assert rec.native_work_unit == "exact_dp_memoized_states"


def test_exact_dp_pipeline_rejects_invalid_dp_inputs():
    with pytest.raises(ValueError):
        run_exact_dp_decision_pipeline(context=context(), alpha=[1.5, 1], beta=[1, 1],
                                       cost=0.02, horizon=4)


def test_dqn_full_lifecycle_has_separate_training_and_test_phases():
    torch = pytest.importorskip("torch")
    from aether_v6.bmps_dqn_v663 import BernoulliMetaDQN, DQNConfig
    episodes, evaluation_seed = 5, 19
    cfg = DQNConfig(arms=2, horizon=4, hidden_sizes=(8,), replay_capacity=32,
                    batch_size=2, warmup_steps=2, target_update_interval=2,
                    epsilon_decay_steps=10, train_steps=8)
    agent = BernoulliMetaDQN(cfg, seed=7, device="cpu")
    ctx = context(7, seed_manifest_sha256(evaluation_seed, episodes))
    result, assembled = run_dqn_lifecycle_pipeline(
        context=ctx, agent=agent, cost=0.1, train_steps=8,
        test_episodes=episodes, evaluation_seed=evaluation_seed)
    rec = assembled.record
    assert [p.name for p in assembled.phases] == ["training", "test"]
    assert rec.training_env_steps == 8
    assert rec.test_episodes == episodes
    assert rec.inference_actions == sum(result["evaluation"]["computations"]) + episodes
    assert rec.native_work_unit == "dqn_inference_decisions"


def test_dqn_lifecycle_fails_closed_on_test_manifest_mismatch():
    torch = pytest.importorskip("torch")
    from aether_v6.bmps_dqn_v663 import BernoulliMetaDQN, DQNConfig
    cfg = DQNConfig(arms=2, horizon=4, hidden_sizes=(8,), replay_capacity=32,
                    batch_size=2, warmup_steps=2, target_update_interval=2,
                    epsilon_decay_steps=10, train_steps=8)
    agent = BernoulliMetaDQN(cfg, seed=7, device="cpu")
    with pytest.raises(ValueError, match="test seed manifest"):
        run_dqn_lifecycle_pipeline(context=context(7), agent=agent, cost=0.1,
                                   train_steps=8, test_episodes=3, evaluation_seed=19)


def test_seed_manifest_is_deterministic_and_episode_bound():
    assert seed_manifest_sha256(1, 5) == seed_manifest_sha256(1, 5)
    assert seed_manifest_sha256(1, 5) != seed_manifest_sha256(1, 6)


def test_exact_dp_state_cap_fails_closed_not_approximate():
    with pytest.raises(RuntimeError, match="state cap exceeded"):
        run_exact_dp_decision_pipeline(context=context(), alpha=[1, 1, 1], beta=[1, 1, 1],
                                       cost=0.0, horizon=7, max_states=2)


def test_dqn_constructor_does_not_perturb_global_torch_rng():
    torch = pytest.importorskip("torch")
    from aether_v6.bmps_dqn_v663 import BernoulliMetaDQN, DQNConfig
    torch.manual_seed(12345)
    before = torch.random.get_rng_state().clone()
    cfg = DQNConfig(arms=2, horizon=4, hidden_sizes=(8,), replay_capacity=32,
                    batch_size=2, warmup_steps=2, target_update_interval=2,
                    epsilon_decay_steps=10, train_steps=8)
    BernoulliMetaDQN(cfg, seed=7, device="cpu")
    after = torch.random.get_rng_state()
    assert torch.equal(before, after)


def test_dqn_config_rejects_boolean_gamma_and_gradient_clip():
    from aether_v6.bmps_dqn_v663 import DQNConfig
    with pytest.raises(ValueError):
        DQNConfig(arms=2, gamma=True).validate()
    with pytest.raises(ValueError):
        DQNConfig(arms=2, gradient_clip_norm=True).validate()


def test_dqn_evaluation_rejects_boolean_or_negative_seed():
    torch = pytest.importorskip("torch")
    from aether_v6.bmps_dqn_v663 import BernoulliMetaDQN, DQNConfig
    cfg = DQNConfig(arms=2, horizon=4, hidden_sizes=(8,), replay_capacity=32,
                    batch_size=2, warmup_steps=2, target_update_interval=2,
                    epsilon_decay_steps=10, train_steps=8)
    agent = BernoulliMetaDQN(cfg, seed=7, device="cpu")
    with pytest.raises(ValueError):
        agent.evaluate(cost=0.1, episodes=2, seed=True)
    with pytest.raises(ValueError):
        agent.evaluate(cost=0.1, episodes=2, seed=-1)


def test_dqn_checkpoint_io_is_included_in_lifecycle_phases(tmp_path):
    torch = pytest.importorskip("torch")
    from aether_v6.bmps_dqn_v663 import BernoulliMetaDQN, DQNConfig
    cfg = DQNConfig(arms=2, horizon=4, hidden_sizes=(8,), replay_capacity=32,
                    batch_size=2, warmup_steps=2, target_update_interval=2,
                    epsilon_decay_steps=10, train_steps=8)
    source = BernoulliMetaDQN(cfg, seed=7, device="cpu")
    source_path = tmp_path / "source.pt"
    source.save_checkpoint(source_path)
    target = BernoulliMetaDQN(cfg, seed=7, device="cpu")
    output_path = tmp_path / "trained.pt"
    episodes, evaluation_seed = 3, 29
    ctx = context(7, seed_manifest_sha256(evaluation_seed, episodes))
    result, assembled = run_dqn_lifecycle_pipeline(
        context=ctx, agent=target, cost=0.1, train_steps=4,
        test_episodes=episodes, evaluation_seed=evaluation_seed,
        checkpoint_load_path=source_path, checkpoint_save_path=output_path)
    assert [p.name for p in assembled.phases] == ["setup", "training", "test", "logging"]
    assert assembled.record.setup_seconds is not None
    assert assembled.record.logging_seconds is not None
    assert output_path.exists()
    assert result["checkpoint_loaded"] and result["checkpoint_saved"]
