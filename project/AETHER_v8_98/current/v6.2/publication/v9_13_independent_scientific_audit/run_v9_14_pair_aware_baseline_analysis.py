#!/usr/bin/env python3
"""Reproduce the v9.14 post-hoc pair-aware fixed-baseline analysis.

This script intentionally reads the already-frozen corrected H3/H4 raw roots.
The contrast was not preregistered as primary and must remain exploratory.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from scipy.stats import t as student_t

HERE = Path(__file__).resolve().parent
RAW = HERE / "results" / "H3_H4_raw.json"
OUT = HERE / "results" / "v9_14_pair_aware_fixed_baseline_reanalysis.json"
SEED = 20261206
BOOT = 20000

def main() -> None:
    rows = json.loads(RAW.read_text())["rows"]
    differences = np.asarray([r["dynamic"] - r["fixed_prior"] for r in rows], dtype=float)
    n = len(differences)
    rng = np.random.default_rng(SEED)
    boot = differences[rng.integers(0, n, size=(BOOT, n))].mean(axis=1)
    sd = float(differences.std(ddof=1))
    t_stat = float(differences.mean() / (sd / np.sqrt(n)))
    result = {
        "classification": "post_hoc_exploratory_pair_aware_fixed_baseline_reanalysis",
        "n_paired_roots": n,
        "primary_fixed_baseline_definition": (
            "Complete the three projects with highest fixed stakes under the "
            "signal-independent prior ranking; equal priors make this set {0,1,3}. "
            "Each selected project receives both diagnostic computations."
        ),
        "dynamic_mean": float(np.mean([r["dynamic"] for r in rows])),
        "pair_aware_fixed_prior_mean": float(np.mean([r["fixed_prior"] for r in rows])),
        "dynamic_minus_pair_aware_fixed_prior_mean": float(differences.mean()),
        "paired_sd": sd,
        "bootstrap_replicates": BOOT,
        "bootstrap_seed": SEED,
        "bootstrap_ci95_percentile": [
            float(np.quantile(boot, .025)), float(np.quantile(boot, .975))
        ],
        "paired_t": t_stat,
        "df": n - 1,
        "p_one_sided_descriptive": float(student_t.sf(t_stat, n - 1)),
        "status": (
            "Not preregistered as primary; exploratory only. Same corrected "
            "64 roots as H3/H4; do not describe as confirmatory."
        ),
        "secondary_equal_split_mean": float(np.mean([r["equal"] for r in rows])),
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
