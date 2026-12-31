"""Independent development validation of the BAMCP Double-loop domain/prior."""
from __future__ import annotations
import json
import math
import random
from pathlib import Path

from aether_v6.bamcp_double_loop_v764 import (
    ACTION_A, ACTION_B, DIRICHLET_COMPONENT_ALPHA, DoubleLoopSpec,
    LazyRootSampledModel, STATE_COUNT, dirichlet_parameters,
    initial_transition_counts, posterior_predictive, validate_source_domain,
)


def run(draws: int = 50_000, seed: int = 76405) -> dict:
    if draws < 10_000:
        raise ValueError("at least 10,000 draws required for this diagnostic")
    spec = DoubleLoopSpec()
    structure = validate_source_domain()
    zero = initial_transition_counts()
    prior = dirichlet_parameters(zero)
    assert all(abs(x - DIRICHLET_COMPONENT_ALPHA) < 1e-15
               for s in prior for a in s for x in a)
    predictive = posterior_predictive(zero, 0, ACTION_A)
    assert all(abs(x - 1 / STATE_COUNT) < 1e-15 for x in predictive)

    # Validate the Dirichlet row sampler against analytic first and second
    # moments for alpha_i=1/9 and total concentration alpha_0=1.
    rng = random.Random(seed)
    sums = [0.0] * STATE_COUNT
    squares = [0.0] * STATE_COUNT
    for _ in range(draws):
        model = LazyRootSampledModel(zero, seed=rng.getrandbits(64))
        row = model.row(0, ACTION_A)
        assert model.sampled_rows == 1
        assert model.row(0, ACTION_A) is row
        assert model.sampled_rows == 1
        assert abs(math.fsum(row) - 1.0) < 1e-12
        for i, value in enumerate(row):
            sums[i] += value
            squares[i] += value * value
    means = [x / draws for x in sums]
    variances = [squares[i] / draws - means[i] ** 2 for i in range(STATE_COUNT)]
    alpha_i = DIRICHLET_COMPONENT_ALPHA
    alpha_0 = STATE_COUNT * alpha_i
    expected_mean = alpha_i / alpha_0
    expected_variance = alpha_i * (alpha_0 - alpha_i) / (alpha_0 ** 2 * (alpha_0 + 1))
    max_mean_error = max(abs(x - expected_mean) for x in means)
    max_variance_error = max(abs(x - expected_variance) for x in variances)
    # Conservative Monte Carlo tolerances, fixed before evaluating output.
    mean_tolerance = 0.0045
    variance_tolerance = 0.0030
    passed = max_mean_error < mean_tolerance and max_variance_error < variance_tolerance
    return {
        "schema": "aether.bamcp-double-loop-prior-validation.v1",
        "classification": "DEVELOPMENT_ONLY_NOT_CONFIRMATORY_NOT_PAPER_REPRODUCTION",
        "seed": seed, "draws_per_row": draws,
        "source_domain": structure,
        "spec": {"gamma": spec.gamma, "environment_steps": spec.environment_steps,
                 "prior_component_alpha": spec.prior_component_alpha,
                 "prior_total_concentration": alpha_0},
        "analytic_dirichlet_reference": {"component_mean": expected_mean,
                                          "component_variance": expected_variance},
        "monte_carlo": {"component_means": means, "component_variances": variances,
                        "max_abs_mean_error": max_mean_error,
                        "max_abs_variance_error": max_variance_error,
                        "mean_tolerance": mean_tolerance,
                        "variance_tolerance": variance_tolerance},
        "lazy_sampling": {"one_row_drawn_on_first_visit": True,
                          "same_row_cached_within_model": True,
                          "fresh_model_required_per_simulation": True},
        "status": "PASS" if passed else "FAIL",
        "limitations": [
            "This validates the prior row sampler, not the complete BAMCP planner.",
            "Reward function for sampled non-true transitions is an explicit zero-default operationalization.",
            "No paper-scale 1000-step online benchmark or 0.25-second planning sweep was run.",
            "No reported BAMCP mean-return reproduction is claimed.",
        ],
    }


if __name__ == "__main__":
    result = run()
    out = Path(__file__).resolve().parents[1] / "results" / "dev" / "bamcp_double_loop_prior_validation_v765.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("schema", "draws_per_row", "status", "monte_carlo")}, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(1)
