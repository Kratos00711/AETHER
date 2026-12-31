import numpy as np
import pytest
from aether_v6.estimators import estimate_evpi, estimate_rcomp, estimate_total_regret


@pytest.mark.parametrize("seed", [3, 17, 2026, 99173])
def test_samplewise_regret_decomposition_closes(seed):
    rng = np.random.default_rng(seed)
    q = rng.normal(size=(257, 5))
    actions = rng.integers(0, 5, size=257)
    evpi = estimate_evpi(q)
    rcomp = estimate_rcomp(q, actions)
    total = estimate_total_regret(q, actions)
    assert total == pytest.approx(evpi + rcomp, abs=1e-12)


def test_evpi_and_rcomp_share_same_bayes_reference():
    q = np.array([[1.0, 0.0], [0.0, 1.0], [0.6, 0.4], [0.2, 0.8]])
    actions = np.array([0, 1, 0, 1])
    evpi = estimate_evpi(q)
    rcomp = estimate_rcomp(q, actions)
    total = estimate_total_regret(q, actions)
    assert total == pytest.approx(evpi + rcomp)
