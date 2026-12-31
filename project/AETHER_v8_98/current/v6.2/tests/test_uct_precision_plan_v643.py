import importlib.util
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "experiments" / "uct_precision_plan_v643.py"
spec = importlib.util.spec_from_file_location("v643", P)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def test_cluster_projection_is_reproducible_and_keeps_cluster_size():
    rows = []
    for w in range(12):
        for r in range(8):
            x = (r - 3.5) + w * 0.01
            y = 0.6 * (r - 3.5) + ((w % 3) - 1) * 0.02
            rows.append({"world_index": w, "regret_centered": x, "disagreement_centered": y})
    a = mod.cluster_projection(rows, 24, n_boot=100, seed=9)
    b = mod.cluster_projection(rows, 24, n_boot=100, seed=9)
    assert a == b
    assert a["bootstrap_valid_draws"] == 100
    assert 0 <= a["projected_half_width"] <= 1


def test_cluster_projection_rejects_incomplete_world():
    rows = ([{"world_index": 0, "regret_centered": float(i), "disagreement_centered": float(i)} for i in range(8)] +
            [{"world_index": 1, "regret_centered": float(i), "disagreement_centered": float(i)} for i in range(7)])
    try:
        mod.cluster_projection(rows, 10, n_boot=10)
    except ValueError as exc:
        assert "expected 8" in str(exc)
    else:
        raise AssertionError("incomplete cluster should be rejected")


def test_corr_rejects_constant_input():
    assert mod.corr([1, 1, 1], [1, 2, 3]) is None
