import numpy as np
import pytest

from aether_v6.rollout_sequence_diagnostics_v661 import diagnose_rollout_sequence


def test_reports_ordered_sequence_dependence_and_batch_summaries():
    rng = np.random.default_rng(41)
    eps = rng.normal(0, 1, 400)
    x = np.empty_like(eps)
    x[0] = eps[0]
    for i in range(1, len(x)):
        x[i] = 0.65 * x[i - 1] + eps[i]
    out = diagnose_rollout_sequence(x, q_star=0.25, batch_size=20, max_lag=10)
    assert out["n"] == 400
    assert out["complete_batches"] == 20
    assert len(out["batch_means"]) == 20
    assert out["hac_to_iid_se_ratio"] > 1
    assert out["calibration_status"] == "UNRESOLVED_ADAPTIVE_SEQUENCE"
    assert "conflates" in out["interpretation"]


def test_constant_sequence_is_finite_and_does_not_claim_calibration():
    out = diagnose_rollout_sequence(np.ones(20), q_star=1.0, batch_size=5, max_lag=3)
    assert out["deviation_from_q_star"] == 0
    assert out["naive_iid_se_descriptive_only"] == 0
    assert out["batch_means_se_sensitivity_only"] == 0
    assert out["calibration_status"] == "UNRESOLVED_ADAPTIVE_SEQUENCE"


@pytest.mark.parametrize("values", [[1, 2, 3], [[1, 2], [3, 4]], [1] * 7,
                                     [1, 2, 3, 4, 5, 6, 7, float("nan")]])
def test_invalid_sequences_rejected(values):
    with pytest.raises(ValueError):
        diagnose_rollout_sequence(values, q_star=1.0)


def test_invalid_controls_rejected():
    x = np.arange(20, dtype=float)
    with pytest.raises(ValueError):
        diagnose_rollout_sequence(x, 1.0, batch_size=1)
    with pytest.raises(ValueError):
        diagnose_rollout_sequence(x, 1.0, max_lag=20)
    with pytest.raises(ValueError):
        diagnose_rollout_sequence(x, float("nan"))


def test_rollout_calibration_api_labels_q_star_deviation_explicitly():
    from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree
    from aether_v6.uct_rollout_sampler import UCTLeafRolloutSampler
    cfg = BanditTreeConfig(depth=2, reward_model="uncorrelated_uniform",
                           uncorrelated_low=0.0, uncorrelated_high=1.0,
                           uncorrelated_observation_noise_variance=0.0025)
    env = sample_bandit_tree(cfg, 22)
    sampler = UCTLeafRolloutSampler(env, pst_height=1, seed=100)
    result = sampler.calibrate(("0", "RIGHT"), 16)
    assert result.deviation_from_q_star == result.bias
    assert result.naive_iid_z_score_descriptive_only == result.naive_iid_z_score
