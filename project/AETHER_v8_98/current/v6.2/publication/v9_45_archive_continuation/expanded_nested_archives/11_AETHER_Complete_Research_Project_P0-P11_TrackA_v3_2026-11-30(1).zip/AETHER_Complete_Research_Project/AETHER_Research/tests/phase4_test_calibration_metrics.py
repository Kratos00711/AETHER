import numpy as np
from scripts.run_statistical_calibration import ece_top, metrics


def test_perfect_confident_predictions_have_zero_ece_and_finite_scores():
    p = np.array([[1., 0., 0.], [0., 1., 0.], [0., 0., 1.]])
    y = np.array([0, 1, 2])
    ece, bins = ece_top(p, y)
    m = metrics(p, y)
    assert ece == 0.0
    assert m["top_label_ece_10bin"] == 0.0
    assert m["mean_classwise_ece_10bin"] == 0.0
    assert m["log_loss"] > 0.0  # clipping keeps the score finite
    assert sum(x["n"] for x in bins) == 3


def test_uniform_forecast_ece_is_zero_for_balanced_labels():
    p = np.full((6, 3), 1/3)
    y = np.array([0, 1, 2, 0, 1, 2])
    ece, _ = ece_top(p, y)
    assert abs(ece) < 1e-12
