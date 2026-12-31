import numpy as np
import pytest
from aether_v6.g2_intervals import regret_component_intervals


def test_tie_case_intervals_contain_exact_population_components():
    q_types = np.array([[1., 0.], [0., 1.], [.5, .5], [.2, .2]])
    rng = np.random.default_rng(991)
    idx = rng.integers(0, 4, size=500)
    q = q_types[idx]
    actions = rng.integers(0, 2, size=len(idx))
    ci = regret_component_intervals(q, actions, alpha=.05)
    assert ci['evpi'][0] <= .25 <= ci['evpi'][1]
    assert ci['rcomp'][0] <= 0.0 <= ci['rcomp'][1]
    assert ci['rtotal'][0] <= .25 <= ci['rtotal'][1]
    assert ci['method'].endswith('known_bounds')


def test_unique_best_case_contains_truth():
    probs = np.array([.12,.18,.20,.16,.19,.15])
    q_types = np.array([[.95,.30,.45],[.85,.55,.20],[.20,.90,.40],
                        [.40,.82,.55],[.35,.50,.88],[.55,.42,.78]])
    rng = np.random.default_rng(992)
    idx = rng.choice(6, size=1200, p=probs)
    q = q_types[idx]
    actions = rng.choice(3, size=len(idx), p=[.45,.35,.20])
    ci = regret_component_intervals(q, actions, alpha=.05)
    mu = probs @ q_types
    truth_evpi = probs @ q_types.max(axis=1) - mu.max()
    truth_rc = mu.max() - sum(probs[k] * sum([.45,.35,.20][a] * q_types[k,a] for a in range(3)) for k in range(6))
    truth_rt = truth_evpi + truth_rc
    assert ci['evpi'][0] <= truth_evpi <= ci['evpi'][1]
    assert ci['rcomp'][0] <= truth_rc <= ci['rcomp'][1]
    assert ci['rtotal'][0] <= truth_rt <= ci['rtotal'][1]


def test_rejects_unknown_or_violated_bounds_and_invalid_alpha():
    q = np.array([[0., 1.], [1., 0.], [.5, .5]])
    a = np.array([0, 1, 0])
    with pytest.raises(ValueError):
        regret_component_intervals(q + 2, a)
    with pytest.raises(ValueError):
        regret_component_intervals(q, a, alpha=1.)


def test_rejects_fractional_policy_actions_instead_of_truncating():
    q = np.array([[0., 1.], [1., 0.], [.5, .5]])
    with pytest.raises(ValueError):
        regret_component_intervals(q, np.array([0., 1., .5]))
