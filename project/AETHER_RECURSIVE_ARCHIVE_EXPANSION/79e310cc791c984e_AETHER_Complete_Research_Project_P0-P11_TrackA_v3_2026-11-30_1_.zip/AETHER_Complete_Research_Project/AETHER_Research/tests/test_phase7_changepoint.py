from __future__ import annotations

import numpy as np
import pytest

from triage.models.changepoint import CategoricalBOCPD


def test_bocpd_probabilities_and_predictive_are_normalized():
    model = CategoricalBOCPD(hazard=0.05, max_run_length=32)
    for i in range(20):
        model.update(i % 2, i % 5)
    assert np.all(np.isfinite(model.run_probabilities))
    assert np.all(model.run_probabilities >= 0)
    assert np.allclose(model.run_probabilities.sum(axis=1), 1.0)
    assert np.allclose(model.mean().sum(axis=1), 1.0)
    assert np.all(model.mean() >= 0)


def test_bocpd_reacts_to_a_strong_categorical_change():
    model = CategoricalBOCPD(hazard=0.05, max_run_length=64)
    for _ in range(40):
        model.update(0, 0)
    alarm_probabilities = [model.update(0, 4) for _ in range(3)]
    assert max(alarm_probabilities) > 0.25


def test_bocpd_contexts_are_independent_and_resettable():
    model = CategoricalBOCPD()
    for _ in range(10):
        model.update(0, 2)
    before = model.predictive(1).copy()
    model.reset_context(0)
    assert np.allclose(model.predictive(1), before)
    assert model.observations[0] == 0
    assert model.last_changepoint_probability[0] == 0.0


@pytest.mark.parametrize("context,category", [(-1, 0), (6, 0), (0, 5), (True, 0)])
def test_bocpd_rejects_invalid_indices(context, category):
    model = CategoricalBOCPD()
    with pytest.raises(ValueError):
        model.update(context, category)
