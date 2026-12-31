"""Reproducible mpmath-vs-SciPy IDS reference cross-check for v6.11."""
import json
import numpy as np
from aether_v6.ids_quadrature import beta_bernoulli_ids_reference
from aether_v6.ids_high_precision_reference import beta_bernoulli_ids_high_precision

STATES = [
    ("uniform_k2", [1, 1], [1, 1]),
    ("asymmetric_k3", [2, 3, 4], [3, 2, 5]),
    ("half_shape_k2", [0.5, 0.7], [0.8, 0.6]),
    ("asymmetric_k4", [1.2, 2.4, 3.1, 1.8], [2.1, 1.1, 2.7, 3.3]),
]

rows = []
for name, a, b in STATES:
    hp = beta_bernoulli_ids_high_precision(a, b, dps=40)
    sp = beta_bernoulli_ids_reference(a, b)
    errs = [float(np.max(np.abs(x-y))) for x, y in zip(hp, sp)]
    rows.append({"state": name, "arms": len(a), "max_abs_error": {
        "expected_regret": errs[0], "mutual_information": errs[1],
        "variance_information": errs[2], "pstar": errs[3]},
        "high_precision_dps": 40})

out = {"version": "v6.11", "method": "mpmath tanh-sinh vs SciPy logit QUADPACK",
       "scope": "four supported-domain states; 2-4 arms; all Beta shapes >= 0.5",
       "states": rows,
       "max_error_by_statistic": {key: max(r["max_abs_error"][key] for r in rows)
          for key in rows[0]["max_abs_error"]},
       "interpretation": "Independent numerical cross-check over this finite test set only; not a universal error bound."}
print(json.dumps(out, indent=2))
