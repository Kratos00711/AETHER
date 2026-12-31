import copy
import numpy as np
import pytest

torch = pytest.importorskip("torch")
from aether_v6.bmps_dqn_v663 import BernoulliMetaDQN, DQNConfig
from aether_v6.bmps import exact_meta_dp


def cfg():
    return DQNConfig(arms=2, horizon=5, hidden_sizes=(12,), replay_capacity=64,
                     batch_size=4, warmup_steps=4, target_update_interval=3,
                     epsilon_decay_steps=40, train_steps=40)


def test_dqn_checkpoint_resume_matches_uninterrupted_training():
    uninterrupted = BernoulliMetaDQN(cfg(), seed=91)
    uninterrupted.train(cost=0.07, steps=37)

    split = BernoulliMetaDQN(cfg(), seed=91)
    first = split.train(cost=0.07, steps=13)
    assert first["steps_executed"] == 13
    checkpoint = split.checkpoint()
    resumed = BernoulliMetaDQN(cfg(), seed=91)
    resumed.load_checkpoint(checkpoint)
    second = resumed.train(cost=0.07, steps=24)
    assert second["steps_executed"] == 24
    assert resumed.training_steps == uninterrupted.training_steps == 37
    assert resumed.gradient_steps == uninterrupted.gradient_steps
    assert resumed.episodes_completed_total == uninterrupted.episodes_completed_total
    for key, value in uninterrupted.online.state_dict().items():
        assert torch.equal(value, resumed.online.state_dict()[key])
    for key, value in uninterrupted.target.state_dict().items():
        assert torch.equal(value, resumed.target.state_dict()[key])
    assert resumed.replay.n == uninterrupted.replay.n
    assert resumed.replay.pos == uninterrupted.replay.pos
    np.testing.assert_array_equal(resumed.replay.s, uninterrupted.replay.s)
    np.testing.assert_array_equal(resumed.replay.a, uninterrupted.replay.a)


def test_dqn_checkpoint_rejects_config_and_corrupt_replay():
    agent = BernoulliMetaDQN(cfg(), seed=4)
    agent.train(cost=0.01, steps=7)
    checkpoint = agent.checkpoint()
    incompatible = BernoulliMetaDQN(DQNConfig(arms=2, horizon=6, hidden_sizes=(12,),
        replay_capacity=64, batch_size=4, warmup_steps=4, target_update_interval=3,
        epsilon_decay_steps=40, train_steps=40), seed=4)
    with pytest.raises(ValueError, match="config/seed"):
        incompatible.load_checkpoint(checkpoint)
    corrupted = copy.deepcopy(checkpoint)
    corrupted["replay"]["s"] = np.zeros((1, 1), dtype=np.float32)
    with pytest.raises(ValueError, match="shape"):
        BernoulliMetaDQN(cfg(), seed=4).load_checkpoint(corrupted)


def _brute(alpha, beta, cost, remaining):
    stop = max(a / (a + b) for a, b in zip(alpha, beta))
    if remaining == 0:
        return stop
    best = stop
    for i, (a, b) in enumerate(zip(alpha, beta)):
        p = a / (a + b)
        aa, bb = list(alpha), list(beta)
        aa[i] += 1
        succ = _brute(aa, bb, cost, remaining - 1)
        aa[i] -= 1
        bb[i] += 1
        fail = _brute(aa, bb, cost, remaining - 1)
        best = max(best, -cost + p * succ + (1 - p) * fail)
    return best


@pytest.mark.parametrize("alpha,beta,cost,horizon", [
    ([1, 1], [1, 1], 0.0, 1),
    ([2, 1], [1, 3], 0.02, 3),
    ([1, 2, 1], [2, 1, 3], 0.1, 4),
])
def test_exact_dp_matches_independent_recursive_oracle(alpha, beta, cost, horizon):
    actual = exact_meta_dp(alpha, beta, cost, horizon)
    expected = _brute(alpha, beta, cost, horizon - 1)
    assert actual["value"] == pytest.approx(expected, abs=1e-13)
    assert actual["states"] == actual["cache_misses"]
    assert actual["states"] <= actual["max_states"] if actual["max_states"] is not None else True


@pytest.mark.parametrize("alpha,beta,cost", [
    ([True, 1], [1, 1], 0.1),
    ([1, 1], [1, 1], True),
])
def test_exact_dp_rejects_boolean_counts_and_cost(alpha, beta, cost):
    with pytest.raises(ValueError):
        exact_meta_dp(alpha, beta, cost, 3)


