"""FDM benchmark prior/sampler invariant audit (v8.90).

This audit checks implementation semantics of the existing BBRL Appendix B
benchmark distributions. It is not a native BBRL reproduction and does not
admit upstream source code.
"""
from __future__ import annotations

from typing import Any

SCHEMA = "aether.bbrl.fdm_sampling_audit.v890"
BENCHMARKS = ("GC", "GDL", "Grid")


def audit_fdm_sampling(seed: int = 20261205) -> dict[str, Any]:
    from .bayes_rl_fdm_benchmarks_v779 import benchmark_pair

    results: dict[str, Any] = {}
    for name in BENCHMARKS:
        accurate_prior, accurate_test = benchmark_pair(name, "accurate")
        inaccurate_prior, inaccurate_test = benchmark_pair(name, "inaccurate")
        accurate_identity = accurate_prior is accurate_test
        uniform_prior = all(
            alpha == 1.0
            for state in inaccurate_prior.transition_concentrations
            for action in state
            for alpha in action
        )
        structured_test_preserved = (
            inaccurate_test.transition_concentrations == accurate_test.transition_concentrations
            and inaccurate_test.rewards == accurate_test.rewards
        )
        sampled = accurate_test.sample_transition_model(seed)
        row_sums: list[float] = []
        zero_support_violations = 0
        for state, action_rows in enumerate(sampled):
            for action, row in enumerate(action_rows):
                row_sums.append(sum(row))
                alpha_row = accurate_test.transition_concentrations[state][action]
                zero_support_violations += sum(
                    1 for alpha, probability in zip(alpha_row, row)
                    if alpha == 0.0 and probability != 0.0
                )
        results[name] = {
            "n_states": accurate_test.n_states,
            "n_actions": accurate_test.n_actions,
            "accurate_prior_is_test_identity": accurate_identity,
            "inaccurate_prior_is_uniform_all_successors": uniform_prior,
            "inaccurate_test_distribution_preserves_structured_task": structured_test_preserved,
            "sampled_row_count": len(row_sums),
            "sampled_row_sum_max_abs_error": max(abs(value - 1.0) for value in row_sums),
            "zero_concentration_support_violations": zero_support_violations,
            "seed": seed,
        }
    return {
        "schema": SCHEMA,
        "scope": "implementation-level FDM prior and sampler invariants",
        "source_basis": {
            "benchmark_definition": "BBRL Appendix B as transcribed in v8.89",
            "sampler_semantics": "Dirichlet sampling implied by FDM concentration rows",
            "native_source_admission": "BLOCKED",
            "empirical_bbrl_result_claimed": False,
        },
        "checks": results,
        "overall_pass": all(
            row["accurate_prior_is_test_identity"]
            and row["inaccurate_prior_is_uniform_all_successors"]
            and row["inaccurate_test_distribution_preserves_structured_task"]
            and row["sampled_row_sum_max_abs_error"] <= 1e-12
            and row["zero_concentration_support_violations"] == 0
            for row in results.values()
        ),
    }


def validate_fdm_sampling_audit(record: dict[str, Any]) -> None:
    expected = audit_fdm_sampling(record["checks"]["GC"]["seed"])
    if record != expected:
        raise ValueError("FDM sampling audit record differs from deterministic recomputation")
    if record["source_basis"]["native_source_admission"] != "BLOCKED":
        raise ValueError("FDM fixture checks cannot admit native BBRL source")
    if record["source_basis"]["empirical_bbrl_result_claimed"] is not False:
        raise ValueError("synthetic sampler checks cannot be reported as empirical BBRL results")
