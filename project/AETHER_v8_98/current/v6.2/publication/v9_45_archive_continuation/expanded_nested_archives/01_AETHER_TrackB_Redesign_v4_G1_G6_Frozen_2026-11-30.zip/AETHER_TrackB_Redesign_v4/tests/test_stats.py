from aether_v4.stats import bootstrap_mean_ci, required_n_superiority, required_n_noninferiority


def test_bootstrap_and_power_helpers():
    vals = [0.1, 0.2, 0.15, 0.12, 0.18]
    mu, lo, hi, se = bootstrap_mean_ci(vals, reps=500, seed=1)
    assert lo <= mu <= hi
    assert se > 0
    assert required_n_superiority(0.1, 0.05, 0.01) >= 2
    assert required_n_noninferiority(0.01, 0.05, 0.02) >= 2
