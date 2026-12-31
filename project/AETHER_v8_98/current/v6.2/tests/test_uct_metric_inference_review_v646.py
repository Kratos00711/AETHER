import json
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))
from uct_metric_inference_review_v646 import fit_within_world


def _synthetic_rows():
    rows = []
    for world in range(5):
        for run in range(8):
            x = float(run - 3.5)
            rows.append({
                "world_index": world,
                "mean_four_candidate_regret": 2.0 * world + 0.4 * x,
                "strict_all_eight_common_support_disagreement": 0.1 * world + x,
                "tree_nodes_total": float(run % 3),
                "search_wall_seconds": float(run * run) * 1e-4,
            })
    return rows


def test_within_world_fit_is_invariant_to_world_level_offsets():
    rows = _synthetic_rows()
    beta_a, _ = fit_within_world(rows, "strict_all_eight_common_support_disagreement")
    shifted = []
    for row in rows:
        z = dict(row)
        z["mean_four_candidate_regret"] += 1000.0 * z["world_index"]
        z["strict_all_eight_common_support_disagreement"] += 17.0 * z["world_index"]
        shifted.append(z)
    beta_b, _ = fit_within_world(shifted, "strict_all_eight_common_support_disagreement")
    assert np.isclose(beta_a, beta_b, atol=1e-12)


def test_review_output_reconstructs_original_metric_exactly():
    root = ROOT
    p = root / "results/dev/uct_metric_inference_review_v6_46.json"
    data = json.loads(p.read_text())
    assert data["max_abs_error_reconstructing_v644_disagreement"] == 0.0
    assert data["run_records_reconstructed"] == 9216
    assert len(data["condition_results"]) == 12


def test_strict_common_support_intervals_are_positive_in_development_reanalysis():
    root = ROOT
    data = json.loads((root / "results/dev/uct_metric_inference_review_v6_46.json").read_text())
    for row in data["condition_results"]:
        lo, hi = row["strict_common_support_adjusted"]["bootstrap_percentile_95_interval"]
        assert 0.0 < lo < hi
