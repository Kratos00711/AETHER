"""Source-aware BBRL Appendix C paired sampled Z analysis (v8.89).

The input is keyed by sampled MDP identity, so the same MDP set is enforced.
The Appendix C dispersion formula is reported literally and alongside two
mathematically dimensioned standard-deviation interpretations. No single
interpretation is silently selected as canonical.
"""
from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

SCHEMA = "aether.bbrl.historical_paired_sampled_z.v889"
SOURCE_URL = "https://orbi.uliege.be/bitstream/2268/185881/1/BBRL.pdf"
SOURCE_CUTOFF_95_ONE_SIDED = 1.645
SOURCE_MIN_N_FOR_NORMAL_APPROXIMATION = 30


def _finite_values(values: Sequence[float], label: str) -> list[float]:
    out: list[float] = []
    for value in values:
        if isinstance(value, bool):
            raise ValueError(f"{label} values must be finite real numbers")
        try:
            number = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{label} values must be finite real numbers") from exc
        if not math.isfinite(number):
            raise ValueError(f"{label} values must be finite real numbers")
        out.append(number)
    return out


def _unique_ids(values: Sequence[Any], label: str) -> list[Any]:
    out = list(values)
    try:
        if len(set(out)) != len(out):
            raise ValueError(f"duplicate {label} MDP identifiers")
    except TypeError as exc:
        raise ValueError(f"{label} MDP identifiers must be hashable") from exc
    if any(value is None for value in out):
        raise ValueError(f"{label} MDP identifiers cannot be null")
    return out


def _z(mean_difference: float, sigma: float, n: int) -> float:
    if sigma == 0.0:
        if mean_difference > 0.0:
            return math.inf
        if mean_difference < 0.0:
            return -math.inf
        return 0.0
    return mean_difference / (sigma / math.sqrt(n))


def analyze_bbrl_paired_sampled_z_v889(
    mdp_ids_a: Sequence[Any],
    scores_a: Sequence[float],
    mdp_ids_b: Sequence[Any],
    scores_b: Sequence[float],
) -> dict[str, Any]:
    """Apply Appendix C's paired one-sided comparison with explicit formula branches.

    `scores_a` and `scores_b` may be in different orders; both are joined by MDP
    identifier. The result uses the source's N>=30 condition before exposing a
    significance decision. Below that threshold, descriptive statistics are
    returned but inferential decisions are withheld.
    """
    ids_a = _unique_ids(mdp_ids_a, "A")
    ids_b = _unique_ids(mdp_ids_b, "B")
    a = _finite_values(scores_a, "A")
    b = _finite_values(scores_b, "B")
    if len(ids_a) != len(a) or len(ids_b) != len(b):
        raise ValueError("each MDP identifier must have exactly one score")
    if not ids_a or not ids_b:
        raise ValueError("both agents must have at least one sampled MDP")
    if set(ids_a) != set(ids_b):
        raise ValueError("agents must be evaluated on the exact same sampled MDP identities")

    b_by_id = dict(zip(ids_b, b))
    paired = [
        {"mdp_id": mdp_id, "score_a": score_a, "score_b": b_by_id[mdp_id], "difference_a_minus_b": score_a - b_by_id[mdp_id]}
        for mdp_id, score_a in zip(ids_a, a)
    ]
    differences = [row["difference_a_minus_b"] for row in paired]
    n = len(differences)
    mean_difference = math.fsum(differences) / n
    sum_squared_deviation = math.fsum((mean_difference - value) ** 2 for value in differences)
    printed_dispersion = sum_squared_deviation / n
    population_sd = math.sqrt(printed_dispersion)
    sample_sd = math.sqrt(sum_squared_deviation / (n - 1)) if n > 1 else 0.0

    sigma_candidates = {
        "paper_literal_mean_squared_deviation_used_as_sigma": printed_dispersion,
        "square_root_of_printed_mean_squared_deviation_population_sd": population_sd,
        "conventional_unbiased_sample_sd": sample_sd,
    }
    inferentially_eligible = n >= SOURCE_MIN_N_FOR_NORMAL_APPROXIMATION
    branches: dict[str, dict[str, Any]] = {}
    for label, sigma in sigma_candidates.items():
        z_value = _z(mean_difference, sigma, n)
        if not inferentially_eligible:
            decision = "not_evaluated_below_source_N_ge_30_condition"
        elif z_value >= SOURCE_CUTOFF_95_ONE_SIDED:
            decision = "reject_H0_in_favor_of_A_greater_than_B"
        else:
            decision = "fail_to_reject_H0_A_not_demonstrated_greater_than_B"
        branches[label] = {
            "sigma_used": sigma,
            "standard_error": sigma / math.sqrt(n),
            "z_statistic": z_value,
            "decision": decision,
        }

    return {
        "schema": SCHEMA,
        "source": SOURCE_URL,
        "source_location": "Appendix C, printed pp. 34-35",
        "pairing": {
            "same_sampled_mdp_set": True,
            "n_pairs": n,
            "mdp_ids_in_a_order": list(ids_a),
            "pairing_key": "mdp_id",
            "differences_a_minus_b": differences,
        },
        "summary": {
            "mean_difference": mean_difference,
            "sum_squared_deviation": sum_squared_deviation,
            "printed_sbar_d_expression_value": printed_dispersion,
            "printed_sbar_d_is_variance_like_not_sd": True,
            "population_sd_from_printed_expression": population_sd,
            "sample_sd": sample_sd,
        },
        "test": {
            "H0": "mu_d = 0",
            "H_alpha": "mu_d > 0",
            "one_sided": True,
            "alpha": 0.05,
            "critical_z": SOURCE_CUTOFF_95_ONE_SIDED,
            "source_N_ge_30_condition_satisfied": inferentially_eligible,
            "branches_by_dispersion_interpretation": branches,
            "decision_boundary_note": "Appendix C Step 3 says Z > Z_alpha; Step 4 uses Z >= Z_alpha. This implementation follows the Step 4 decision bullet and records the discrepancy.",
            "non_rejection_label": "not significantly different under the source's wording; not a formal equivalence result",
            "formal_equivalence_test": False,
        },
        "source_caveats": [
            "Appendix C calls sbar_d a standard deviation but prints the mean squared deviation divided by N without a square root.",
            "The literal formula, its square root, and the conventional sample SD are reported as separate branches; none is silently designated as the unique correct source interpretation.",
            "The manuscript states N >= 30 for its normal-approximation claim; below that size, decisions are withheld.",
            "The hypotheses are directional (A greater than B), not a two-sided test or equivalence procedure.",
        ],
        "scope": "historical BBRL paired sampled-MDP analysis only; does not certify AETHER protocol equivalence",
    }
