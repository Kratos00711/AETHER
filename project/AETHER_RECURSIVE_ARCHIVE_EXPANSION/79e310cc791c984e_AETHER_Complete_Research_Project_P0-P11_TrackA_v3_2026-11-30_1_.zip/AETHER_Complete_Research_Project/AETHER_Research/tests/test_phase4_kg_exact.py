from __future__ import annotations

import numpy as np
import pytest

from triage.envs.arena_n import PAYOFF
from triage.models.dirichlet_model import DirichletOpponentModel
from triage.planners.triage_policy import (
    _action_kg, _action_kg_exact, _best_kg_action,
    estimate_decomposition, route_think,
)


def _nontrivial_model():
    model = DirichletOpponentModel()
    model.counts[:] = np.asarray([
        [2, 3, 1, 0, 1], [4, 1, 0, 2, 1], [1, 2, 3, 1, 0],
        [0, 1, 2, 3, 4], [3, 2, 1, 0, 2], [2, 2, 2, 2, 2],
    ], dtype=float)
    return model


def test_exact_kg_matches_high_sample_monte_carlo_reference():
    model = _nontrivial_model()
    qhat = np.einsum("ij,ij->i", model.mean(), np.asarray(PAYOFF, dtype=float))
    counts = np.zeros(6, dtype=int)
    legal = tuple(range(6))
    for action in legal:
        exact = _action_kg_exact(model, qhat, counts, action, legal, batch_size=2)
        mc = _action_kg(
            model, qhat, counts, action, legal, batch_size=2,
            rng=np.random.default_rng(99 + action), mc_samples=200_000,
            posterior_mean=model.mean(),
        )
        assert exact >= 0
        assert mc == pytest.approx(exact, abs=0.005)


def test_exact_kg_is_deterministic_and_rejects_unsupported_batch():
    model = _nontrivial_model()
    qhat = np.einsum("ij,ij->i", model.mean(), np.asarray(PAYOFF, dtype=float))
    counts = np.zeros(6, dtype=int)
    a = _best_kg_action(model, qhat, counts, tuple(range(6)), batch_size=2,
                        seed=1, mc_samples=64, estimator="exact")
    b = _best_kg_action(model, qhat, counts, tuple(range(6)), batch_size=2,
                        seed=999, mc_samples=64, estimator="exact")
    assert a == b
    with pytest.raises(ValueError):
        _best_kg_action(model, qhat, counts, tuple(range(6)), batch_size=7,
                        seed=1, mc_samples=64, estimator="exact")


def test_p4_decomposition_uses_shared_crr_contract_and_preserves_raw_evpi():
    model = _nontrivial_model()
    d = estimate_decomposition(model, n_models=256, rollout_count=8,
                               n_rollout_replicates=32, seed=17)
    assert d.raw_evpi >= -1e-12
    assert d.evpi == pytest.approx(max(0.0, d.raw_evpi))
    assert d.computational_regret >= 0
    assert 0 <= d.crr <= 1
    assert d.crr_status in ("defined", "negative_finite_sample_evpi_clipped", "zero_total_regret")


def test_p4_exact_kg_and_crr_power_modes_respect_hard_budget():
    model = _nontrivial_model()
    for estimator, power in (("exact", 1.0), ("mc", 0.0), ("mc", 0.5)):
        result = route_think(
            model, mode="budget_constrained", simulation_budget=12,
            batch_size=2, min_batches=1, seed=5, n_models=256,
            kg_mc_samples=64, kg_estimator=estimator,
            crr_discount_power=power,
        )
        assert result.simulations <= 12
        assert result.simulations % 2 == 0
        assert result.action in range(6)
        assert result.route == "ACT"


def test_development_kg_calibration_shows_mc_error_decreases_with_sample_count():
    import json
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    data = json.loads((root / "results/phase4/P4_DEVELOPMENT_INVESTIGATION.json").read_text())
    for batch in ("2", "4"):
        small = data["kg_estimator_validation"]["batch_size_results"][batch]["32"]
        large = data["kg_estimator_validation"]["batch_size_results"][batch]["1024"]
        assert large["mean_absolute_error"] < small["mean_absolute_error"]
        assert large["exact_best_action_agreement"] >= small["exact_best_action_agreement"]
    p5_setting = data["kg_estimator_validation"]["batch_size_results"]["4"]["32"]
    assert p5_setting["exact_best_action_agreement"] < 0.8
