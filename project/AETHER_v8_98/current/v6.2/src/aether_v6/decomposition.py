"""Population-level sequential Bayesian regret decomposition."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence


@dataclass(frozen=True)
class RegretComponents:
    evpi: float
    computational_regret: float
    total_regret: float

    @property
    def closure_error(self) -> float:
        return self.total_regret - self.evpi - self.computational_regret


def decompose(v_perfect_information: float, v_bayes_adaptive: float,
              approximate_policy_values: Sequence[float]) -> RegretComponents:
    """Decompose regret after independently evaluating sampled policies.

    The three value inputs must target the same finite-horizon decision problem
    and reward convention. Approximate policy values are averaged over
    independent planner runs evaluated in independent true-world draws.
    """
    scalars = (v_perfect_information, v_bayes_adaptive)
    if not all(math.isfinite(float(x)) for x in scalars):
        raise ValueError("oracle values must be finite")
    try:
        values = [float(x) for x in approximate_policy_values]
    except (TypeError, ValueError, OverflowError):
        raise ValueError("approximate policy values must be a finite numeric sequence") from None
    if not values or not all(math.isfinite(x) for x in values):
        raise ValueError("at least one finite independently evaluated policy value is required")

    v_pi, v_ba = map(float, scalars)
    vhat = math.fsum(values) / len(values)
    evpi = v_pi - v_ba
    rcomp = v_ba - vhat
    rtotal = v_pi - vhat
    tol = 1e-10
    if evpi < -tol or rcomp < -tol:
        raise ValueError(
            "negative component: check oracle/policy classes, estimands, and evaluation coupling"
        )
    return RegretComponents(evpi, rcomp, rtotal)


def bounded_reference_error(e_ba: float, e_pi: float, e_policy: float) -> dict:
    errors = (e_ba, e_pi, e_policy)
    if not all(math.isfinite(float(x)) and float(x) >= 0 for x in errors):
        raise ValueError("error bounds must be finite and nonnegative")
    e_ba, e_pi, e_policy = map(float, errors)
    return {
        "evpi_abs_error": e_pi + e_ba,
        "rcomp_abs_error": e_ba + e_policy,
        "total_abs_error": e_pi + e_policy,
    }