def test_exact_dp_cap_boundary_is_exact_and_fail_closed():
    reference = exact_meta_dp([1, 1], [1, 1], 0.03, 4)
    capped = exact_meta_dp([1, 1], [1, 1], 0.03, 4, max_states=reference["states"])
    assert capped["value"] == pytest.approx(reference["value"])
    with pytest.raises(RuntimeError, match="state cap exceeded"):
        exact_meta_dp([1, 1], [1, 1], 0.03, 4, max_states=reference["states"] - 1)


def test_dqn_checkpoint_preserves_active_cost_and_rejects_cost_change_mid_episode():
    agent = BernoulliMetaDQN(cfg(), seed=31)
    agent.train(cost=0.04, steps=1)
    checkpoint = agent.checkpoint()
    restored = BernoulliMetaDQN(cfg(), seed=31)
    restored.load_checkpoint(checkpoint)
    assert restored.checkpoint()["episode"]["active_cost"] == 0.04
    with pytest.raises(ValueError, match="cannot change cost"):
        restored.train(cost=0.05, steps=1)


def test_dqn_checkpoint_rejects_boolean_counters_without_mutating_agent():
    agent = BernoulliMetaDQN(cfg(), seed=32)
    checkpoint = agent.checkpoint()
    corrupted = copy.deepcopy(checkpoint)
    corrupted["training_steps"] = True
    with pytest.raises(ValueError, match="counters"):
        agent.load_checkpoint(corrupted)
    assert agent.training_steps == 0


def test_exact_dp_exposes_root_optimal_action_and_stop_on_tie():
    immediate_stop = exact_meta_dp([1, 1], [1, 1], cost=1.0, horizon=4)
    assert immediate_stop["optimal_action"] is None
    assert immediate_stop["action_label"] == "STOP"
    compute = exact_meta_dp([1, 1], [1, 1], cost=0.0, horizon=3)
    assert compute["optimal_action"] in (0, 1)
    assert compute["action_label"] == f"COMPUTE_ARM_{compute['optimal_action']}"


def test_dqn_atomic_disk_checkpoint_round_trip_matches_resume(tmp_path):
    source = BernoulliMetaDQN(cfg(), seed=711)
    source.train(cost=0.035, steps=17)
    path = tmp_path / "nested" / "agent.pt"
    saved = source.save_checkpoint(path)
    assert saved == path and path.is_file()

    restored = BernoulliMetaDQN(cfg(), seed=711)
    restored.load_checkpoint_file(path)
    source.train(cost=0.035, steps=19)
    restored.train(cost=0.035, steps=19)
    assert restored.training_steps == source.training_steps
    assert restored.gradient_steps == source.gradient_steps
    assert restored.episodes_completed_total == source.episodes_completed_total
    for key, value in source.online.state_dict().items():
        assert torch.equal(value, restored.online.state_dict()[key])
    for key, value in source.target.state_dict().items():
        assert torch.equal(value, restored.target.state_dict()[key])
    np.testing.assert_array_equal(source.replay.s, restored.replay.s)
    np.testing.assert_array_equal(source.replay.a, restored.replay.a)


def test_dqn_disk_checkpoint_rejects_corrupt_file_without_mutating_agent(tmp_path):
    path = tmp_path / "corrupt.pt"
    path.write_bytes(b"not a torch checkpoint")
    agent = BernoulliMetaDQN(cfg(), seed=712)
    with pytest.raises(ValueError, match="unreadable or corrupt"):
        agent.load_checkpoint_file(path)
    assert agent.training_steps == 0


def test_dqn_disk_checkpoint_missing_path_is_explicit(tmp_path):
    agent = BernoulliMetaDQN(cfg(), seed=713)
    with pytest.raises(FileNotFoundError):
        agent.load_checkpoint_file(tmp_path / "missing.pt")


def test_dqn_atomic_save_failure_preserves_previous_checkpoint(tmp_path, monkeypatch):
    agent = BernoulliMetaDQN(cfg(), seed=714)
    path = tmp_path / "agent.pt"
    path.write_bytes(b"previous-valid-artifact")

    def fail_save(checkpoint, handle):
        handle.write(b"partial")
        raise OSError("simulated disk failure")

    monkeypatch.setattr(agent.torch, "save", fail_save)
    with pytest.raises(OSError, match="simulated disk failure"):
        agent.save_checkpoint(path)
    assert path.read_bytes() == b"previous-valid-artifact"
    assert list(tmp_path.glob(".agent.pt.*.tmp")) == []
