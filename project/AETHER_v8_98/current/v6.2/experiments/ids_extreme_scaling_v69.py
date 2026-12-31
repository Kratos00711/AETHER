"""Extreme-shape and arm-count stress audit for IDS/V-IDS statistics."""
from __future__ import annotations
import json
import warnings
from pathlib import Path
import numpy as np
from scipy.integrate import IntegrationWarning
from aether_v6.bandit_baselines import ids_statistics
from aether_v6.ids_quadrature import beta_bernoulli_ids_reference

STATES = {
    "2arm_moderate": ([1.2, 2.5], [2.1, 1.4]),
    "3arm_mixed": ([0.7, 2.4, 5.0], [1.8, 1.3, 2.0]),
    "4arm_neartie": ([4, 5, 4.5, 6], [5, 4, 5.5, 4]),
    "5arm_diffuse": ([0.8, 1.2, 2.0, 3.0, 1.5], [1.5, 1.1, 2.2, 1.4, 2.5]),
    "8arm_mixed": ([0.8, 1.1, 1.4, 1.7, 2.0, 2.3, 2.6, 2.9], [2.9, 2.6, 2.3, 2.0, 1.7, 1.4, 1.1, 0.8]),
}
EXTREME = {
    "very_small_shapes_2arm": ([0.05, 0.08], [0.07, 0.06]),
    "very_small_shapes_3arm": ([0.05, 0.2, 3.0], [0.08, 4.0, 0.1]),
    "high_concentration_3arm": ([500, 510, 490], [500, 490, 510]),
    "near_boundary_4arm": ([1000, 2, 3, 4], [1, 1000, 1000, 1000]),
}


def main():
    result = {
        "method": "adaptive Beta quadrature reference vs repeated independent posterior Monte Carlo",
        "seed_base": 69000,
        "sample_sizes": [20_000, 100_000, 200_000],
        "replicates_per_size": 3,
        "states": {},
        "extreme_reference_checks": {},
    }
    max_errors = {k: 0.0 for k in ("delta", "mutual_information", "variance_information", "pstar")}
    names = list(max_errors)
    for si, (name, (a, b)) in enumerate(STATES.items()):
        ref = beta_bernoulli_ids_reference(a, b)
        row = {"arm_count": len(a), "quadrature_pstar_sum": float(np.sum(ref[3])), "sample_sizes": {}}
        for ni, n in enumerate(result["sample_sizes"]):
            reps = []
            for r in range(result["replicates_per_size"]):
                mc = ids_statistics(a, b, n_samples=n, seed=69000 + si * 1000 + ni * 10 + r)
                errors = {}
                for key, got, expected in zip(names, mc, ref):
                    err = float(np.max(np.abs(np.asarray(got) - np.asarray(expected))))
                    errors[key] = err
                    max_errors[key] = max(max_errors[key], err)
                reps.append(errors)
            row["sample_sizes"][str(n)] = {
                "replicate_max_abs_errors": reps,
                "mean_max_abs_error_by_statistic": {
                    key: float(np.mean([rep[key] for rep in reps])) for key in names
                },
            }
        result["states"][name] = row
    for name, (a, b) in EXTREME.items():
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", IntegrationWarning)
            try:
                beta_bernoulli_ids_reference(a, b)
                outcome = "reference_returned"
                error = None
            except ArithmeticError as exc:
                outcome = "rejected_unresolved_quadrature"
                error = str(exc)
        result["extreme_reference_checks"][name] = {
            "outcome": outcome,
            "captured_integration_warnings": len(caught),
            "message": error,
        }
    result["maximum_observed_mc_errors"] = max_errors
    result["interpretation"] = (
        "Finite-grid development diagnostic only. Quadrature warnings now invalidate a reference result. "
        "Very small Beta shapes may be rejected rather than treated as calibrated; this is an explicit limitation."
    )
    path = Path(__file__).resolve().parents[1] / "results" / "dev" / "ids_extreme_scaling_v6_9.json"
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"result": str(path), "maximum_observed_mc_errors": max_errors,
                      "extreme_reference_checks": result["extreme_reference_checks"]}, indent=2))

if __name__ == "__main__":
    main()
