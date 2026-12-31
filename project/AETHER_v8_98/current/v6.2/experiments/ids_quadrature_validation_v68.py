"""Compare Monte Carlo IDS statistics with independent Beta-integral quadrature."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from aether_v6.bandit_baselines import ids_statistics
from aether_v6.ids_quadrature import beta_bernoulli_ids_reference

STATES = {
    "skewed_diffuse_3arm": ([0.5, 2.0, 3.0], [0.7, 1.5, 4.0]),
    "concentrated_near_tie_3arm": ([20.0, 21.0, 19.0], [20.0, 20.0, 21.0]),
    "dominant_arm_4arm": ([8.0, 2.0, 3.0, 5.0], [2.0, 8.0, 4.0, 3.0]),
    "highly_skewed_2arm": ([0.3, 0.7], [0.4, 0.6]),
    "symmetric_uniform_5arm": ([1.0]*5, [1.0]*5),
    "close_means_4arm": ([9.0, 10.0, 11.0, 10.0], [11.0, 10.0, 9.0, 10.0]),
    "one_concentrated_best": ([80.0, 4.0, 3.0], [20.0, 6.0, 7.0]),
    "low_concentration_4arm": ([0.6, 0.8, 0.7, 0.9], [0.9, 0.8, 0.7, 0.6]),
}


def main():
    out = {"method": "independent adaptive quadrature vs posterior Monte Carlo", "n_samples": 500_000, "seed_base": 68100, "states": {}}
    max_abs = {"delta": 0.0, "mutual_information": 0.0, "variance_information": 0.0, "pstar": 0.0}
    names = list(max_abs)
    for idx, (name, (a, b)) in enumerate(STATES.items()):
        ref = beta_bernoulli_ids_reference(a, b)
        mc = ids_statistics(a, b, n_samples=out["n_samples"], seed=out["seed_base"] + idx)
        row = {}
        for key, got, expected in zip(names, mc, ref):
            err = np.asarray(got) - np.asarray(expected)
            row[key] = {"max_abs_error": float(np.max(np.abs(err))), "mc": np.asarray(got).tolist(), "quadrature": np.asarray(expected).tolist()}
            max_abs[key] = max(max_abs[key], row[key]["max_abs_error"])
        out["states"][name] = row
    out["maximum_absolute_errors_across_states"] = max_abs
    out["interpretation"] = "Numerical calibration diagnostic only; quadrature is an independent deterministic integral reference, not a symbolic proof. MC estimates remain finite-sample approximations."
    path = Path(__file__).resolve().parents[1] / "results" / "dev" / "ids_quadrature_validation_v6_8.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({"result": str(path), "max_abs_errors": max_abs}, indent=2))

if __name__ == "__main__":
    main()
