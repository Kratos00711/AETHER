"""Population-level sequential Bayesian regret decomposition."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Sequence
import math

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
    """Average over independent planner seeds/policies before computing R_comp.

    Values must be evaluated in true worlds drawn independently from the
    planner's internal posterior draws. Negative population components signal
    incompatible estimands or a numerical/evaluation bug and are rejected.
    """
    try:
        values = tuple(float(value) for value in approximate_policy_values)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("approximate policy values must be a finite numeric sequence") from exc
    if not values:
        raise ValueError("at least one independently evaluated policy value required")
    scalars = (v_perfect_information, v_bayes_adaptive, *values)
    if any(not math.isfinite(float(value)) for value in scalars):
        raise ValueError("all value estimates must be finite")
    vhat = sum(values) / len(values)
    evpi = v_perfect_information - v_bayes_adaptive
    rcomp = v_bayes_adaptive - vhat
    rtotal = v_perfect_information - vhat
    tol = 1e-10
    if evpi < -tol or rcomp < -tol:
        raise ValueError("negative component: check oracle/policy classes and evaluation coupling")
    return RegretComponents(evpi, rcomp, rtotal)

def bounded_reference_error(e_ba: float, e_pi: float, e_policy: float) -> dict:
    bounds = (e_ba, e_pi, e_policy)
    if any(not math.isfinite(float(value)) or value < 0 for value in bounds):
        raise ValueError("error bounds must be finite and nonnegative")
    return {"evpi_abs_error": e_pi + e_ba,
            "rcomp_abs_error": e_ba + e_policy,
            "total_abs_error": e_pi + e_policy}
