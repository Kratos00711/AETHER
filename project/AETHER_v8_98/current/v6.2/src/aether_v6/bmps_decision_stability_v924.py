"""Development-only Monte Carlo decision-stability audit for the v9.19 BMPS candidate."""
from __future__ import annotations
import numpy as np
from .aether_bmps_adapter_v919 import choose_aether_bmps_action


def audit_decision_stability(*, states=None, costs=(0.005, 0.01, 0.02),
                             horizons=(1, 2, 5), sample_sizes=(128, 512, 2048),
                             replicates=32, seed: int | None = None,
                             manifest_rng_bindings=None,
                             diagnostic_root_id: str | None = None,
                             legacy_rng_mode: str | None = None):
    """Measure action/STOP frequencies across independent MC seeds.

    This is a numerical-stability audit of the fixed one-step candidate, not
    policy-value evaluation. Horizon is varied explicitly to expose whether
    the candidate's ranking changes with remaining horizon. Legacy seed use is
    blocked unless explicitly selected with
    ``legacy_rng_mode='historical_compatibility'``.
    """
    if states is None:
        states = [
            {"name": "symmetric_prior", "alpha": [1, 1], "beta": [1, 1]},
            {"name": "clear_leader", "alpha": [8, 2], "beta": [2, 8]},
            {"name": "close_posterior", "alpha": [6, 4], "beta": [5, 5]},
            {"name": "three_arm_mixed", "alpha": [7, 4, 3], "beta": [3, 6, 7]},
        ]
    if not isinstance(replicates, int) or isinstance(replicates, bool) or replicates < 2:
        raise ValueError("replicates must be an integer >= 2")
    manifest_mode = manifest_rng_bindings is not None
    if legacy_rng_mode not in {None, "historical_compatibility"}:
        raise ValueError("legacy_rng_mode must be None or historical_compatibility")
    if manifest_mode:
        if seed is not None:
            raise ValueError("seed must be None when manifest_rng_bindings are supplied")
        if legacy_rng_mode is not None:
            raise ValueError("legacy_rng_mode cannot be combined with manifest RNG bindings")
        if not isinstance(diagnostic_root_id, str) or not diagnostic_root_id.strip():
            raise ValueError("diagnostic_root_id is required in manifest-bound mode")
        if getattr(manifest_rng_bindings, "handoff_scope", None) != "shared_sqlite_manifest_registry":
            raise TypeError("manifest RNG bindings must durably register diagnostic uint32 handoffs")
        if not callable(getattr(manifest_rng_bindings, "uint32_seeds", None)):
            raise TypeError("manifest_rng_bindings must provide uint32_seeds(...)")
        lineage = {"mode": "manifest_bound", "root_id": diagnostic_root_id,
                   "handoff_record": None}
    elif diagnostic_root_id is not None:
        raise ValueError("diagnostic_root_id requires manifest_rng_bindings")
    else:
        if legacy_rng_mode != "historical_compatibility":
            raise ValueError("legacy RNG requires explicit legacy_rng_mode='historical_compatibility'")
        if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
            raise ValueError("seed must be a non-negative integer")
        root = np.random.SeedSequence(seed)
        child_seeds = iter(root.spawn(len(states) * len(costs) * len(horizons) * len(sample_sizes) * replicates))
        lineage = {"mode": "legacy_seed", "seed": seed}
    if any(not isinstance(h, int) or isinstance(h, bool) or h < 1 for h in horizons):
        raise ValueError("horizons must contain positive integers")
    if any(not isinstance(n, int) or isinstance(n, bool) or n < 128 for n in sample_sizes):
        raise ValueError("sample_sizes must contain integers >= 128")
    if any(not np.isfinite(c) or c <= 0 for c in costs):
        raise ValueError("costs must be finite and strictly positive")

    rows = []
    total = len(states) * len(costs) * len(horizons) * len(sample_sizes)
    if manifest_mode:
        call_seeds, handoff_record = manifest_rng_bindings.uint32_seeds(
            root_id=diagnostic_root_id, role="diagnostic",
            purpose="bmps-decision-stability-call-seeds", count=total * replicates)
        call_seeds = [int(x) for x in call_seeds]
        if len(set(call_seeds)) != len(call_seeds):
            raise RuntimeError("duplicate uint32 seed in manifest-bound diagnostic stream")
        lineage["handoff_record"] = handoff_record
        call_seed_iter = iter(call_seeds)
    else:
        call_seed_iter = None
    for state in states:
        a = np.asarray(state["alpha"], dtype=float)
        b = np.asarray(state["beta"], dtype=float)
        if a.ndim != 1 or b.shape != a.shape or len(a) < 2 or np.any(a <= 0) or np.any(b <= 0):
            raise ValueError(f"invalid posterior state: {state.get('name', 'unnamed')}")
        for cost in costs:
            for horizon in horizons:
                for n in sample_sizes:
                    counts = {"STOP": 0, **{f"COMPUTE_ARM_{i}": 0 for i in range(len(a))}}
                    selected_rates = []
                    for _ in range(replicates):
                        if manifest_mode:
                            call_seed = next(call_seed_iter)
                        else:
                            s = next(child_seeds)
                            call_seed = int(np.random.default_rng(s).integers(0, 2**32, dtype=np.uint32))
                        d = choose_aether_bmps_action(a, b, float(cost), int(horizon)-1,
                                                      mc_samples=int(n), seed=call_seed)
                        label = "STOP" if d.action is None else f"COMPUTE_ARM_{d.action}"
                        counts[label] += 1
                        if d.rate is not None:
                            selected_rates.append(float(d.rate))
                    frequencies = {k: v / replicates for k, v in counts.items()}
                    rows.append({
                        "state": state["name"], "alpha": a.astype(int).tolist(),
                        "beta": b.astype(int).tolist(), "cost": float(cost),
                        "remaining_horizon": int(horizon), "mc_samples": int(n),
                        "replicates": replicates, "action_counts": counts,
                        "action_frequencies": frequencies,
                        "stop_frequency": frequencies["STOP"],
                        "compute_any_frequency": 1.0 - frequencies["STOP"],
                        "conditional_compute_arm_frequencies": {
                            k: (v / (1.0 - frequencies["STOP"])) if frequencies["STOP"] < 1.0 else None
                            for k, v in frequencies.items() if k != "STOP"
                        },
                        "dominant_action_frequency": max(frequencies.values()),
                        "mean_selected_reduction_per_cost": float(np.mean(selected_rates)) if selected_rates else None,
                    })
    # Horizon invariance is structural: adapter only checks remaining == 0.
    return {
        "classification": "development_only_monte_carlo_decision_stability_audit",
        "candidate": "v9.19 one-step expected-EVPI-reduction heuristic",
        "seed": seed, "rng_lineage": {**lineage,
            "call_seed_count": (len(call_seeds) if manifest_mode else total * replicates),
            "bindings_audit": (manifest_rng_bindings.audit_record() if manifest_mode else None)},
        "replicates_per_cell": replicates,
        "design": {"costs": list(map(float, costs)), "horizons": list(horizons),
                   "sample_sizes": list(sample_sizes), "states": states},
        "rows": rows,
        "structural_findings": [
            "For every positive remaining horizon, the adapter uses the same one-step action rule; horizon magnitude does not enter action values.",
            "At zero remaining horizon the adapter always returns STOP.",
            "Monte Carlo seed variation can change selected arm or STOP near the ratio threshold.",
            "Action-frequency stability is not a guarantee of policy-value stability or general AETHER correctness."
        ],
        "limitations": [
            "Finite posterior-state grid; not a population-wide stability guarantee.",
            "Independent Monte Carlo seeds estimate algorithmic decision variability, not evaluation-world uncertainty.",
            "No confirmatory seeds, benchmark superiority claims, or external-validity claims."
        ]
    }
